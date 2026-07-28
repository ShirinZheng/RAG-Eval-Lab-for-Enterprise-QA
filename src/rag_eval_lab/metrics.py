"""Deterministic metrics and aggregate release gates."""

from __future__ import annotations

import math
from collections.abc import Iterable
from typing import Any

from .config import EvaluationConfig
from .models import EvaluationSample


def id_context_precision(
    retrieved_context_ids: Iterable[str], reference_context_ids: Iterable[str]
) -> float:
    """Return average precision over ranked IDs, with explicit empty-set behavior."""
    retrieved = list(retrieved_context_ids)
    relevant = set(reference_context_ids)
    if not relevant:
        return 1.0 if not retrieved else 0.0

    hits = 0
    precision_sum = 0.0
    for rank, context_id in enumerate(retrieved, start=1):
        if context_id in relevant:
            hits += 1
            precision_sum += hits / rank
    return precision_sum / hits if hits else 0.0


def id_context_recall(
    retrieved_context_ids: Iterable[str], reference_context_ids: Iterable[str]
) -> float:
    retrieved = set(retrieved_context_ids)
    relevant = set(reference_context_ids)
    if not relevant:
        return 1.0 if not retrieved else 0.0
    return len(retrieved & relevant) / len(relevant)


def citation_accuracy(
    citations: Iterable[str], reference_context_ids: Iterable[str], expected_behavior: str
) -> float:
    """Return F1 over unique cited and expected source IDs."""
    cited = set(citations)
    relevant = set(reference_context_ids)
    if expected_behavior == "refuse":
        return 1.0 if not cited else 0.0
    if not cited or not relevant:
        return 0.0

    true_positive = len(cited & relevant)
    precision = true_positive / len(cited)
    recall = true_positive / len(relevant)
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def refusal_accuracy(expected_behavior: str, refused: bool) -> float:
    return float(refused is (expected_behavior == "refuse"))


def score_offline(sample: EvaluationSample) -> dict[str, float]:
    return {
        "id_context_precision": id_context_precision(
            sample.retrieved_context_ids, sample.reference_context_ids
        ),
        "id_context_recall": id_context_recall(
            sample.retrieved_context_ids, sample.reference_context_ids
        ),
        "citation_accuracy": citation_accuracy(
            sample.citations, sample.reference_context_ids, sample.expected_behavior
        ),
        "refusal_accuracy": refusal_accuracy(sample.expected_behavior, sample.refused),
        "latency_ms": sample.latency_ms,
    }


def percentile(values: Iterable[float], percentage: float) -> float:
    """Return the nearest-rank percentile, which is conservative for small test sets."""
    ordered = sorted(values)
    if not ordered:
        raise ValueError("Cannot calculate a percentile for an empty collection.")
    if not 0 < percentage <= 1:
        raise ValueError("Percentage must be greater than 0 and less than or equal to 1.")
    index = max(0, math.ceil(percentage * len(ordered)) - 1)
    return float(ordered[index])


def aggregate_results(results: list[dict[str, Any]]) -> dict[str, float]:
    if not results:
        raise ValueError("Cannot aggregate an empty result set.")

    metric_names: set[str] = set()
    for result in results:
        metric_names.update(result["metrics"])

    aggregates: dict[str, float] = {}
    for name in sorted(metric_names):
        if name == "latency_ms":
            continue
        values = [
            float(result["metrics"][name])
            for result in results
            if result["metrics"].get(name) is not None
        ]
        if values:
            aggregates[name] = sum(values) / len(values)

    latencies = [float(result["metrics"]["latency_ms"]) for result in results]
    aggregates["latency_p50_ms"] = percentile(latencies, 0.5)
    aggregates["latency_p95_ms"] = percentile(latencies, 0.95)
    return aggregates


def evaluate_gates(
    aggregates: dict[str, float], config: EvaluationConfig, mode: str
) -> list[dict[str, Any]]:
    decisions: list[dict[str, Any]] = []
    for metric in config.metrics_for(mode):
        threshold = config.thresholds[metric]
        actual = aggregates.get(metric)
        comparator = "<=" if metric == "latency_p95_ms" else ">="
        passed = actual is not None and (
            actual <= threshold if comparator == "<=" else actual >= threshold
        )
        decisions.append(
            {
                "metric": metric,
                "actual": actual,
                "threshold": threshold,
                "comparator": comparator,
                "passed": passed,
            }
        )
    return decisions
