# Roadmap

The roadmap prioritizes trustworthy evaluation mechanics before dashboards or
large-scale automation.

## Completed foundation

- Versioned JSONL data contract with strict validation
- Deterministic retrieval, citation, refusal, and latency metrics
- Ragas 0.4 collections-based integration
- Machine-readable and human-readable run artifacts
- Configurable release gates and CI coverage
- Fictional enterprise QA examples
- Scope, dataset, alignment, and release documentation

## Next: baseline comparison

- Compare a candidate report with an accepted baseline
- Report absolute and relative metric deltas
- Add metadata-slice summaries
- Mark high-risk sample regressions independently of aggregate gates
- Retain pipeline, corpus, and prompt provenance in the run manifest

## Next: metric calibration

- Add a reviewed judge-calibration dataset
- Measure human/judge agreement
- Support repeated judge trials and variance reporting
- Add factual correctness and noise sensitivity where labels support them
- Add span-level citation entailment

## Later: operational integration

- Define a provider-neutral evaluator adapter interface
- Add token and cost accounting
- Link sample results to privacy-safe traces
- Publish signed or checksummed experiment artifacts
- Add scheduled protected Ragas evaluations

## Later: test-set growth

- Add reviewed synthetic single-hop and multi-hop queries
- Add multilingual and cross-lingual cases
- Add stale, conflicting, and partially authorized sources
- Track dataset coverage and label-review status

## Explicitly deferred

- A production RAG pipeline
- A hosted evaluation dashboard
- Storage of proprietary enterprise documents
- Automatic acceptance of generated test data
- Universal thresholds presented as industry standards
