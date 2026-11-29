"""Reads the PDFs in backend/documents, splits them into numbered sections and searches them.
A reference is always built from these chunks, so file, section and page can never be made up by the model.
"""
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

from pypdf import PdfReader

from .. import config

HEADING = re.compile(r"^(\d{1,2}(?:\.\d{1,2})?)\.?\s+([A-Z][^.:]{2,80})$")


def files() -> list[Path]:
    return sorted(config.DOCUMENT_DIR.glob("*.pdf"))


@lru_cache(maxsize=64)
def _parse(path: Path, modified: int) -> tuple[str, tuple[dict, ...]]:
    """(document title, sections). A section keeps the page it starts on."""
    pages = [page.extract_text() or "" for page in PdfReader(path).pages]
    lines = [(number, line.strip()) for number, text in enumerate(pages, start=1) for line in text.splitlines()]
    title = next((line for _, line in lines if line), path.stem)
    sections: list[dict] = []
    for page, line in lines:
        if HEADING.match(line):
            sections.append({"section": line, "page": page, "lines": []})
        elif sections and line:
            sections[-1]["lines"].append(line)
    if not sections:  # no numbered headings: cite whole pages
        sections = [{"section": f"Page {n}", "page": n, "lines": [t]} for n, t in enumerate(pages, start=1) if t.strip()]
    chunks = tuple(
        {"file": path.name, "title": title, "section": s["section"], "page": s["page"], "text": "\n".join(s["lines"])}
        for s in sections
    )
    return title, chunks


def parse(path: Path) -> tuple[str, tuple[dict, ...]]:
    return _parse(path, path.stat().st_mtime_ns)  # re-read only when the file changes


def search(query: str, top_k: int = 5) -> list[dict]:
    # ponytail: keyword search (FTS5, zero tokens). Switch to embeddings when documents outgrow it.
    words = re.findall(r"[A-Za-z0-9]{3,}", query)
    if not words:
        return []
    chunks = [chunk for path in files() for chunk in parse(path)[1]]
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("CREATE VIRTUAL TABLE doc USING fts5(file, title, section, body, tokenize = 'porter')")
        conn.executemany("INSERT INTO doc (rowid, file, title, section, body) VALUES (?, ?, ?, ?, ?)",
                         [(i, c["file"], c["title"], c["section"], c["text"]) for i, c in enumerate(chunks)])
        match = " OR ".join(f'"{word}"' for word in words)
        rows = conn.execute("SELECT rowid FROM doc WHERE doc MATCH ? ORDER BY bm25(doc, 1.0, 2.0, 3.0, 1.0) LIMIT ?",
                            (match, top_k)).fetchall()
        return [chunks[row[0]] for row in rows]
    finally:
        conn.close()
