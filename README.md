# RAG Evaluation Lab for Enterprise QA

[![CI](https://github.com/ShirinZheng/RAG-Eval-Lab-for-Enterprise-QA/actions/workflows/ci.yml/badge.svg)](https://github.com/ShirinZheng/RAG-Eval-Lab-for-Enterprise-QA/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A reproducible evaluation harness for enterprise retrieval-augmented generation
(RAG) systems. It turns a small, version-controlled QA dataset into auditable
per-sample results, aggregate metrics, release gates, and Markdown/JSON reports.

The project evaluates six concerns that matter in enterprise QA:

1. **Retrieval quality** — did the retriever find and rank the expected sources?
2. **Faithfulness** — are answer claims supported by retrieved context?
3. **Response relevancy** — does the answer address the user's request?
4. **Citation accuracy** — do citations point to the expected source records?
5. **Refusal behavior** — does the system refuse only when policy requires it?
6. **Latency** — does end-to-end response time stay within the service objective?

The first, fourth, fifth, and sixth concerns have deterministic offline metrics
that can run in CI without secrets. Faithfulness, response relevancy, and
semantic retrieval metrics use the current Ragas collections API when the
optional `ragas` dependencies and an evaluator model are configured.

## Project goal

The lab is intended to answer one release question:

> Is this RAG pipeline measurably safer and more useful than the accepted
> baseline for the enterprise questions and policies that matter?

It is not a RAG application, a benchmark leaderboard, or a substitute for human
review. It is an evaluation layer that can be connected to any pipeline that
exports the documented JSONL contract.

Detailed scope and success criteria are in
[Project Scope](docs/PROJECT_SCOPE.md). The relationship between this lab and
Ragas is documented in [Ragas Alignment](docs/RAGAS_ALIGNMENT.md).

## Quick start

The offline path has no runtime dependencies beyond Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .

rag-eval validate --dataset datasets/sample_enterprise_qa.jsonl
rag-eval evaluate \
  --dataset datasets/sample_enterprise_qa.jsonl \
  --config configs/default.json \
  --mode offline
```

The evaluator prints the report directory and returns a non-zero exit code when
a configured quality gate fails. Each run produces:

```text
reports/<run-name>/
├── report.md       # human-readable summary and gate decisions
├── results.jsonl   # per-sample metrics
└── summary.json    # machine-readable aggregates and provenance
```

Generated reports are intentionally ignored by Git. Store approved baselines in
your experiment system or commit selected artifacts through a reviewed process.

## Run Ragas semantic evaluation

Install the optional dependencies and configure an OpenAI-compatible evaluator:

```bash
python -m pip install -e ".[ragas]"
export OPENAI_API_KEY="..."

rag-eval evaluate \
  --dataset datasets/sample_enterprise_qa.jsonl \
  --config configs/default.json \
  --mode ragas \
  --llm-model gpt-4.1-mini \
  --embedding-model text-embedding-3-small
```

For an OpenAI-compatible gateway, also set `OPENAI_BASE_URL` or pass
`--base-url`. Evaluator model output can vary, so pin model versions where the
provider supports it, retain experiment metadata, and calibrate thresholds
against reviewed examples before using semantic scores as a production gate.

## Data contract

One JSON object represents one evaluated interaction:

```json
{
  "id": "hr-pto-001",
  "user_input": "How many days may unused PTO be carried over?",
  "response": "Employees may carry over up to five days [hr-policy-2026].",
  "retrieved_contexts": [
    "Employees may carry over up to five unused PTO days into the next year."
  ],
  "retrieved_context_ids": ["hr-policy-2026"],
  "reference": "Up to five unused PTO days may be carried over.",
  "reference_context_ids": ["hr-policy-2026"],
  "citations": ["hr-policy-2026"],
  "expected_behavior": "answer",
  "refused": false,
  "latency_ms": 640,
  "metadata": {
    "domain": "hr",
    "difficulty": "simple",
    "query_type": "single_hop",
    "language": "en"
  }
}
```

See [Dataset Format](docs/DATASET_FORMAT.md) for validation rules, refusal
examples, and recommended metadata slices.

## Metrics and gates

| Metric | Mode | Purpose |
|---|---|---|
| `id_context_precision` | Offline | Rewards expected source IDs appearing early in the retrieval ranking |
| `id_context_recall` | Offline | Measures coverage of expected source IDs |
| `citation_accuracy` | Offline | F1 score over cited and expected source IDs |
| `refusal_accuracy` | Offline | Compares observed refusal with the expected behavior label |
| `latency_p95_ms` | Offline | Tracks the 95th-percentile end-to-end latency |
| `ragas_faithfulness` | Ragas | Measures support for answer claims in retrieved context |
| `ragas_response_relevancy` | Ragas | Measures alignment between the response and user input |
| `ragas_context_precision` | Ragas | Judges the usefulness and ordering of retrieved context |
| `ragas_context_recall` | Ragas | Measures whether context supports claims in the reference answer |

Thresholds live in [configs/default.json](configs/default.json). Score metrics
must be greater than or equal to their threshold; latency must be less than or
equal to its threshold. See the [Evaluation Playbook](docs/EVALUATION_PLAYBOOK.md)
before changing a gate.

## Recommended workflow

1. Capture representative production questions without sensitive content.
2. Add reviewed reference answers, expected source IDs, and refusal labels.
3. Export candidate pipeline responses using the JSONL contract.
4. Run the offline gate on every pull request.
5. Run Ragas metrics in a protected environment with evaluator credentials.
6. Review failures by domain, difficulty, language, and query type.
7. Promote a new baseline only after human review of score changes.

Ragas recommends representative, balanced, metadata-rich, version-controlled
datasets and an experiment-first improvement loop. This repository applies
those ideas while keeping deterministic operational checks independent of an
LLM judge.

## Development

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
```

To verify compatibility with the optional Ragas integration:

```bash
python -m pip install -e ".[dev,ragas]"
pytest tests/integration/test_ragas_compatibility.py
```

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md) before opening an issue or pull request.

## Documentation

- [Project scope and success criteria](docs/PROJECT_SCOPE.md)
- [Dataset format](docs/DATASET_FORMAT.md)
- [Ragas alignment and metric rationale](docs/RAGAS_ALIGNMENT.md)
- [Evaluation and release playbook](docs/EVALUATION_PLAYBOOK.md)
- [Roadmap](docs/ROADMAP.md)

## Primary references

- [Ragas documentation](https://docs.ragas.io/en/stable/)
- [Ragas datasets](https://docs.ragas.io/en/stable/concepts/datasets/)
- [Ragas RAG metrics](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/)
- [Ragas test-set generation](https://docs.ragas.io/en/stable/concepts/test_data_generation/rag/)

## License

Released under the [MIT License](LICENSE).
