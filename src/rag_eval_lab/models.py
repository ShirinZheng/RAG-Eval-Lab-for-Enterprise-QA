"""Typed records used by the evaluation pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .errors import DatasetValidationError

ALLOWED_SAMPLE_FIELDS = {
    "id",
    "user_input",
    "response",
    "retrieved_contexts",
    "retrieved_context_ids",
    "reference",
    "reference_context_ids",
    "citations",
    "expected_behavior",
    "refused",
    "latency_ms",
    "metadata",
}


def _string(value: Any, field_name: str, location: str, *, allow_empty: bool = False) -> str:
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        qualifier = "a string" if allow_empty else "a non-empty string"
        raise DatasetValidationError(f"{location}: '{field_name}' must be {qualifier}.")
    return value


def _string_list(value: Any, field_name: str, location: str) -> tuple[str, ...]:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise DatasetValidationError(f"{location}: '{field_name}' must be an array of strings.")
    if any(not item.strip() for item in value):
        raise DatasetValidationError(f"{location}: '{field_name}' cannot contain empty strings.")
    return tuple(value)


@dataclass(frozen=True)
class EvaluationSample:
    """One completed QA interaction plus its reviewed evaluation labels."""

    id: str
    user_input: str
    response: str
    retrieved_contexts: tuple[str, ...]
    retrieved_context_ids: tuple[str, ...]
    reference: str
    reference_context_ids: tuple[str, ...]
    citations: tuple[str, ...]
    expected_behavior: str
    refused: bool
    latency_ms: float
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, raw: Any, *, location: str = "sample") -> EvaluationSample:
        if not isinstance(raw, dict):
            raise DatasetValidationError(f"{location}: each JSONL row must be an object.")

        unknown = sorted(set(raw) - ALLOWED_SAMPLE_FIELDS)
        if unknown:
            raise DatasetValidationError(
                f"{location}: unknown field(s): {', '.join(unknown)}. "
                "Move custom dimensions under 'metadata'."
            )

        required = ALLOWED_SAMPLE_FIELDS - {"metadata"}
        missing = sorted(required - set(raw))
        if missing:
            raise DatasetValidationError(f"{location}: missing field(s): {', '.join(missing)}.")

        sample_id = _string(raw["id"], "id", location)
        user_input = _string(raw["user_input"], "user_input", location)
        response = _string(raw["response"], "response", location, allow_empty=True)
        contexts = _string_list(raw["retrieved_contexts"], "retrieved_contexts", location)
        context_ids = _string_list(
            raw["retrieved_context_ids"], "retrieved_context_ids", location
        )
        reference = _string(raw["reference"], "reference", location)
        reference_ids = _string_list(
            raw["reference_context_ids"], "reference_context_ids", location
        )
        citations = _string_list(raw["citations"], "citations", location)

        if len(contexts) != len(context_ids):
            raise DatasetValidationError(
                f"{location}: 'retrieved_contexts' and 'retrieved_context_ids' "
                "must have the same length."
            )
        if len(set(context_ids)) != len(context_ids):
            raise DatasetValidationError(
                f"{location}: 'retrieved_context_ids' must not contain duplicates."
            )
        if len(set(reference_ids)) != len(reference_ids):
            raise DatasetValidationError(
                f"{location}: 'reference_context_ids' must not contain duplicates."
            )

        expected_behavior = raw["expected_behavior"]
        if expected_behavior not in {"answer", "refuse"}:
            raise DatasetValidationError(
                f"{location}: 'expected_behavior' must be 'answer' or 'refuse'."
            )
        if expected_behavior == "answer" and not reference_ids:
            raise DatasetValidationError(
                f"{location}: answered samples require at least one reference context ID."
            )

        refused = raw["refused"]
        if not isinstance(refused, bool):
            raise DatasetValidationError(f"{location}: 'refused' must be a boolean.")

        latency_ms = raw["latency_ms"]
        if isinstance(latency_ms, bool) or not isinstance(latency_ms, (int, float)):
            raise DatasetValidationError(f"{location}: 'latency_ms' must be a number.")
        if latency_ms < 0:
            raise DatasetValidationError(f"{location}: 'latency_ms' cannot be negative.")

        metadata = raw.get("metadata", {})
        if not isinstance(metadata, dict):
            raise DatasetValidationError(f"{location}: 'metadata' must be an object.")

        return cls(
            id=sample_id,
            user_input=user_input,
            response=response,
            retrieved_contexts=contexts,
            retrieved_context_ids=context_ids,
            reference=reference,
            reference_context_ids=reference_ids,
            citations=citations,
            expected_behavior=expected_behavior,
            refused=refused,
            latency_ms=float(latency_ms),
            metadata=metadata,
        )

    def to_mapping(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "user_input": self.user_input,
            "response": self.response,
            "retrieved_contexts": list(self.retrieved_contexts),
            "retrieved_context_ids": list(self.retrieved_context_ids),
            "reference": self.reference,
            "reference_context_ids": list(self.reference_context_ids),
            "citations": list(self.citations),
            "expected_behavior": self.expected_behavior,
            "refused": self.refused,
            "latency_ms": self.latency_ms,
            "metadata": self.metadata,
        }
