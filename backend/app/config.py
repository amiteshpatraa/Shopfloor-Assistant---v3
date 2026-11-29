"""Paths and settings. Values come from backend/.env."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent  # backend/
load_dotenv(ROOT / ".env")

PROMPT_DIR = ROOT / "prompts"
DOCUMENT_DIR = ROOT / "documents"


def data_dir() -> Path:
    path = Path(os.getenv("DATA_DIR") or ROOT / "data")
    path.mkdir(parents=True, exist_ok=True)
    return path


def plant_db() -> Path:
    return data_dir() / "shopfloor.db"
