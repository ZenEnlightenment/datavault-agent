from __future__ import annotations

import json
import time
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any


def estimate_tokens(value: Any) -> int:
    """A deterministic approximation for trace-level token accounting."""

    text = json.dumps(_to_jsonable(value), ensure_ascii=False, sort_keys=True)
    chinese_chars = sum(1 for char in text if "\u4e00" <= char <= "\u9fff")
    other_chars = max(len(text) - chinese_chars, 0)
    return chinese_chars + max(other_chars // 4, 1)


def _to_jsonable(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, list):
        return [_to_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {key: _to_jsonable(item) for key, item in value.items()}
    return value


class AgentTrace:
    def __init__(self, question: str):
        self.started_at = time.perf_counter()
        self.question = question
        self.steps: list[dict[str, Any]] = []

    def add(self, agent: str, input_value: Any, output_value: Any) -> None:
        self.steps.append(
            {
                "agent": agent,
                "input": _to_jsonable(input_value),
                "output": _to_jsonable(output_value),
                "estimated_input_tokens": estimate_tokens(input_value),
                "estimated_output_tokens": estimate_tokens(output_value),
            }
        )

    def finish(self) -> dict[str, Any]:
        elapsed_ms = round((time.perf_counter() - self.started_at) * 1000, 2)
        total_tokens = sum(
            step["estimated_input_tokens"] + step["estimated_output_tokens"]
            for step in self.steps
        )
        return {
            "question": self.question,
            "elapsed_ms": elapsed_ms,
            "estimated_total_tokens": total_tokens,
            "steps": self.steps,
        }


def write_trace(trace: dict[str, Any], trace_dir: Path | str) -> Path:
    output_dir = Path(trace_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_name = str(int(time.time() * 1000))
    path = output_dir / f"run_{safe_name}.json"
    path.write_text(json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
