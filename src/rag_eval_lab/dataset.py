"""JSONL dataset loading and validation."""

from __future__ import annotations

import json
from pathlib import Path

from .errors import DatasetValidationError
from .models import EvaluationSample


def load_dataset(path: str | Path) -> list[EvaluationSample]:
    """Load a UTF-8 JSONL dataset and reject ambiguous or duplicate records."""
    dataset_path = Path(path)
    if not dataset_path.is_file():
        raise DatasetValidationError(f"Dataset does not exist or is not a file: {dataset_path}")

    samples: list[EvaluationSample] = []
    seen_ids: set[str] = set()
    with dataset_path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            location = f"{dataset_path}:{line_number}"
            try:
                raw = json.loads(line)
            except json.JSONDecodeError as exc:
                raise DatasetValidationError(
                    f"{location}: invalid JSON ({exc.msg} at column {exc.colno})."
                ) from exc
            sample = EvaluationSample.from_mapping(raw, location=location)
            if sample.id in seen_ids:
                raise DatasetValidationError(f"{location}: duplicate sample id '{sample.id}'.")
            seen_ids.add(sample.id)
            samples.append(sample)

    if not samples:
        raise DatasetValidationError(f"Dataset contains no evaluation samples: {dataset_path}")
    return samples
