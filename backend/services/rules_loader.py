import json
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field


class RuleItem(BaseModel):
    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    severity: Literal["low", "medium", "high", "critical"] = "medium"
    applies_to: list[str] = Field(default_factory=list)
    description: str = Field(..., min_length=1)


class RulesConfig(BaseModel):
    version: str = "1.0"
    rules: list[RuleItem]


def load_rules(rules_path: str | Path | None = None) -> RulesConfig:
    """Load and validate custom PR review rules from rules.json."""
    default_path = Path(__file__).resolve().parent.parent / "rules.json"
    target = Path(rules_path) if rules_path else default_path

    raw_data = json.loads(target.read_text(encoding="utf-8"))
    return RulesConfig.model_validate(raw_data)