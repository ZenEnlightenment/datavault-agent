from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from datavault_agent.agents import (
    DomainMapperAgent,
    ExecutorAgent,
    PlannerAgent,
    ReportAgent,
    SQLAgent,
    ValidatorAgent,
)
from datavault_agent.domain import load_domain_profile
from datavault_agent.observability import AgentTrace, write_trace


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "demo_sales.sqlite"


def run_pipeline(
    question: str,
    db_path: Path | str = DEFAULT_DB_PATH,
    trace_dir: Path | str | None = None,
) -> dict[str, object]:
    profile = load_domain_profile()
    trace = AgentTrace(question)
    planner = PlannerAgent()
    mapper = DomainMapperAgent()
    sql_agent = SQLAgent()
    validator = ValidatorAgent()
    executor = ExecutorAgent(db_path)
    reporter = ReportAgent()

    intent = planner.plan(question)
    trace.add("PlannerAgent", question, intent)
    spec = mapper.map(intent, profile)
    trace.add("DomainMapperAgent", intent, spec)
    sql = sql_agent.generate(spec)
    trace.add("SQLAgent", spec, sql)
    validation = validator.validate(sql, spec)
    trace.add("ValidatorAgent", sql, validation)
    rows = executor.execute(sql) if validation.ok else []
    trace.add("ExecutorAgent", sql, rows)
    summary = reporter.summarize(intent, rows) if validation.ok else "SQL 未通过校验。"
    trace.add("ReportAgent", rows, summary)
    trace_payload = trace.finish()
    trace_path = str(write_trace(trace_payload, trace_dir)) if trace_dir else None

    return {
        "intent": asdict(intent),
        "query_spec": asdict(spec),
        "sql": sql,
        "validation": asdict(validation),
        "rows": rows,
        "summary": summary,
        "trace": trace_payload,
        "trace_path": trace_path,
    }
