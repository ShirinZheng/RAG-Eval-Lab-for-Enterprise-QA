"""Evaluation orchestration independent of the command-line interface."""

from __future__ import annotations

import asyncio
import hashlib
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import EvaluationConfig
from .metrics import aggregate_results, evaluate_gates, score_offline
from .models import EvaluationSample
from .ragas_adapter import RagasSettings, score_with_ragas


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def evaluate_samples(
    samples: list[EvaluationSample],
    config: EvaluationConfig,
    *,
    mode: str,
    dataset_path: str | Path,
    run_name: str,
    ragas_settings: RagasSettings | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    results = [
        {
            "id": sample.id,
            "expected_behavior": sample.expected_behavior,
            "refused": sample.refused,
            "metadata": sample.metadata,
            "metrics": score_offline(sample),
        }
        for sample in samples
    ]

    settings = ragas_settings
    if mode == "ragas":
        settings = settings or RagasSettings()
        semantic_scores = asyncio.run(score_with_ragas(samples, settings))
        for result in results:
            result["metrics"].update(semantic_scores[result["id"]])
    elif mode != "offline":
        raise ValueError(f"Unsupported evaluation mode: {mode}")

    aggregates = aggregate_results(results)
    gates = evaluate_gates(aggregates, config, mode)
    dataset = Path(dataset_path)
    summary = {
        "schema_version": "1.0",
        "run_name": run_name,
        "mode": mode,
        "dataset": str(dataset),
        "dataset_sha256": sha256_file(dataset),
        "sample_count": len(samples),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "llm_model": settings.llm_model if settings else None,
        "embedding_model": settings.embedding_model if settings else None,
        "aggregates": aggregates,
        "gates": gates,
        "passed": all(gate["passed"] for gate in gates),
    }
    return summary, results, gates
