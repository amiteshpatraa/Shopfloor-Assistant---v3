"""Writer: composes the answer card and checks every number against the evidence."""
import json
import time

from ..database import storage
from ..services import answer_builder, llm, memory, prompts
from . import common
from .schemas import Draft
from .state import State


def run(state: State) -> dict:
    start = time.monotonic()
    insight = state.get("insight")
    prompt = f"Question: {state['standalone']}"
    if not state["passed"]:
        prompt += f"\nThe evidence is incomplete ({state.get('feedback')}). Tell the user in plain words what is missing."
    if insight:
        view = {k: insight[k] for k in ("findings", "impact", "actions")}
        prompt += f"\nBusiness view (shown separately, keep the summary consistent with it): {json.dumps(view)}"
    prompt += f"\n\n{common.evidence_text(state)}"
    # document-only answers are simple enough for the fast model
    reply = llm.generate(prompts.load("writer"), prompt, Draft, fast=state["route"] == "knowledge",
                         use_cache=state["use_cache"])
    draft = reply.value
    results, chunks = state.get("results") or [], state.get("chunks") or []

    answer: dict = {"summary": draft.summary}
    if draft.highlight and draft.highlight in draft.summary:
        before, _, after = draft.summary.partition(draft.highlight)
        parts = [{"text": before}, {"text": draft.highlight, "bold": True}, {"text": after}]
        answer["highlightSummaryParts"] = [p for p in parts if p["text"]]
    if draft.kpis:
        answer["kpis"] = [{"label": k.label, "value": k.value, **({} if k.tone == "none" else {"tone": k.tone})}
                          for k in draft.kpis[:4]]
    if draft.chart and (chart := answer_builder.build_chart(draft.chart, results)):
        answer["chart"] = chart
    wants_chart = bool(common.CHART.search(f"{state['question']} {state['standalone']}"))
    if wants_chart:  # code draws it when the model drew nothing, or left out details the question names
        asked = f"{state['question']} {state['standalone']}"
        chart = answer_builder.detail_chart(answer_builder.split_as_asked(results, asked))
        if not chart and "chart" not in answer:
            chart = answer_builder.detail_chart(results)
        if chart:
            answer["chart"] = chart
    if draft.table and (table := answer_builder.build_table(draft.table, results)):
        answer["table"] = table
    if insight:
        answer["analysis"] = {"findings": insight["findings"][:3], "impact": insight["impact"],
                              "actions": insight["actions"][:3]}

    used = draft.used_refs + (insight["used_refs"] if insight else [])
    references = answer_builder.build_references(chunks, used)
    if not references and state["route"] == "knowledge":
        references = answer_builder.build_references(chunks, ["R1"])
    if references:
        answer["references"] = references
    tables = sorted({t for r in results for t in r["tables"]})
    answer["sources"] = [f"Source: {name}" for name in tables + list(dict.fromkeys(r["file"] for r in references))]

    claims = [draft.summary, *(k.value for k in draft.kpis[:4])]
    if "table" in answer and draft.table.source == "document":  # only what is shown; step numbers are not claims
        claims += [str(cell) for n, row in enumerate(answer["table"]["rows"], start=1)
                   for cell in row if str(cell).strip(" .") != str(n)]
    if insight:
        claims += [*answer["analysis"]["findings"], answer["analysis"]["impact"], *answer["analysis"]["actions"]]
    evidence = [state["standalone"], prompts.load("business_context")]
    evidence += [f"{c['title']} {c['section']} {c['text']}" for c in chunks]
    evidence += [value for r in results for row in r["rows"] for value in row]
    evidence += [len(r["rows"]) for r in results]
    evidence += [line for r in results for line in answer_builder.totals(r)]
    grounded, missing = answer_builder.grounding(" | ".join(claims), evidence)
    answer["verified"] = bool(state["passed"] and grounded == 100 and answer["sources"])

    check = f"Numbers not found in evidence: {', '.join(missing)}." if missing else "All numbers traced to evidence."
    step = common.done(state, "writer", "Answer", start, reply, reason=check,
                       outputSummary=f"Answer card with {len(answer['sources'])} sources and {len(references)} references.")
    new_memory = memory.update(state["memory"], findings=draft.remember[:2])
    if not answer["verified"]:
        llm.forget(reply.key)
        if insight:
            llm.forget(insight["key"])
    elif llm.cache_enabled() and not (wants_chart and "chart" not in answer):  # never replay a missing chart
        with storage.app_db() as conn:
            storage.put(conn, "answer", state["cache_key"], {
                "answer": answer, "grounded": grounded, "findings": draft.remember[:2], "focus": new_memory["focus"]})
    return {"answer": answer, "grounded": grounded, "memory": new_memory,
            "events": [common.event(state, "writer", "running", "Composing..."), step], **common.usage(reply)}
