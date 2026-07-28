import pytest

pytestmark = pytest.mark.integration


def test_current_ragas_collections_api_is_importable():
    pytest.importorskip("ragas")

    from ragas.embeddings.base import embedding_factory
    from ragas.llms import llm_factory
    from ragas.metrics.collections import (
        AnswerRelevancy,
        ContextPrecision,
        ContextRecall,
        Faithfulness,
    )

    assert all(
        callable(item)
        for item in (
            embedding_factory,
            llm_factory,
            AnswerRelevancy,
            ContextPrecision,
            ContextRecall,
            Faithfulness,
        )
    )
