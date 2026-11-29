"""Assistant: small talk, help and clarifying questions. The reply is already written by the Supervisor call."""
import time

from ..services import answer_builder, prompts
from . import common
from .state import State


def run(state: State) -> dict:
    start = time.monotonic()
    text = state.get("reply") or prompts.load("assistant")
    # A reply written by the model may only repeat numbers already seen in this chat.
    grounded, missing = 100, []
    if state.get("reply") and state["reply"] != prompts.load("assistant"):
        known = [state["question"], prompts.load("business_context"), *state["memory"].get("findings", [])]
        known += [f"{t['question']} {t['summary']}" for t in state["history"]]
        grounded, missing = answer_builder.grounding(text, known)
    reason = "Short reply. No plant data was queried."
    if missing:
        reason += f" Numbers not found in this chat: {', '.join(missing)}."
    step = common.done(state, "assistant", "Replied", start, reason=reason)
    return {"answer": {"summary": text, "sources": [], "verified": False, "kind": "quick"}, "grounded": grounded,
            "events": [common.event(state, "assistant", "running", "Replying..."), step]}
