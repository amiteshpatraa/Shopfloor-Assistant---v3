"""Turns model plans into answer parts. Numbers and references come from evidence, never from model text."""
import re

from .sql_tool import MAX_ROWS

QUANTITY = re.compile(r"(^|_)(qty|minutes)$")  # columns that are safe to add up
NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")


def numbers(text: str) -> list[str]:
    return [n.replace(",", "") for n in NUMBER.findall(text)]


def grounding(claims: str, evidence: list) -> tuple[int, list[str]]:
    """Share of numbers in the written answer that appear in the evidence (allowing rounding)."""
    known = [float(n) for item in evidence for n in numbers(str(item))]
    found = numbers(claims)
    missing = []
    for text in found:
        places = len(text.partition(".")[2])
        if not any(abs(round(k, places) - float(text)) < 1e-9 for k in known):
            missing.append(text)
    pct = 100 if not found else round(100 * (len(found) - len(missing)) / len(found))
    return pct, missing


def totals(result: dict) -> list[str]:
    """Row counts and quantity totals, overall and per repeated value. Code does the adding, so the model never has to."""
    rows, columns = result["rows"], result["columns"]
    if not 1 < len(rows) < MAX_ROWS:  # a capped result would give wrong totals
        return []
    amounts = [i for i, c in enumerate(columns) if QUANTITY.search(c) and all(isinstance(r[i], int) for r in rows)]

    def line(label: str, members: list) -> str:
        sums = "".join(f", {columns[i]} {sum(r[i] for r in members)}" for i in amounts)
        return f"{label}: {len(members)} rows{sums}"

    lines = [line("All rows", rows)]
    for i, column in enumerate(columns):
        groups: dict[str, list] = {}
        for row in rows:
            if isinstance(row[i], str):
                groups.setdefault(row[i], []).append(row)
        if sum(map(len, groups.values())) == len(rows) and 1 < len(groups) < len(rows) and len(groups) <= 10:
            lines += [line(f"{column} = {value}", members) for value, members in groups.items()]
    return lines


def pick(results: list[dict], index: int, columns: list[str]):
    """Rows of one query result limited to the named columns, or None if the plan does not fit the data."""
    if not 0 <= index < len(results) or not columns:
        return None
    result = results[index]
    if not result["rows"] or any(c not in result["columns"] for c in columns):
        return None
    at = [result["columns"].index(c) for c in columns]
    return [[row[i] for i in at] for row in result["rows"]]


def build_chart(plan, results: list[dict]) -> dict | None:
    names = plan.value_columns[: 1 if plan.type != "bar" else 2]
    rows = pick(results, plan.query, [plan.label_column, *names])
    if not rows or not all(isinstance(v, (int, float)) for row in rows for v in row[1:]):
        return None
    if plan.type == "pareto":
        rows = sorted(rows, key=lambda r: -r[1])
    rows = rows[:12]
    labels = [str(r[0]) for r in rows]
    series = []
    for i, name in enumerate(names, start=1):
        is_plan = plan.type == "bar" and len(names) == 2 and i == 1
        series.append({"name": name.replace("_", " "), "values": [r[i] for r in rows],
                       "kind": "line" if plan.type == "line" else "plan" if is_plan else "actual"})
    legend = [{"label": f"{'Grey' if s['kind'] == 'plan' else 'Blue'}: {s['name']}",
               "color": "muted" if s["kind"] == "plan" else "data"} for s in series]
    if plan.type == "pareto":
        total, running, cumulative = sum(series[0]["values"]) or 1, 0, []
        for value in series[0]["values"]:
            running += value
            cumulative.append(round(100 * running / total))
        series.append({"name": "Cumulative %", "values": cumulative, "kind": "pareto_line"})
        legend.append({"label": "Orange: cumulative %", "color": "alert"})
    chart = {"type": plan.type, "title": plan.title, "labels": labels, "series": series, "legend": legend}
    if plan.highlight_label in labels:
        chart["highlightIndex"] = labels.index(plan.highlight_label)
    return chart


def build_table(plan, results: list[dict]) -> dict | None:
    if plan.source == "query":
        rows = pick(results, plan.query, plan.columns)
        headers = plan.headers if len(plan.headers) == len(plan.columns) else plan.columns
    else:
        rows, headers = plan.rows, plan.headers
    if not rows or any(len(r) != len(headers) for r in rows) or len(set(headers)) != len(headers):
        return None
    return {"columns": headers, "rows": [["" if v is None else v for v in r] for r in rows[:15]]}


def build_references(chunks: list[dict], used_ids: list[str]) -> list[dict]:
    """Evidence ids are R1, R2... in retrieval order. Unknown ids are dropped."""
    by_id = {f"R{i}": chunk for i, chunk in enumerate(chunks, start=1)}
    references = []
    for ref_id in dict.fromkeys(used.strip(" []").upper() for used in used_ids):
        if chunk := by_id.get(ref_id):
            text = " ".join(chunk["text"].split())
            references.append({
                "id": ref_id, "file": chunk["file"], "title": chunk["title"], "section": chunk["section"],
                "page": chunk["page"], "excerpt": text[:240] + ("…" if len(text) > 240 else ""),
                "url": f"/api/documents/{chunk['file']}#page={chunk['page']}",
            })
    return references
