"""Turns model plans into answer parts. Numbers and references come from evidence, never from model text."""
import re

from ..agents.schemas import ChartPlan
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


def _tidy(value: float):
    """312.0 reads as 312. SQL ROUND() returns decimals even for whole minutes."""
    value = round(value, 2)
    return int(value) if value == int(value) else value


def totals(result: dict) -> list[str]:
    """Row counts and quantity totals, overall and per repeated value. Code does the adding, so the model never has to."""
    rows, columns = result["rows"], result["columns"]
    if not 1 < len(rows) < MAX_ROWS:  # a capped result would give wrong totals
        return []
    amounts = [i for i, c in enumerate(columns) if QUANTITY.search(c) and all(isinstance(r[i], (int, float)) for r in rows)]

    def line(label: str, members: list) -> str:
        sums = "".join(f", {columns[i]} {_tidy(sum(r[i] for r in members))}" for i in amounts)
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


def build_chart(plan, results: list[dict], limit: int = 12) -> dict | None:
    names = plan.value_columns[: 1 if plan.type != "bar" else 2]
    rows = pick(results, plan.query, [plan.label_column, *names])
    if not rows or not all(isinstance(v, (int, float)) for row in rows for v in row[1:]):
        return None
    if len({r[0] for r in rows}) < len(rows) and all(QUANTITY.search(n) for n in names):  # one bar per label
        sums: dict = {}
        for label, *values in rows:
            sums[label] = [a + b for a, b in zip(sums.get(label, [0] * len(values)), values)]
        rows = [[label, *values] for label, values in sums.items()]
    if plan.type == "pareto":
        rows = sorted(rows, key=lambda r: -r[1])
    rows = rows[:limit]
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


def detail_chart(results: list[dict], limit: int = 20) -> dict | None:
    """For a chart request the model drew nothing for: bars labelled with every short text column that varies."""
    for result in results:
        rows, columns = result["rows"], result["columns"]
        if not rows:
            continue
        every = range(len(columns))
        numeric = [i for i in every if not columns[i].endswith("_id") and all(isinstance(r[i], (int, float)) for r in rows)]
        values = [i for i in numeric if QUANTITY.search(columns[i])][:2] or numeric[-1:]
        text = [i for i in every if all(isinstance(r[i], str) and len(r[i]) <= 45 for r in rows)]
        shown = ([i for i in text if len({r[i] for r in rows}) > 1] or text)[:3]
        if not values or not shown:
            continue
        named = [[" · ".join(re.sub(r"^\d{4}-", "", r[i]) for i in shown), *(r[i] for i in values)] for r in rows]
        names = [columns[i] for i in values]
        label_count = len({r[0] for r in named})
        title = f"{', '.join(names)} by {', '.join(columns[i] for i in shown)}".replace("_", " ").capitalize()
        if label_count > limit:
            title += f" (first {limit} of {label_count})"
        plan = ChartPlan(type="bar", title=title, query=0, label_column="", value_columns=names, highlight_label="")
        return build_chart(plan, [{"columns": ["", *names], "rows": named}], limit)
    return None


def split_as_asked(results: list[dict], question: str) -> list[dict]:
    """Results split by two or more things the question names, such as machine and reason."""
    words = {w.removesuffix("s") for w in re.findall(r"[a-z]+", question.lower())}

    def named(result: dict) -> int:
        count = 0
        for i, column in enumerate(result["columns"]):
            parts = [p for p in column.split("_") if p != "name"]
            values = {row[i] for row in result["rows"]}
            count += bool(parts) and parts[-1] in words and len(values) > 1 and all(isinstance(v, str) for v in values)
        return count

    return [r for r in results if named(r) >= 2]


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
