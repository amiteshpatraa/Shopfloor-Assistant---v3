"""Business analyst: causes, impact and actions, using plant knowledge and the conversation so far."""
import time

from ..services import llm, memory, prompts
from . import common
from .schemas import Insight
from .state import State


def run(state: State) -> dict:
    start = time.monotonic()
    prompt = (f"Conversation memory:\n{memory.describe(state['memory'])}\n\nQuestion: {state['standalone']}\n\n"
              f"{common.evidence_text(state)}")
    reply = llm.generate(prompts.load("business_analyst"), prompt, Insight, use_cache=state["use_cache"])
    insight = reply.value
    step = common.done(state, "business", "Business view", start, reply,
                       reason=" ".join(insight.findings[:3]) or insight.impact,
                       inputSummary=state["standalone"], outputSummary=insight.impact)
    return {"insight": {**insight.model_dump(), "key": reply.key},
            "events": [common.event(state, "business", "running", "Analysing..."), step], **common.usage(reply)}
