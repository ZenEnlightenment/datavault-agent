from __future__ import annotations

from pathlib import Path

import yaml

from datavault_agent.models import Dimension, DomainProfile, Metric


DEFAULT_PROFILE_PATH = Path(__file__).resolve().parent.parent / "configs" / "sales_domain.yaml"


def load_domain_profile(path: Path | str = DEFAULT_PROFILE_PATH) -> DomainProfile:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    metrics = {
        name: Metric(
            name=name,
            expression=item["expression"],
            description=item.get("description", ""),
        )
        for name, item in raw["metrics"].items()
    }
    dimensions = {
        name: Dimension(
            name=name,
            column=item["column"],
            description=item.get("description", ""),
        )
        for name, item in raw["dimensions"].items()
    }
    return DomainProfile(
        profile_id=raw["profile_id"],
        table=raw["table"],
        date_column=raw["date_column"],
        metrics=metrics,
        dimensions=dimensions,
        allowed_filters=raw.get("allowed_filters", {}),
    )

