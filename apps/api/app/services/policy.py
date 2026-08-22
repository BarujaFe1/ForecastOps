"""Decision policy: YAML contract loading and validation.

Canonical contract (PROJECT_CONTEXT_PACK 01_DESIGN_SPEC):
    version: 1
    policy:
      horizon_days, lead_time_days, review_period_days,
      holding_cost_per_unit_day, stockout_cost_per_unit,
      waste_cost_per_unit, service_level_target

Project extension (documented divergence): ``shelf_life_days`` — waste is
expiry-based, so the simulator needs a shelf life to expire inventory.
"""

from __future__ import annotations

import copy
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_POLICY_PATH = REPO_ROOT / "data" / "policies" / "default.yml"
SUPPORTED_VERSION = 1


class PolicyConfig(BaseModel):
    horizon_days: int = Field(default=14, ge=1, le=90)
    lead_time_days: int = Field(default=3, ge=0, le=60)
    review_period_days: int = Field(default=1, ge=1, le=30)
    holding_cost_per_unit_day: float = Field(default=0.35, ge=0.0)
    stockout_cost_per_unit: float = Field(default=8.0, ge=0.0)
    waste_cost_per_unit: float = Field(default=2.5, ge=0.0)
    service_level_target: float = Field(default=0.95, ge=0.5, le=0.99)
    shelf_life_days: int = Field(default=28, ge=1, le=365)

    @field_validator("service_level_target")
    @classmethod
    def _sane_service_level(cls, value: float) -> float:
        if not 0.5 <= value <= 0.99:
            raise ValueError("service_level_target must be within [0.5, 0.99]")
        return value


def load_policy(path: Path | str | None = None) -> PolicyConfig:
    """Load and validate a policy YAML file.

    Defaults come from the canonical contract; any key present in the file
    overrides its default. Unknown keys and unsupported versions fail fast.
    """
    file = Path(path) if path is not None else DEFAULT_POLICY_PATH
    if not file.exists():
        raise FileNotFoundError(f"Policy file not found: {file}")
    raw = yaml.safe_load(file.read_text(encoding="utf-8")) or {}

    if not isinstance(raw, dict):
        raise TypeError(f"Policy file must be a mapping: {file}")
    if raw.get("version") != SUPPORTED_VERSION:
        raise ValueError(
            f"Unsupported policy version {raw.get('version')!r}; expected {SUPPORTED_VERSION}"
        )
    section = raw.get("policy") or {}
    if not isinstance(section, dict):
        raise TypeError("'policy' section must be a mapping")

    data = PolicyConfig().model_dump()
    unknown = set(section) - set(data)
    if unknown:
        raise ValueError(f"Unknown policy keys: {sorted(unknown)}")
    merged = copy.deepcopy(data)
    for key, value in section.items():
        if value is not None:
            merged[key] = value
    return PolicyConfig(**merged)
