import pytest

from rag_eval_lab.config import EvaluationConfig
from rag_eval_lab.metrics import (
    aggregate_results,
    citation_accuracy,
    evaluate_gates,
    id_context_precision,
    id_context_recall,
    percentile,
    refusal_accuracy,
)


@pytest.mark.parametrize(
    ("retrieved", "reference", "expected"),
    [
        (["a", "b"], ["a", "b"], 1.0),
        (["noise", "a"], ["a"], 0.5),
        (["noise"], ["a"], 0.0),
        ([], [], 1.0),
        (["noise"], [], 0.0),
    ],
)
def test_id_context_precision(retrieved, reference, expected):
    assert id_context_precision(retrieved, reference) == expected


@pytest.mark.parametrize(
    ("retrieved", "reference", "expected"),
    [
        (["a", "noise"], ["a", "b"], 0.5),
        (["a", "b"], ["a", "b"], 1.0),
        ([], [], 1.0),
        (["noise"], [], 0.0),
    ],
)
def test_id_context_recall(retrieved, reference, expected):
    assert id_context_recall(retrieved, reference) == expected


def test_citation_accuracy_rewards_correct_and_complete_citations():
    assert citation_accuracy(["a", "b"], ["a", "b"], "answer") == 1.0


def test_citation_accuracy_penalizes_missing_and_invalid_citations():
    assert citation_accuracy(["a", "invalid"], ["a", "b"], "answer") == 0.5


def test_refusal_citation_accuracy_requires_no_citations():
    assert citation_accuracy([], [], "refuse") == 1.0
    assert citation_accuracy(["fabricated"], [], "refuse") == 0.0


def test_refusal_accuracy_checks_both_directions():
    assert refusal_accuracy("refuse", True) == 1.0
    assert refusal_accuracy("answer", False) == 1.0
    assert refusal_accuracy("refuse", False) == 0.0
    assert refusal_accuracy("answer", True) == 0.0


def test_percentile_uses_conservative_nearest_rank():
    assert percentile([10, 20, 30, 40], 0.95) == 40
    assert percentile([10, 20, 30, 40], 0.5) == 20


def test_aggregate_ignores_not_applicable_semantic_scores():
    results = [
        {"metrics": {"latency_ms": 100, "ragas_faithfulness": 0.8}},
        {"metrics": {"latency_ms": 200, "ragas_faithfulness": None}},
    ]

    aggregates = aggregate_results(results)

    assert aggregates["ragas_faithfulness"] == 0.8
    assert aggregates["latency_p95_ms"] == 200


def test_gate_uses_lower_bound_for_scores_and_upper_bound_for_latency():
    config = EvaluationConfig(
        schema_version="1.0",
        thresholds={"id_context_precision": 0.8, "latency_p95_ms": 1000},
        required_metrics_by_mode={
            "offline": ("id_context_precision", "latency_p95_ms"),
            "ragas": ("id_context_precision", "latency_p95_ms"),
        },
    )

    gates = evaluate_gates(
        {"id_context_precision": 0.9, "latency_p95_ms": 900}, config, "offline"
    )

    assert all(gate["passed"] for gate in gates)
    assert gates[0]["comparator"] == ">="
    assert gates[1]["comparator"] == "<="
