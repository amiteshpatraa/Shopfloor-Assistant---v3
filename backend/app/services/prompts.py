"""Loads the agent prompts from backend/prompts/*.md. `{{name}}` placeholders are filled by the caller."""
from .. import config


def load(name: str, **values: str) -> str:
    text = (config.PROMPT_DIR / f"{name}.md").read_text(encoding="utf-8").strip()
    if "{{business_context}}" in text:
        values["business_context"] = (config.PROMPT_DIR / "business_context.md").read_text(encoding="utf-8").strip()
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text
