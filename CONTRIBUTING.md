# Contributing

Thank you for helping improve enterprise RAG evaluation.

## Development setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
ruff check .
pytest
```

Install `.[dev,ragas]` to run optional compatibility tests. Live Ragas scoring
requires evaluator credentials and is not part of the public pull-request CI.

## Pull requests

- Keep implementation and documentation in English.
- Add or update tests for behavior changes.
- Keep example data fictional and free of personal or confidential information.
- Explain metric, threshold, and dataset-label changes.
- Preserve backwards compatibility for schema version `1.0`, or document a
  migration.
- Do not commit generated reports, API keys, `.env` files, or provider traces.

## Metric changes

A metric proposal should document:

1. the user or release decision it supports;
2. required fields and failure behavior;
3. examples with expected scores;
4. calibration evidence;
5. limitations and known sources of bias;
6. migration impact on existing reports.

## Dataset changes

Sample data in this public repository must be synthetic or clearly licensed.
Reference answers and source IDs should be independently reviewable. Never
remove a difficult sample only because it causes a candidate to fail.

## Commit style

Use focused commits with imperative summaries, for example:

```text
Add metadata-slice regression report
```
