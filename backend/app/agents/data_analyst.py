"""Data analyst: writes SQL for the linked plant database and runs it read-only."""
import time

from ..services import llm, prompts, sql_tool
from . import common
from .schemas import SqlPlan
from .state import State


def run(state: State) -> dict:
    start = time.monotonic()
    attempt = state.get("attempt", 0) + 1
    system = prompts.load("data_analyst", schema=sql_tool.schema_text(), reference_values=sql_tool.reference_values())
    prompt = f"Question: {state['standalone']}"
    previous = next((t["sql"] for t in reversed(state["history"]) if t.get("sql")), "")
    if previous:
        prompt += f"\n\nSQL used for the previous question in this chat:\n{previous}"
    if state.get("feedback"):
        failed = "\n".join(r["sql"] for r in state.get("results") or [])
        prompt += f"\n\nYour previous queries:\n{failed}\nFix this: {state['feedback']}"

    reply = llm.generate(system, prompt, SqlPlan, use_cache=state["use_cache"])
    queries = reply.value.queries[:3]
    results = [sql_tool.run_sql(q) for q in queries]
    errors = [r["error"] for r in results if r["error"]]
    if errors:
        llm.forget(reply.key)  # never replay a broken query from cache
    summary = f"SQL error: {errors[0]}" if errors else "Rows returned: " + ", ".join(str(len(r["rows"])) for r in results)
    retry = attempt > 1
    step = common.done(state, "data", "SQL retry" if retry else "SQL", start, reply, reason=reply.value.reason,
                       isRetry=retry or None, toolCall="\n\n".join(queries), inputSummary=state["standalone"],
                       outputSummary=summary)
    return {"attempt": attempt, "results": results, "sql_key": reply.key, "events": [step], **common.usage(reply)}
