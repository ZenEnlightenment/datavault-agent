from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Metric:
    name: str
    expression: str
    description: str


@dataclass(frozen=True)
class Dimension:
    name: str
    column: str
    description: str


@dataclass(frozen=True)
class DomainProfile:
    profile_id: str
    table: str
    date_column: str
    metrics: dict[str, Metric]
    dimensions: dict[str, Dimension]
    allowed_filters: dict[str, str]


@dataclass(frozen=True)
class Intent:
    original_question: str
    metrics: list[str]
    dimensions: list[str]
    time_range: str
    comparisons: list[str] = field(default_factory=list)
    filters: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class QuerySpec:
    table: str
    date_column: str
    metrics: list[Metric]
    dimensions: list[Dimension]
    time_range: str
    comparisons: list[str]
    filters: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    messages: list[str]

