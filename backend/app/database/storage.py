"""App storage: chats with their memory, runs, cache and evaluation results.
Postgres (Supabase) when DATABASE_URL is set, else data/app.db.
Kept apart from data/shopfloor.db, the only database agent SQL can touch.
"""
import json
import os
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime
from urllib.parse import quote, unquote

from ..config import data_dir


TABLE = ("CREATE TABLE IF NOT EXISTS docs "
         "(kind TEXT, id TEXT, created DOUBLE PRECISION, doc TEXT, PRIMARY KEY (kind, id))")
_ready: set[str] = set()  # Postgres URLs whose table exists


def execute(conn, sql: str, params: tuple = ()):
    """SQL is written for SQLite. Postgres keeps the table in its own schema, which Supabase's web API does not expose."""
    if not isinstance(conn, sqlite3.Connection):
        sql = sql.replace("?", "%s").replace(" docs ", " shopfloor.docs ")
    return conn.execute(sql, params)


def encoded(url: str) -> str:
    """Percent-encode the password. Pasted as typed, symbols such as # / ? break the address."""
    scheme, _, rest = url.strip().partition("://")
    login, at, host = rest.rpartition("@")
    user, colon, password = login.partition(":")
    if not (at and colon):
        return url
    # ponytail: a password that literally contains %XX is read as already encoded
    return f"{scheme}://{user}:{quote(unquote(password), safe='')}@{host}"


@contextmanager
def app_db():
    """One transaction: commit on success, rollback on error."""
    if url := os.getenv("DATABASE_URL"):
        import psycopg

        # ponytail: one connection per call. Add a pool if latency matters.
        # prepare_threshold=None: Supabase's transaction pooler cannot keep prepared statements.
        with psycopg.connect(encoded(url), prepare_threshold=None, connect_timeout=10) as conn:
            if url not in _ready:
                conn.execute("SELECT pg_advisory_xact_lock(hashtext('shopfloor.docs'))")  # two cold starts at once
                conn.execute("CREATE SCHEMA IF NOT EXISTS shopfloor")
                execute(conn, TABLE)
                conn.commit()
                _ready.add(url)
            yield conn
        return
    conn = sqlite3.connect(data_dir() / "app.db", timeout=10)
    try:
        conn.execute(TABLE)
        with conn:
            yield conn
    finally:
        conn.close()


def put(conn, kind: str, key: str, doc, created: float | None = None) -> None:
    execute(
        conn,
        "INSERT INTO docs VALUES (?, ?, ?, ?) "
        "ON CONFLICT (kind, id) DO UPDATE SET created = excluded.created, doc = excluded.doc",
        (kind, key, created or time.time(), json.dumps(doc)),
    )


def row(kind: str, key: str) -> tuple[float, dict] | None:
    with app_db() as conn:
        found = execute(conn, "SELECT created, doc FROM docs WHERE kind = ? AND id = ?", (kind, key)).fetchone()
    return (found[0], json.loads(found[1])) if found else None


def get(kind: str, key: str, max_age_s: float | None = None):
    found = row(kind, key)
    if not found or (max_age_s is not None and time.time() - found[0] > max_age_s):
        return None
    return found[1]


def latest(kind: str, limit: int) -> list[tuple[float, dict]]:
    with app_db() as conn:
        rows = execute(
            conn, "SELECT created, doc FROM docs WHERE kind = ? ORDER BY created DESC LIMIT ?", (kind, limit)
        ).fetchall()
    return [(created, json.loads(doc)) for created, doc in rows]


def delete(kind: str, key: str) -> None:
    with app_db() as conn:
        execute(conn, "DELETE FROM docs WHERE kind = ? AND id = ?", (kind, key))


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
        # two follow-ups must not overwrite each other
        if isinstance(conn, sqlite3.Connection):
            conn.execute("BEGIN IMMEDIATE")
        else:
            execute(conn, "SELECT pg_advisory_xact_lock(hashtext(?))", (chat_id,))
        found = execute(conn, "SELECT doc FROM docs WHERE kind = 'chat' AND id = ?", (chat_id,)).fetchone()
        chat = json.loads(found[0]) if found else {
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
