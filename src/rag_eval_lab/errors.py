"""Domain-specific exceptions with actionable messages."""


class EvaluationError(Exception):
    """Base exception for expected evaluation failures."""


class DatasetValidationError(EvaluationError):
    """Raised when an evaluation dataset violates the JSONL contract."""


class ConfigurationError(EvaluationError):
    """Raised when an evaluation configuration is invalid."""


class IntegrationError(EvaluationError):
    """Raised when an optional evaluator integration cannot run."""
