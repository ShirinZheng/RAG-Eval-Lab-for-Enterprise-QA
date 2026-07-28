import json

import pytest

from rag_eval_lab.config import load_config
from rag_eval_lab.errors import ConfigurationError


def write_config(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def minimal_config():
    thresholds = {
        "id_context_precision": 0.8,
        "latency_p95_ms": 1000,
    }
    return {
        "schema_version": "1.0",
        "thresholds": thresholds,
        "required_metrics_by_mode": {
            "offline": ["id_context_precision", "latency_p95_ms"],
            "ragas": ["id_context_precision", "latency_p95_ms"],
        },
    }


def test_loads_configuration(tmp_path):
    path = tmp_path / "config.json"
    write_config(path, minimal_config())

    config = load_config(path)

    assert config.thresholds["id_context_precision"] == 0.8
    assert config.metrics_for("offline") == (
        "id_context_precision",
        "latency_p95_ms",
    )


def test_rejects_out_of_range_score_threshold(tmp_path):
    path = tmp_path / "config.json"
    raw = minimal_config()
    raw["thresholds"]["id_context_precision"] = 1.1
    write_config(path, raw)

    with pytest.raises(ConfigurationError, match="between 0 and 1"):
        load_config(path)


def test_rejects_missing_required_threshold(tmp_path):
    path = tmp_path / "config.json"
    raw = minimal_config()
    del raw["thresholds"]["id_context_precision"]
    write_config(path, raw)

    with pytest.raises(ConfigurationError, match="Missing threshold"):
        load_config(path)
