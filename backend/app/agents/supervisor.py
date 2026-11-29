"""Supervisor: understands the question in the context of the chat and picks the agents."""
import hashlib
import re
import time
from datetime import date

from .. import config
from ..database import seed, storage
from ..services import documents, llm, memory, prompts
from . import common
from .schemas import Route
from .state import State

# Greetings and thanks are answered without any model call.
GREETING = re.compile(r"^\W*(hi+|hello+|hey+|namaste|good (morning|afternoon|evening)|thanks?( you)?|thank you|ok(ay)?|"
                      r"bye|help|who are you|what can you do)\W*$", re.IGNORECASE)

# which agents work for each intent
PLAN = {
    "quick": {"assistant"},
    "knowledge": {"knowledge", "verifier", "writer"},
    "data": {"data", "verifier", "writer"},
    "analysis": {"data", "knowledge", "verifier", "business", "writer"},
}


def answer_key(question: str, plant_function: str) -> str:
    # ponytail: exact match after normalising case, spacing and punctuation. Add embedding similarity if hit rate is low.
    normal = " ".join(re.sub(r"[^\w%\-\s]", " ", question.lower()).split())
    files = [*documents.files(), *sorted(config.PROMPT_DIR.glob("*.md"))]
    # any change = new key. Contents, not file times: those differ between servers sharing one cache
    version = [date.today().isoformat(), seed.version(),
               *(hashlib.sha256(f.read_bytes()).hexdigest() for f in files)]
    return llm.digest(version, llm.model(), llm.model(True), plant_function, normal)


def ask_route(state: State):
    history = "\n".join(f"Q: {t['question']}\nA: {t['summary']}" for t in state["history"]) or "none"
    prompt = (f"Selected plant area: {state['plant_function']}\nConversation memory:\n{memory.describe(state['memory'])}\n"
              f"Recent history:\n{history}\n\nQuestion: {state['question']}")
    reply = llm.generate(prompts.load("supervisor"), prompt, Route, fast=True, use_cache=state["use_cache"])
    plan = reply.value
    if plan.intent == "quick" and state["history"] and common.CHART.search(state["question"]):  # weak models refuse
        topic = state["memory"].get("openQuestion", "")
        if " (about: " in topic:  # an earlier chart request: keep only its topic, do not nest
            topic = topic.split(" (about: ", 1)[1].removesuffix(")")
        plan.intent = "data"  # the app draws charts, so this is a request for data
        plan.standalone_question = state["question"] + (f" (about: {topic})" if topic else "")
        kept = state["memory"].get("focus", {})  # a quick reply often leaves focus blank
        plan.focus = plan.focus.model_copy(update={k: v for k, v in kept.items() if not getattr(plan.focus, k)})
    return reply


def run(state: State) -> dict:
    start = time.monotonic()
    events = [common.event(state, "supervisor", "running", "Routing query...", inputSummary=state["question"])]
    skip = lambda agents, label, why: [common.event(state, a, "skipped", label, reason=why) for a in agents]

    if greeting := GREETING.match(state["question"]):
        events.append(common.done(state, "supervisor", "Quick reply", start, reason="Greeting: no model needed."))
        events += skip([a for a in common.AGENTS[1:] if a != "assistant"], "Skipped", "Not needed for a greeting.")
        closing = greeting.group(1).lower().startswith(("thank", "ok", "bye"))
        text = "You're welcome. Ask me anything else about the plant." if closing else prompts.load("assistant")
        return {"route": "quick", "standalone": state["question"], "reply": text, "events": events}

    reply = plan = None
    standalone = state["question"]
    if state["history"]:  # a follow-up must be rewritten before it can be looked up in the cache
        reply = ask_route(state)
        plan = reply.value
        standalone = plan.standalone_question or standalone
    spent = common.usage(reply) if reply else {"llm_calls": 0, "tokens": 0}

    key = answer_key(standalone, state["plant_function"])
    use_cache = state["use_cache"] and llm.cache_enabled() and (plan is None or plan.intent != "quick")
    if use_cache and (hit := storage.get("answer", key, llm.cache_ttl())):
        events.append(common.done(state, "supervisor", "Cache hit", start, reply,
                                  reason="Same question on the same data was already answered and verified.",
                                  inputSummary=standalone, outputSummary="Reusing the stored answer."))
        events += skip(common.AGENTS[1:-1], "Cached", "Not run: the answer came from the cache.")
        events.append(common.event(state, "writer", "done", "cached · 0 tok", durationMs=0, tokens=0,
                                   reason="Served from the answer cache."))
        focus = plan.focus.model_dump() if plan else hit["focus"]
        new_memory = memory.update(state["memory"], focus=focus, question=standalone, findings=hit["findings"])
        return {"route": "cached", "standalone": standalone, "answer": hit["answer"], "grounded": hit["grounded"],
                "memory": new_memory, "events": events, **spent}

    if plan is None:
        reply = ask_route(state)
        plan = reply.value
        standalone = plan.standalone_question or standalone
        spent = common.usage(reply)

    intent = plan.intent
    active = set(PLAN[intent])
    if intent == "data" and plan.use_documents:
        active.add("knowledge")
    events.append(common.done(state, "supervisor", f"Route: {intent}", start, reply, reason=plan.reason,
                              inputSummary=standalone, outputSummary=f"Agents: {', '.join(sorted(active))}"))
    events += skip([a for a in common.AGENTS[1:] if a not in active], "Skipped", "Not needed for this question.")
    events += [common.event(state, a, "running", "Working...") for a in ("data", "knowledge") if a in active]
    if "business" in active:
        events.append(common.event(state, "business", "waiting", "Queued"))

    update = {"route": intent, "use_documents": "knowledge" in active, "standalone": standalone,
              "search_query": plan.search_query or standalone, "reply": plan.reply, "cache_key": key,
              "events": events, **spent}
    if intent != "quick":  # small talk must not wipe the conversation focus
        update["memory"] = memory.update(state["memory"], focus=plan.focus.model_dump(), question=standalone)
    return update
