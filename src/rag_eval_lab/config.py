"""Evaluation threshold configuration."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import ConfigurationError

SUPPORTED_METRICS = {
    "id_context_precision",
    "id_context_recall",
    "citation_accuracy",
    "refusal_accuracy",
    "latency_p95_ms",
    "ragas_faithfulness",
    "ragas_response_relevancy",
    "ragas_context_precision",
    "ragas_context_recall",
}
SUPPORTED_MODES = {"offline", "ragas"}


@dataclass(frozen=True)
class EvaluationConfig:
    schema_version: str
    thresholds: dict[str, float]
    required_metrics_by_mode: dict[str, tuple[str, ...]]

    def metrics_for(self, mode: str) -> tuple[str, ...]:
        try:
            return self.required_metrics_by_mode[mode]
        except KeyError as exc:
            raise ConfigurationError(
                f"No required metric list is configured for mode '{mode}'."
            ) from exc


def _mapping(value: Any, field_name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ConfigurationError(f"'{field_name}' must be a JSON object.")
    return value


def load_config(path: str | Path) -> EvaluationConfig:
    config_path = Path(path)
    if not config_path.is_file():
        raise ConfigurationError(f"Configuration does not exist or is not a file: {config_path}")
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigurationError(
            f"{config_path}: invalid JSON ({exc.msg} at line {exc.lineno})."
        ) from exc
    if not isinstance(raw, dict):
        raise ConfigurationError("The configuration root must be a JSON object.")

    schema_version = raw.get("schema_version")
    if schema_version != "1.0":
        raise ConfigurationError("Only configuration schema_version '1.0' is supported.")

    threshold_raw = _mapping(raw.get("thresholds"), "thresholds")
    thresholds: dict[str, float] = {}
    for name, value in threshold_raw.items():
        if name not in SUPPORTED_METRICS:
            raise ConfigurationError(f"Unsupported threshold metric: {name}")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ConfigurationError(f"Threshold '{name}' must be a number.")
        numeric = float(value)
        if name == "latency_p95_ms":
            if numeric < 0:
                raise ConfigurationError("'latency_p95_ms' cannot be negative.")
        elif not 0 <= numeric <= 1:
            raise ConfigurationError(f"Threshold '{name}' must be between 0 and 1.")
        thresholds[name] = numeric

    modes_raw = _mapping(raw.get("required_metrics_by_mode"), "required_metrics_by_mode")
    required: dict[str, tuple[str, ...]] = {}
    for mode, metrics in modes_raw.items():
        if mode not in SUPPORTED_MODES:
            raise ConfigurationError(f"Unsupported evaluation mode: {mode}")
        if not isinstance(metrics, list) or any(not isinstance(item, str) for item in metrics):
            raise ConfigurationError(f"Required metrics for '{mode}' must be an array of names.")
        if len(set(metrics)) != len(metrics):
            raise ConfigurationError(f"Required metrics for '{mode}' contain duplicates.")
        unknown = sorted(set(metrics) - SUPPORTED_METRICS)
        if unknown:
            raise ConfigurationError(
                f"Unsupported required metric(s) for '{mode}': {', '.join(unknown)}"
            )
        missing_thresholds = sorted(set(metrics) - set(thresholds))
        if missing_thresholds:
            raise ConfigurationError(
                f"Missing threshold(s) for '{mode}': {', '.join(missing_thresholds)}"
            )
        required[mode] = tuple(metrics)

    for mode in SUPPORTED_MODES:
        if mode not in required:
            raise ConfigurationError(f"Missing required metric list for mode '{mode}'.")

    return EvaluationConfig(
        schema_version=schema_version,
        thresholds=thresholds,
        required_metrics_by_mode=required,
    )
