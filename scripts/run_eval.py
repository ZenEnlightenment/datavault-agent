from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from datavault_agent.pipeline import run_pipeline

EVAL_PATH = ROOT / "examples" / "eval_questions.jsonl"
REPORT_DIR = ROOT / "reports"
TRACE_DIR = ROOT / "runs" / "eval"


def load_cases() -> list[dict[str, object]]:
    return [
        json.loads(line)
        for line in EVAL_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    for case in load_cases():
        output = run_pipeline(str(case["question"]), trace_dir=TRACE_DIR)
        intent = output["intent"]
        metric_hit = case["expected_metric"] in intent["metrics"]
        expected_dimension = case.get("expected_dimension")
        dimension_hit = (
            expected_dimension is None
            or expected_dimension in intent["dimensions"]
        )
        results.append(
            {
                "question": case["question"],
                "metric_hit": metric_hit,
                "dimension_hit": dimension_hit,
                "validation_ok": output["validation"]["ok"],
                "row_count": len(output["rows"]),
                "elapsed_ms": output["trace"]["elapsed_ms"],
                "estimated_tokens": output["trace"]["estimated_total_tokens"],
                "trace_path": output["trace_path"],
            }
        )

    total = len(results)
    summary = {
        "cases": total,
        "metric_hit_rate": round(sum(item["metric_hit"] for item in results) / total, 4),
        "dimension_hit_rate": round(sum(item["dimension_hit"] for item in results) / total, 4),
        "sql_validation_pass_rate": round(sum(item["validation_ok"] for item in results) / total, 4),
        "avg_elapsed_ms": round(statistics.mean(item["elapsed_ms"] for item in results), 2),
        "total_estimated_tokens": sum(item["estimated_tokens"] for item in results),
        "avg_estimated_tokens": round(statistics.mean(item["estimated_tokens"] for item in results), 2),
    }
    payload = {"summary": summary, "results": results}
    json_path = REPORT_DIR / "eval_report.json"
    md_path = REPORT_DIR / "eval_report.md"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(render_markdown(payload), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")


def render_markdown(payload: dict[str, object]) -> str:
    summary = payload["summary"]
    lines = [
        "# DataVault Agent Evaluation Report",
        "",
        f"- Cases: {summary['cases']}",
        f"- Metric hit rate: {summary['metric_hit_rate']:.0%}",
        f"- Dimension hit rate: {summary['dimension_hit_rate']:.0%}",
        f"- SQL validation pass rate: {summary['sql_validation_pass_rate']:.0%}",
        f"- Average latency: {summary['avg_elapsed_ms']} ms",
        f"- Total estimated tokens: {summary['total_estimated_tokens']}",
        f"- Average estimated tokens per question: {summary['avg_estimated_tokens']}",
        "",
        "| Question | Metric | Dimension | SQL Valid | Rows | Tokens |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for item in payload["results"]:
        lines.append(
            "| {question} | {metric} | {dimension} | {valid} | {rows} | {tokens} |".format(
                question=item["question"],
                metric="yes" if item["metric_hit"] else "no",
                dimension="yes" if item["dimension_hit"] else "no",
                valid="yes" if item["validation_ok"] else "no",
                rows=item["row_count"],
                tokens=item["estimated_tokens"],
            )
        )
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
