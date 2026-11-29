"""The structured replies expected from the model, one per agent."""
from typing import Literal

from pydantic import BaseModel, Field


class Focus(BaseModel):
    line: str
    part: str
    customer: str
    period: str


class Route(BaseModel):
    intent: Literal["quick", "knowledge", "data", "analysis"]
    use_documents: bool
    standalone_question: str
    search_query: str
    reason: str = Field(description="One short sentence")
    reply: str
    focus: Focus


class SqlPlan(BaseModel):
    reason: str = Field(description="What will be fetched and why, in one or two sentences")
    queries: list[str] = Field(description="1 to 3 SQLite SELECT statements")


class Verdict(BaseModel):
    # reason comes first so the model decides after thinking it through, not before
    reason: str = Field(description="One or two short sentences")
    passed: bool
    feedback: str


class Insight(BaseModel):
    findings: list[str]
    impact: str
    actions: list[str]
    used_refs: list[str]


class Kpi(BaseModel):
    label: str
    value: str
    tone: Literal["alert", "data", "none"]


class ChartPlan(BaseModel):
    type: Literal["bar", "line", "pareto"]
    title: str
    query: int = Field(description="Index of the query result to plot")
    label_column: str
    value_columns: list[str] = Field(description="1 or 2 numeric columns. For plan vs actual, plan first")
    highlight_label: str


class TablePlan(BaseModel):
    source: Literal["query", "document"]
    query: int = Field(description="Query result index when source is query, else 0")
    columns: list[str] = Field(description="Column names from that query, or empty for document")
    headers: list[str]
    rows: list[list[str]] = Field(description="Only for document: the rows. Empty for query")


class Draft(BaseModel):
    summary: str
    highlight: str = Field(description="Short exact substring of summary to show in bold, or empty")
    kpis: list[Kpi]
    chart: ChartPlan | None
    table: TablePlan | None
    used_refs: list[str]
    remember: list[str]
