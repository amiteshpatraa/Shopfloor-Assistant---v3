"""App storage in data/app.db: chats with their memory, runs, cache and evaluation results.
Kept apart from data/shopfloor.db, the only file agent SQL can touch.
"""
import json
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime

from ..config import data_dir


@contextmanager
def app_db():
    conn = sqlite3.connect(data_dir() / "app.db", timeout=10)
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS docs "
            "(kind TEXT, id TEXT, created REAL, doc TEXT, PRIMARY KEY (kind, id))"
        )
        with conn:  # commit on success, rollback on error
            yield conn
    finally:
        conn.close()


def put(conn, kind: str, key: str, doc, created: float | None = None) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO docs VALUES (?, ?, ?, ?)",
        (kind, key, created or time.time(), json.dumps(doc)),
    )


def get(kind: str, key: str, max_age_s: float | None = None):
    with app_db() as conn:
        row = conn.execute(
            "SELECT created, doc FROM docs WHERE kind = ? AND id = ?", (kind, key)
        ).fetchone()
    if not row or (max_age_s is not None and time.time() - row[0] > max_age_s):
        return None
    return json.loads(row[1])


def latest(kind: str, limit: int) -> list[tuple[float, dict]]:
    with app_db() as conn:
        rows = conn.execute(
            "SELECT created, doc FROM docs WHERE kind = ? ORDER BY created DESC LIMIT ?",
            (kind, limit),
        ).fetchall()
    return [(created, json.loads(doc)) for created, doc in rows]


def delete(kind: str, key: str) -> None:
    with app_db() as conn:
        conn.execute("DELETE FROM docs WHERE kind = ? AND id = ?", (kind, key))


def when(created: float) -> str:
    moment = datetime.fromtimestamp(created)
    days = (datetime.now().date() - moment.date()).days
    day = "Today" if days == 0 else "Yesterday" if days == 1 else moment.strftime("%d %b")
    return f"{day} · {moment:%H:%M}"


def save_run(question: str, plant_function: str, chat_id: str | None, result: dict) -> tuple[dict, str]:
    """Append the turn to its chat and store the run, in one transaction."""
    now = time.time()
    run_id = result["run"]["runId"]
    chat_id = chat_id or f"chat-{run_id.removeprefix('run-')}"
    clock = f"{datetime.fromtimestamp(now):%H:%M}"
    with app_db() as conn:
        conn.execute("BEGIN IMMEDIATE")  # two follow-ups must not overwrite each other
        row = conn.execute(
            "SELECT doc FROM docs WHERE kind = 'chat' AND id = ?", (chat_id,)
        ).fetchone()
        chat = json.loads(row[0]) if row else {
            "id": chat_id,
            "title": question[:32] + ("…" if len(question) > 32 else ""),
            "subtitle": f"{plant_function} · {clock}",
            "plantFunction": plant_function,
            "turns": [],
        }
        if result.get("memory") is not None:
            chat["memory"] = result["memory"]
        chat["turns"].append({
            "sql": result.get("sql", ""),
            "id": f"turn-{run_id.removeprefix('run-')}",
            "question": question,
            "runId": run_id,
            "answer": result["answer"],
            "timestamp": clock,
        })
        put(conn, "chat", chat_id, chat, now)
        run = {**result["run"], "chatId": chat_id, "query": question, "plantFunction": plant_function}
        put(conn, "run", run_id, run, now)
    return chat, run_id
