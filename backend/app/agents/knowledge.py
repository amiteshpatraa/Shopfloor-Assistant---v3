"""Knowledge: finds the document sections (file, section, page) that apply."""
import time

from ..services import documents
from . import common
from .state import State


def run(state: State) -> dict:
    start = time.monotonic()
    chunks = documents.search(state["search_query"])
    found = "; ".join(f"{c['file'].split('_')[0]} §{c['section'].split()[0].rstrip('.')} p.{c['page']}" for c in chunks)
    step = common.done(state, "knowledge", "Documents", start,
                       reason=f"Found {len(chunks)} matching document sections by keyword search, no model call.",
                       toolCall=f'document_search("{state["search_query"]}", top_k=5)',
                       outputSummary=f"Retrieved: {found or 'nothing'}")
    return {"chunks": chunks, "events": [step]}
