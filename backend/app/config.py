"""Paths and settings. Values come from backend/.env."""
import os
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent  # backend/
load_dotenv(ROOT / ".env")

ON_VERCEL = bool(os.getenv("VERCEL"))
if ON_VERCEL:  # servers run in UTC; "today" must mean the plant's day (Pune)
    os.environ["TZ"] = "IST-5:30"  # POSIX form: no zone files needed, India has no daylight saving
    time.tzset()

PROMPT_DIR = ROOT / "prompts"
DOCUMENT_DIR = ROOT / "documents"


def data_dir() -> Path:
    # Vercel's disk is read-only except /tmp, which does not last: the plant data is rebuilt there on each start
    path = Path(os.getenv("DATA_DIR") or ("/tmp/data" if ON_VERCEL else ROOT / "data"))
    path.mkdir(parents=True, exist_ok=True)
    return path


def plant_db() -> Path:
    return data_dir() / "shopfloor.db"
