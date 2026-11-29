"""HTTP API used by the React app."""
import json
import os
import re
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator

from . import config
from .agents import graph
from .database import seed, storage
from .services import documents, llm


@asynccontextmanager
async def lifespan(_: FastAPI):
    seed.ensure_seeded()
    yield


app = FastAPI(title="Shopfloor Assistant API", lifespan=lifespan)


class Ask(BaseModel):
    question: str = Field(max_length=500)
    plantFunction: Literal["All plant", "Production", "Quality", "Inventory", "Shipment"] = "All plant"
    chatId: str | None = Field(default=None, max_length=64)

    @field_validator("question")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question is empty")
        return value.strip()


@app.get("/api/health")
def health():
    return {"ok": True, "model": llm.chain()[0], "fastModel": llm.chain(True)[0], "modelOrder": llm.chain(),
            "keyConfigured": bool(os.getenv("GEMINI_API_KEY"))}


@app.post("/api/ask")
def ask(body: Ask):
    history: list[dict] = []
    memory = None
    if body.chatId:
        found = storage.get("chat", body.chatId)
        if not found:
            raise HTTPException(404, "Conversation not found")
        memory = found.get("memory")
        history = [{"question": t["question"], "summary": t["answer"]["summary"], "sql": t.get("sql", "")}
                   for t in found["turns"][-4:]]
    try:
        result = graph.run(body.question, body.plantFunction, history, memory)
    except llm.LLMError as err:
        raise HTTPException(503, str(err)) from err
    chat, run_id = storage.save_run(body.question, body.plantFunction, body.chatId, result)
    return {"chat": chat, "runId": run_id, "isPresetSample": False}


@app.get("/api/chats")
def chats():
    return [found for _, found in storage.latest("chat", 5)]


@app.get("/api/chats/{chat_id}")
def chat(chat_id: str):
    found = storage.get("chat", chat_id)
    if not found:
        raise HTTPException(404, "Conversation not found")
    return found


def _run(created: float, run: dict) -> dict:
    return {**run, "timestamp": storage.when(created)}


@app.get("/api/runs")
def runs():
    return [_run(*row) for row in storage.latest("run", 100)]


@app.get("/api/runs/{run_id}")
def run_detail(run_id: str):
    if run_id == "latest":
        if found := storage.latest("run", 1):
            return _run(*found[0])
    else:
        with storage.app_db() as conn:
            row = conn.execute("SELECT created, doc FROM docs WHERE kind = 'run' AND id = ?", (run_id,)).fetchone()
        if row:
            return _run(row[0], json.loads(row[1]))
    raise HTTPException(404, "Run not found")


@app.get("/api/evaluation")
def evaluation():
    empty = {"metrics": {"routingAccuracy": 0, "answerCorrectness": 0, "groundedness": 0,
                         "avgLatencySec": 0, "tokensPerQuery": 0}, "cases": []}
    return storage.get("eval", "latest") or empty


@app.get("/api/documents/{name}")
def document(name: str):
    # only names that exist in the documents folder are served; the input is never joined to a path
    path = next((p for p in documents.files() if p.name == name), None)
    if not path:
        raise HTTPException(404, "Document not found")
    return FileResponse(path, media_type="application/pdf", filename=path.name, content_disposition_type="inline")


def table_domains() -> dict[str, str]:
    """Table name to plant area, read from the '-- @domain' markers in schema.sql."""
    domains, current = {}, "All plant"
    for line in seed.SCHEMA.read_text(encoding="utf-8").splitlines():
        if marker := re.match(r"-- @domain (.+)", line):
            current = marker.group(1).strip()
        elif table := re.match(r"CREATE TABLE (\w+)", line):
            domains[table.group(1)] = current
    return domains


DOCUMENT_DOMAINS = {"SOP-PR": "Production", "SOP-MN": "Production", "SOP-QA": "Quality", "SOP-IN": "Inventory",
                    "SOP-SH": "Shipment"}


@app.get("/api/sources")
def sources():
    seed.ensure_seeded()
    items = []
    conn = sqlite3.connect(config.plant_db())
    try:
        for name, domain in table_domains().items():
            count = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            columns = ", ".join(r[1] for r in conn.execute(f"PRAGMA table_info({name})"))
            links = ", ".join(sorted({r[2] for r in conn.execute(f"PRAGMA foreign_key_list({name})")}))
            items.append({"id": name, "name": name, "kind": "SQL Table", "domain": domain,
                          "recordsOrPages": f"{count:,} rows", "lastUpdated": "Seeded today", "status": "Connected",
                          "description": f"Columns: {columns}." + (f" Linked to: {links}." if links else "")})
    finally:
        conn.close()
    for path in documents.files():
        title, sections = documents.parse(path)
        items.append({"id": path.stem, "name": path.name, "kind": "SOP Document",
                      "domain": DOCUMENT_DOMAINS.get(path.name[:6], "All plant"),
                      "recordsOrPages": f"{len(sections)} sections",
                      "lastUpdated": f"{datetime.fromtimestamp(path.stat().st_mtime):%d %b %Y}",
                      "status": "Indexed", "description": title})
    return items
