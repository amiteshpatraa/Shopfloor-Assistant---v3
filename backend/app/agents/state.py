"""Everything the agents share during one question."""
import operator
from typing import Annotated, TypedDict


class State(TypedDict, total=False):
    # input
    run_id: str
    question: str
    plant_function: str
    history: list[dict]  # earlier turns: question, summary, sql
    memory: dict  # conversation state, see services/memory.py
    use_cache: bool
    # supervisor
    route: str  # quick | knowledge | data | analysis | cached
    use_documents: bool
    standalone: str
    search_query: str
    reply: str
    cache_key: str
    # workers
    attempt: int
    results: list[dict]
    chunks: list[dict]
    sql_key: str
    passed: bool
    retry: bool
    feedback: str
    insight: dict
    # output
    answer: dict
    grounded: int
    events: Annotated[list[dict], operator.add]
    llm_calls: Annotated[int, operator.add]
    tokens: Annotated[int, operator.add]
