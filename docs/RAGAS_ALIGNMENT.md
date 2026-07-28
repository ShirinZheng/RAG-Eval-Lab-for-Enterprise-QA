# Ragas Alignment

## Why Ragas is a reference

Ragas frames evaluation as a systematic experiment loop built from datasets and
metrics. That approach matches this project's objective: replace subjective
"looks good" checks with comparable evidence for each RAG change.

This lab follows the current Ragas 0.4 collections-based metric API. It does not
use the legacy `SingleTurnSample` metric interface or the deprecated
`evaluate()` convenience path.

The optional dependency set temporarily constrains `langchain-community` below
0.4 because Ragas 0.4.3 still imports a VertexAI module removed in the 0.4
release. The compatibility CI job will make this constraint visible when the
upstream import is corrected and the pin can be revisited.

## Metric mapping

| Project concern | Implementation | Inputs | Interpretation |
|---|---|---|---|
| Retrieval ranking | Offline `id_context_precision` | Retrieved IDs, reference IDs | Expected sources should appear before noise |
| Retrieval coverage | Offline `id_context_recall` | Retrieved IDs, reference IDs | All reviewed sources should be retrieved |
| Semantic retrieval precision | Ragas `ContextPrecision` | User input, reference, contexts | Context chunks should help answer the question |
| Semantic retrieval recall | Ragas `ContextRecall` | User input, reference, contexts | Context should support claims in the reference |
| Faithfulness | Ragas `Faithfulness` | User input, response, contexts | Response claims should be supported by context |
| Response relevancy | Ragas `AnswerRelevancy` | User input, response | Response should address the user input |
| Citation accuracy | Offline source-ID F1 | Citations, reference IDs | Citations should be correct and complete |
| Refusal behavior | Offline exact label agreement | Expected behavior, observed refusal | Policy outcome should be correct |
| Latency | Offline nearest-rank p95 | End-to-end milliseconds | Tail latency should meet the service objective |

## Why deterministic and LLM-judged metrics are separated

Stable source identifiers, behavior labels, and measured latency can be scored
without a model. Keeping these checks offline provides:

- reproducible pull-request gates;
- no evaluator credentials in untrusted CI;
- lower cost and faster feedback;
- clear failure explanations.

Faithfulness and semantic relevance require natural-language judgment. Ragas
provides specialized metrics for these dimensions, but their results depend on
the evaluator model, prompts, language, and provider behavior. The report
therefore records evaluator model names and does not imply that scores are
comparable after a model change.

## Current API usage

The adapter uses:

```python
from ragas.metrics.collections import (
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
    Faithfulness,
)
```

Each scorer is called through `ascore(...)`. `AnswerRelevancy` also uses an
embedding model. Ragas scores deliberate refusal samples as not applicable
because a policy-compliant refusal should not be penalized for failing to answer
the forbidden question.

## Dataset direction

The Ragas documentation emphasizes:

- representative inputs and optional expected outputs;
- metadata for sliced analysis;
- version-controlled datasets;
- experiment results that retain original inputs, system responses, metrics,
  and trace metadata;
- single-hop and multi-hop query coverage;
- iterative improvement rather than one-time scoring.

This repository implements that direction through JSONL inputs, metadata,
dataset hashing, per-sample result files, and aggregate release gates.

## Recommended extensions

### Near term

- Add factual correctness when high-quality reference answers are available.
- Add noise sensitivity for retrievers that frequently return distractors.
- Add domain-specific rubric metrics for policy completeness and tone.
- Add cost and token accounting next to latency.

### Enterprise maturity

- Calibrate LLM judges against blinded human annotations.
- Track agreement, variance, and confidence intervals.
- Add multilingual prompt adaptation before comparing languages.
- Version prompts, judge models, embeddings, corpora, and pipeline parameters.
- Connect run artifacts to observability traces without storing sensitive data
  in this public repository.

### Test-set generation

Ragas test-set generation can expand single-hop, multi-hop, specific, and
abstract query coverage. Generated data should not automatically become a
release gate. Review source attribution, reference quality, policy labels, and
sensitive-content handling before accepting it.

## Limitations

- Faithfulness only checks consistency with supplied context; it does not prove
  that the source is correct, authorized, or current.
- Response relevancy does not measure factual correctness.
- Context metrics depend on the quality of references and source labels.
- Citation ID matching does not verify quoted spans. Span-level entailment is a
  future extension.
- Aggregate means can hide failures in high-risk slices. Always inspect
  sample-level results.

## Official references

- [Ragas introduction](https://docs.ragas.io/en/stable/)
- [Datasets and experiment results](https://docs.ragas.io/en/stable/concepts/datasets/)
- [Metrics overview](https://docs.ragas.io/en/stable/concepts/metrics/overview/)
- [Context precision](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_precision/)
- [Context recall](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_recall/)
- [Response relevancy](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/answer_relevance/)
- [Faithfulness](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/)
- [RAG test-set generation](https://docs.ragas.io/en/stable/concepts/test_data_generation/rag/)
