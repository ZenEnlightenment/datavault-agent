from __future__ import annotations

import argparse
import json

from datavault_agent.pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the DataVault Agent demo.")
    parser.add_argument("question", help="Business question in natural language.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON output.",
    )
    parser.add_argument(
        "--db",
        default=None,
        help="Path to the SQLite demo database.",
    )
    parser.add_argument(
        "--trace-dir",
        default="runs",
        help="Directory for Agent trace JSON files.",
    )
    args = parser.parse_args()

    kwargs = {"trace_dir": args.trace_dir}
    if args.db:
        kwargs["db_path"] = args.db
    result = run_pipeline(args.question, **kwargs)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print("=== Intent ===")
    print(json.dumps(result["intent"], ensure_ascii=False, indent=2))
    print("\n=== SQL ===")
    print(result["sql"])
    print("\n=== Validation ===")
    for message in result["validation"]["messages"]:
        print(f"- {message}")
    print("\n=== Rows ===")
    print(json.dumps(result["rows"], ensure_ascii=False, indent=2))
    print("\n=== Summary ===")
    print(result["summary"])
    print("\n=== Trace ===")
    print(f"estimated_total_tokens: {result['trace']['estimated_total_tokens']}")
    print(f"elapsed_ms: {result['trace']['elapsed_ms']}")
    print(f"trace_path: {result['trace_path']}")


if __name__ == "__main__":
    main()
