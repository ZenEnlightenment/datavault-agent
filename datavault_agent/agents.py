from __future__ import annotations

import sqlite3
from pathlib import Path

from datavault_agent.models import DomainProfile, Intent, QuerySpec, ValidationResult


class PlannerAgent:
    """Extracts a compact business intent from a natural language question."""

    metric_aliases = {
        "销售额": "revenue",
        "收入": "revenue",
        "订单": "orders",
        "客单价": "avg_order_value",
    }
    dimension_aliases = {
        "区域": "region",
        "地区": "region",
        "产品": "product_category",
        "品类": "product_category",
        "渠道": "channel",
    }

    def plan(self, question: str) -> Intent:
        metrics = [
            metric for label, metric in self.metric_aliases.items() if label in question
        ]
        dimensions = [
            dimension for label, dimension in self.dimension_aliases.items() if label in question
        ]
        comparisons = []
        if "同比" in question:
            comparisons.append("year_over_year")
        if "环比" in question:
            comparisons.append("period_over_period")

        time_range = "current_month"
        if "上月" in question:
            time_range = "previous_month"
        elif "本周" in question:
            time_range = "current_week"
        elif "今年" in question:
            time_range = "current_year"

        return Intent(
            original_question=question,
            metrics=metrics or ["revenue"],
            dimensions=dimensions,
            time_range=time_range,
            comparisons=comparisons,
        )


class DomainMapperAgent:
    """Grounds the planner output against a trusted domain profile."""

    def map(self, intent: Intent, profile: DomainProfile) -> QuerySpec:
        unknown_metrics = [item for item in intent.metrics if item not in profile.metrics]
        unknown_dimensions = [
            item for item in intent.dimensions if item not in profile.dimensions
        ]
        if unknown_metrics or unknown_dimensions:
            details = ", ".join(unknown_metrics + unknown_dimensions)
            raise ValueError(f"Unsupported business fields: {details}")

        return QuerySpec(
            table=profile.table,
            date_column=profile.date_column,
            metrics=[profile.metrics[item] for item in intent.metrics],
            dimensions=[profile.dimensions[item] for item in intent.dimensions],
            time_range=intent.time_range,
            comparisons=intent.comparisons,
            filters=intent.filters,
        )


class SQLAgent:
    """Turns a grounded query spec into read-only SQL."""

    time_windows = {
        "current_month": "'2026-05-01'",
        "previous_month": "'2026-04-01'",
        "current_week": "'2026-05-04'",
        "current_year": "'2026-01-01'",
    }

    def generate(self, spec: QuerySpec) -> str:
        select_parts = [f"{dim.column} AS {dim.name}" for dim in spec.dimensions]
        select_parts.extend(f"{metric.expression} AS {metric.name}" for metric in spec.metrics)

        select_clause = ",\n    ".join(select_parts)
        group_columns = ", ".join(dim.column for dim in spec.dimensions)
        group_clause = f"\nGROUP BY {group_columns}" if group_columns else ""
        order_clause = f"\nORDER BY {spec.metrics[0].name} DESC"
        start_expr = self.time_windows[spec.time_range]

        return (
            f"SELECT\n"
            f"    {select_clause}\n"
            f"FROM {spec.table}\n"
            f"WHERE {spec.date_column} >= {start_expr}"
            f"{group_clause}"
            f"{order_clause};"
        )


class ValidatorAgent:
    """Applies deterministic guardrails before execution."""

    forbidden = ["insert", "update", "delete", "drop", "alter", "truncate"]

    def validate(self, sql: str, spec: QuerySpec) -> ValidationResult:
        messages = []
        lowered = sql.lower()
        for keyword in self.forbidden:
            if keyword in lowered:
                messages.append(f"Forbidden SQL keyword detected: {keyword}")
        if spec.table.lower() not in lowered:
            messages.append("SQL does not reference the approved domain table.")
        if not lowered.strip().startswith("select"):
            messages.append("Only SELECT statements are allowed.")
        if spec.date_column.lower() not in lowered:
            messages.append("SQL is missing the required date guardrail.")

        if not messages:
            messages.append("SQL passed read-only and domain guardrail checks.")
        return ValidationResult(ok=len(messages) == 1, messages=messages)


class ExecutorAgent:
    """Executes validated read-only SQL against the local SQLite demo database."""

    def __init__(self, db_path: Path | str):
        self.db_path = Path(db_path)

    def execute(self, sql: str) -> list[dict[str, object]]:
        if not self.db_path.exists():
            raise FileNotFoundError(
                f"Demo database not found: {self.db_path}. "
                "Run `python scripts/init_demo_db.py` first."
            )

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(sql).fetchall()
            return [dict(row) for row in rows]


class ReportAgent:
    """Converts result rows into a concise business-facing answer."""

    def summarize(self, intent: Intent, rows: list[dict[str, object]]) -> str:
        if not rows:
            return "未查询到符合条件的数据。"
        leader = rows[0]
        metric_name = next((key for key in ["revenue", "orders", "avg_order_value"] if key in leader), None)
        if "region" in leader:
            return (
                f"本次问题为：{intent.original_question}。"
                f"真实 SQLite 样例数据查询显示，{leader['region']}排名第一，"
                f"{metric_name or 'metric'} 为 {leader.get(metric_name, 'N/A')}。"
                "建议优先复盘领先分组的渠道、品类和区域结构。"
            )
        return (
            f"本次问题为：{intent.original_question}。"
            f"当前统计 {metric_name or 'metric'} 为 {leader.get(metric_name, 'N/A')}。"
        )
