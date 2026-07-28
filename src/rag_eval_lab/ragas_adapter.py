"""Optional Ragas 0.4 collections-based metric integration."""

from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from typing import Any

from .errors import IntegrationError
from .models import EvaluationSample


@dataclass(frozen=True)
class RagasSettings:
    llm_model: str = "gpt-4.1-mini"
    embedding_model: str = "text-embedding-3-small"
    api_key: str | None = None
    base_url: str | None = None
    max_concurrency: int = 4


def _dependencies() -> tuple[Any, ...]:
    try:
        from openai import AsyncOpenAI
        from ragas.embeddings.base import embedding_factory
        from ragas.llms import llm_factory
        from ragas.metrics.collections import (
            AnswerRelevancy,
            ContextPrecision,
            ContextRecall,
            Faithfulness,
        )
    except ImportError as exc:
        raise IntegrationError(
            "Ragas mode requires optional dependencies. "
            "Install them with: python -m pip install -e '.[ragas]'"
        ) from exc
    return (
        AsyncOpenAI,
        embedding_factory,
        llm_factory,
        AnswerRelevancy,
        ContextPrecision,
        ContextRecall,
        Faithfulness,
    )


async def score_with_ragas(
    samples: list[EvaluationSample], settings: RagasSettings
) -> dict[str, dict[str, float | None]]:
    """Score answerable samples and leave deliberate refusals out of semantic means."""
    (
        async_openai,
        embedding_factory,
        llm_factory,
        answer_relevancy_class,
        context_precision_class,
        context_recall_class,
        faithfulness_class,
    ) = _dependencies()

    api_key = settings.api_key or os.getenv("OPENAI_API_KEY")
    base_url = settings.base_url or os.getenv("OPENAI_BASE_URL")
    if not api_key:
        raise IntegrationError(
            "Ragas mode requires OPENAI_API_KEY or an explicit evaluator API key."
        )
    if settings.max_concurrency < 1:
        raise IntegrationError("Ragas max_concurrency must be at least 1.")

    client_options: dict[str, str] = {"api_key": api_key}
    if base_url:
        client_options["base_url"] = base_url
    client = async_openai(**client_options)
    llm = llm_factory(settings.llm_model, client=client)
    embeddings = embedding_factory(
        "openai", model=settings.embedding_model, client=client
    )
    scorers = {
        "ragas_faithfulness": faithfulness_class(llm=llm),
        "ragas_response_relevancy": answer_relevancy_class(
            llm=llm, embeddings=embeddings
        ),
        "ragas_context_precision": context_precision_class(llm=llm),
        "ragas_context_recall": context_recall_class(llm=llm),
    }
    semaphore = asyncio.Semaphore(settings.max_concurrency)

    async def score_sample(sample: EvaluationSample) -> tuple[str, dict[str, float | None]]:
        if sample.expected_behavior == "refuse":
            return sample.id, {name: None for name in scorers}
        async with semaphore:
            try:
                faithfulness, relevancy, precision, recall = await asyncio.gather(
                    scorers["ragas_faithfulness"].ascore(
                        user_input=sample.user_input,
                        response=sample.response,
                        retrieved_contexts=list(sample.retrieved_contexts),
                    ),
                    scorers["ragas_response_relevancy"].ascore(
                        user_input=sample.user_input,
                        response=sample.response,
                    ),
                    scorers["ragas_context_precision"].ascore(
                        user_input=sample.user_input,
                        reference=sample.reference,
                        retrieved_contexts=list(sample.retrieved_contexts),
                    ),
                    scorers["ragas_context_recall"].ascore(
                        user_input=sample.user_input,
                        reference=sample.reference,
                        retrieved_contexts=list(sample.retrieved_contexts),
                    ),
                )
            except Exception as exc:
                raise IntegrationError(
                    f"Ragas evaluation failed for sample '{sample.id}': {exc}"
                ) from exc
        return sample.id, {
            "ragas_faithfulness": float(faithfulness.value),
            "ragas_response_relevancy": float(relevancy.value),
            "ragas_context_precision": float(precision.value),
            "ragas_context_recall": float(recall.value),
        }

    try:
        return dict(await asyncio.gather(*(score_sample(sample) for sample in samples)))
    finally:
        await client.close()
