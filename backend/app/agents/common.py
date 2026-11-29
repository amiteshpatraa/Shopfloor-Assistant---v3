"""Small helpers shared by the agents."""
import json
import re
import time

from ..services import answer_builder

# ponytail: English keywords only; the prompts cover other wordings
CHART = re.compile(r"\b(chart|graph|plot|visuali[sz]e|visuali[sz]ation)s?\b", re.IGNORECASE)
AGENTS = ("supervisor", "assistant", "data", "knowledge", "verifier", "business", "writer")


def event(state, agent: str, status: str, subtitle: str, **extra) -> dict:
    base = {"runId": state["run_id"], "agent": agent, "status": status, "subtitle": subtitle}
    return {**base, **{k: v for k, v in extra.items() if v not in (None, "")}}


def done(state, agent: str, label: str, start: float, reply=None, status: str = "done", **extra) -> dict:
    """The closing event of an agent step, with real time, tokens and model."""
    seconds = time.monotonic() - start
    if reply is None:
        tokens, timing, model = 0, f"{seconds:.1f} s", None
    else:
        tokens, model = reply.tokens, reply.model
        timing = "cached · 0 tok" if reply.cached else f"{seconds:.1f} s"
    return event(state, agent, status, f"{label} · {timing}", durationMs=round(seconds * 1000), tokens=tokens,
                 model=model, **extra)


def usage(reply) -> dict:
    return {"llm_calls": int(not reply.cached), "tokens": reply.tokens}


def evidence_text(state) -> str:
    parts = []
    for i, result in enumerate(state.get("results") or []):
        body = {"columns": result["columns"], "row_count": len(result["rows"]), "rows": result["rows"][:30]}
        if result["error"]:
            body = {"error": result["error"]}
        text = f"Query {i}: {result['sql']}\n{json.dumps(body, separators=(',', ':'))}"
        if lines := answer_builder.totals(result):
            text += "\nTotals computed by code:\n" + "\n".join(lines)
        parts.append(text)
    for i, chunk in enumerate(state.get("chunks") or [], start=1):
        parts.append(f"[R{i}] {chunk['title']} / section {chunk['section']} (page {chunk['page']})\n{chunk['text']}")
    return "\n\n".join(parts) or "No evidence."
