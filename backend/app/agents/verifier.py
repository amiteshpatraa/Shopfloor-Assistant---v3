"""Verifier: free checks first, then a model check for database answers. Can send the work back once."""
import time

from ..services import llm, prompts
from . import common
from .schemas import Verdict
from .state import State


def free_checks(state: State) -> str:
    """Problems that need no model to detect. Empty string means none."""
    results = state.get("results") or []
    if error := next((r["error"] for r in results if r["error"]), ""):
        return f"SQL failed: {error}"
    if state["route"] != "knowledge":
        if not results:
            return "No query was run."
        if state.get("attempt", 0) < 2 and not any(r["rows"] for r in results):
            return "Queries returned no rows. Check filters, names and dates."
    if state["route"] == "knowledge" and not state.get("chunks"):
        return "No matching document section was found."
    return ""


def run(state: State) -> dict:
    start = time.monotonic()
    events = [common.event(state, "verifier", "running", "Running checks...")]
    reply, spent = None, {"llm_calls": 0, "tokens": 0}

    if problem := free_checks(state):
        verdict = Verdict(passed=False, reason=problem, feedback=problem)
    elif state["route"] == "knowledge":
        verdict = Verdict(passed=True, reason="Matching document sections found. No model check needed.", feedback="")
    else:
        prompt = f"Question: {state['standalone']}\n\n{common.evidence_text(state)}"
        reply = llm.generate(prompts.load("verifier"), prompt, Verdict, fast=True, use_cache=state["use_cache"])
        verdict, spent = reply.value, common.usage(reply)

    if not verdict.passed:  # do not replay a rejected query or verdict
        for key in (reply.key if reply else "", state.get("sql_key", "")):
            if key:
                llm.forget(key)
    feedback = "" if verdict.passed else verdict.feedback or verdict.reason
    retry = not verdict.passed and state["route"] != "knowledge" and state.get("attempt", 0) < 2
    label = "Checks passed" if verdict.passed else "Sent back ↺" if retry else "Checks failed"
    events.append(common.done(state, "verifier", label, start, reply, status="done" if verdict.passed else "failed",
                              reason=verdict.reason, outputSummary=verdict.feedback or "Evidence accepted."))
    if retry:
        events.append(common.event(state, "data", "running", "Retrying...", isRetry=True))
    elif not verdict.passed and state["route"] == "analysis":
        events.append(common.event(state, "business", "skipped", "Skipped", reason="Evidence did not pass checks."))
    return {"passed": verdict.passed, "feedback": feedback, "retry": retry, "events": events, **spent}
