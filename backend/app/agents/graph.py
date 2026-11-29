"""LangGraph wiring.

supervisor -> assistant                                        (small talk)
supervisor -> knowledge and/or data -> verifier -> writer      (documents, data)
supervisor -> knowledge + data -> verifier -> business -> writer  (analysis)
The verifier can send database work back to the data analyst once.
"""
import re
import time
import uuid

from langgraph.graph import END, START, StateGraph

from ..database import seed
from ..services import memory as chat_memory
from . import assistant, business_analyst, common, data_analyst, knowledge, supervisor, verifier, writer
from .state import State


def after_supervisor(state: State):
    route = state["route"]
    if route == "cached":
        return END
    if route == "quick":
        return "assistant"
    if route == "knowledge":
        return "knowledge"
    return ["data", "knowledge"] if state["use_documents"] else "data"


def after_verifier(state: State):
    if state["retry"]:
        return "data"
    return "business" if state["route"] == "analysis" and state["passed"] else "writer"


def build():
    graph = StateGraph(State)
    nodes = {"supervisor": supervisor, "assistant": assistant, "data": data_analyst, "knowledge": knowledge,
             "verifier": verifier, "business": business_analyst, "writer": writer}
    for name, module in nodes.items():
        graph.add_node(name, module.run)
    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges("supervisor", after_supervisor, ["assistant", "data", "knowledge", END])
    graph.add_edge("data", "verifier")
    graph.add_edge("knowledge", "verifier")
    graph.add_conditional_edges("verifier", after_verifier, ["data", "business", "writer"])
    graph.add_edge("business", "writer")
    graph.add_edge("assistant", END)
    graph.add_edge("writer", END)
    return graph.compile()


GRAPH = build()


def _plain(text: str) -> str:
    return " ".join(re.sub(r"\W", " ", text.lower()).split())


def run(question: str, plant_function: str = "All plant", history: list[dict] | None = None,
        memory: dict | None = None, use_cache: bool = True) -> dict:
    seed.ensure_seeded()
    start = time.monotonic()
    state = GRAPH.invoke({
        "run_id": f"run-{uuid.uuid4().hex[:12]}", "question": question, "plant_function": plant_function,
        "history": history or [], "memory": memory or chat_memory.empty(), "use_cache": use_cache,
        "events": [], "llm_calls": 0, "tokens": 0,
    })
    events = state["events"]
    used = {e["agent"] for e in events if e["status"] not in ("skipped", "waiting")}
    quick = state["route"] == "quick"
    # The reasoning trail shown in the chat: what each agent that ran decided.
    answer = {**state["answer"], "reasoning": [
        {"agent": e["agent"], "status": e["status"], "text": e["reason"]}
        for e in events if e["status"] in ("done", "failed") and e.get("reason")]}
    if not quick and _plain(state["standalone"]) != _plain(question):
        answer["understoodAs"] = state["standalone"]
    failed = state["grounded"] < 100 if quick else not answer["verified"]
    retried = any(e.get("isRetry") for e in events)
    return {
        "answer": answer,
        "route": state["route"],
        "memory": state["memory"],
        "sql": "\n".join(r["sql"] for r in state.get("results") or [] if not r["error"]),
        "run": {
            "runId": state["run_id"],
            "agentsUsed": [a for a in common.AGENTS if a in used],
            "status": "failed" if failed else "retried" if retried else "passed",
            "totalDurationMs": round((time.monotonic() - start) * 1000),
            "llmCalls": state["llm_calls"],
            "tokens": state["tokens"],
            "groundedPct": state["grounded"],
            "events": events,
        },
    }
