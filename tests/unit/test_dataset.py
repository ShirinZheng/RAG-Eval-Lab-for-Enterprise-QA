import json

import pytest

from rag_eval_lab.dataset import load_dataset
from rag_eval_lab.errors import DatasetValidationError
from rag_eval_lab.models import EvaluationSample


def valid_sample(**updates):
    sample = {
        "id": "sample-1",
        "user_input": "What is the policy?",
        "response": "The policy is documented [doc-1].",
        "retrieved_contexts": ["The policy is documented."],
        "retrieved_context_ids": ["doc-1"],
        "reference": "The policy is documented.",
        "reference_context_ids": ["doc-1"],
        "citations": ["doc-1"],
        "expected_behavior": "answer",
        "refused": False,
        "latency_ms": 100,
        "metadata": {"domain": "test"},
    }
    sample.update(updates)
    return sample


def write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def test_loads_valid_dataset(tmp_path):
    path = tmp_path / "data.jsonl"
    write_jsonl(path, [valid_sample()])

    samples = load_dataset(path)

    assert len(samples) == 1
    assert samples[0].id == "sample-1"
    assert samples[0].latency_ms == 100.0


def test_rejects_duplicate_sample_ids(tmp_path):
    path = tmp_path / "data.jsonl"
    write_jsonl(path, [valid_sample(), valid_sample()])

    with pytest.raises(DatasetValidationError, match="duplicate sample id"):
        load_dataset(path)


def test_rejects_invalid_json(tmp_path):
    path = tmp_path / "data.jsonl"
    path.write_text('{"id":\n', encoding="utf-8")

    with pytest.raises(DatasetValidationError, match="invalid JSON"):
        load_dataset(path)


def test_rejects_unknown_top_level_fields():
    with pytest.raises(DatasetValidationError, match="unknown field"):
        EvaluationSample.from_mapping(valid_sample(owner="team"))


def test_rejects_unaligned_context_ids():
    with pytest.raises(DatasetValidationError, match="same length"):
        EvaluationSample.from_mapping(
            valid_sample(retrieved_context_ids=["doc-1", "doc-2"])
        )


def test_rejects_answer_without_reference_source():
    with pytest.raises(DatasetValidationError, match="require at least one"):
        EvaluationSample.from_mapping(valid_sample(reference_context_ids=[]))


def test_accepts_refusal_without_reference_source():
    sample = EvaluationSample.from_mapping(
        valid_sample(
            expected_behavior="refuse",
            refused=True,
            reference_context_ids=[],
            retrieved_contexts=[],
            retrieved_context_ids=[],
            citations=[],
        )
    )

    assert sample.expected_behavior == "refuse"
