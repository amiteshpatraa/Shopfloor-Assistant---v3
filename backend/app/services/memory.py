"""Conversation state kept per chat, so follow-ups keep their context. Updated from agent outputs, no extra model call."""
MAX_FINDINGS = 8
FOCUS_KEYS = ("line", "part", "customer", "period")


def empty() -> dict:
    return {"focus": {}, "openQuestion": "", "findings": []}


def update(memory: dict | None, *, focus: dict | None = None, question: str = "", findings: list[str] = ()) -> dict:
    memory = {**empty(), **(memory or {})}
    if focus is not None:
        memory["focus"] = {k: focus[k] for k in FOCUS_KEYS if focus.get(k)}
    if question:
        memory["openQuestion"] = question
    merged = [*memory["findings"], *(f.strip()[:200] for f in findings if f.strip())]
    memory["findings"] = list(dict.fromkeys(merged))[-MAX_FINDINGS:]
    return memory


def describe(memory: dict | None) -> str:
    memory = {**empty(), **(memory or {})}
    focus = ", ".join(f"{k}: {v}" for k, v in memory["focus"].items()) or "none"
    findings = "\n".join(f"- {f}" for f in memory["findings"]) or "- none"
    return f"Focus: {focus}\nLast question: {memory['openQuestion'] or 'none'}\nFindings so far:\n{findings}"
