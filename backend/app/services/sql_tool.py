"""Guarded read-only SQL, plus the database description given to the Data analyst."""
import sqlite3
import time

from .. import config
from ..database import seed

MAX_ROWS = 50
_ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}


def _connect() -> sqlite3.Connection:
    return sqlite3.connect(config.plant_db().as_uri() + "?mode=ro", uri=True)


def schema_text() -> str:
    return seed.SCHEMA.read_text(encoding="utf-8")


def reference_values() -> str:
    """Exact names, so the model filters on values that exist."""
    conn = _connect()
    try:
        pairs = [("production_lines", "line_name"), ("machines", "machine_name"), ("products", "product_name"),
                 ("downtime_reasons", "reason_name"), ("defect_types", "defect_name"), ("customers", "customer_name")]
        return "\n".join(
            f"{column}: " + ", ".join(r[0] for r in conn.execute(f"SELECT {column} FROM {table}"))
            for table, column in pairs
        )
    finally:
        conn.close()


def run_sql(sql: str, timeout_s: float = 3.0) -> dict:
    """Run one model-written query. The SQL is untrusted: read-only file, read-only authorizer, row and time caps."""
    conn = _connect()
    tables: set[str] = set()

    def authorize(action, arg1, *_):
        if action not in _ALLOWED:
            return sqlite3.SQLITE_DENY
        if action == sqlite3.SQLITE_READ and arg1 and not arg1.startswith("sqlite_") and arg1 != "meta":
            tables.add(arg1)
        return sqlite3.SQLITE_OK

    deadline = time.monotonic() + timeout_s
    try:
        real = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)  # no giant strings or blobs
        conn.set_authorizer(authorize)
        conn.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)
        cursor = conn.execute(sql)  # sqlite3 rejects more than one statement
        if cursor.description is None:
            raise sqlite3.ProgrammingError("Only SELECT queries are allowed")
        columns = [c[0] for c in cursor.description]
        rows = [["<binary>" if isinstance(v, bytes) else v for v in r] for r in cursor.fetchmany(MAX_ROWS)]
        return {"sql": sql, "columns": columns, "rows": rows, "tables": sorted(tables & real), "error": None}
    except (sqlite3.Error, sqlite3.Warning) as err:
        return {"sql": sql, "columns": [], "rows": [], "tables": [], "error": str(err)}
    finally:
        conn.close()
