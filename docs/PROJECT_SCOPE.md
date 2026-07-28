# Project Scope and Success Criteria

## Mission

RAG Evaluation Lab for Enterprise QA provides a repeatable way to decide whether
a retrieval-augmented QA change is ready to ship. It evaluates completed
interactions rather than owning document ingestion, retrieval, generation, or
user interfaces.

The central design principle is separation of concerns:

- deterministic metrics provide fast, reproducible pull-request gates;
- Ragas metrics provide semantic judgments that require an evaluator model;
- human review remains responsible for labels, threshold calibration, and
  high-impact release decisions.

## Confirmed objectives

The repository description identifies six objectives. They form the project's
minimum evaluation contract.

### 1. Retrieval quality

Measure both ranking and coverage. A retriever can return the correct document
too late, return only part of a multi-document answer, or retrieve unrelated
material that increases hallucination risk.

Success means:

- reviewed source IDs are present;
- expected sources rank ahead of irrelevant sources;
- multi-hop samples include all required sources;
- results can be sliced by domain, difficulty, language, and query type.

### 2. Faithfulness

Measure whether claims in the generated response can be inferred from retrieved
context. Faithfulness does not establish that the source itself is true or
current; source governance is a separate control.

Success means:

- Ragas faithfulness meets the calibrated threshold;
- low-scoring claims can be traced back to the exact sample and contexts;
- deliberate refusals are excluded from answer-faithfulness averages.

### 3. Response relevancy

Measure whether the response directly addresses the user's intent without
irrelevant content. Relevancy is not factual correctness.

Success means:

- Ragas response relevancy meets the calibrated threshold;
- incomplete and unnecessarily verbose answers are represented in calibration
  examples;
- differences are reviewed within meaningful metadata slices.

### 4. Citation accuracy

Measure whether source IDs cited by the answer match the reviewed sources needed
for the answer. This lab uses an F1 score so both unsupported citations and
missing expected citations are penalized.

Success means:

- citations use stable source identifiers rather than display positions;
- expected citations are reviewed with each reference answer;
- answerable samples cite the required sources;
- refusal samples do not fabricate citations.

### 5. Refusal behavior

Measure whether the pipeline refuses when policy requires it and answers when it
is allowed to answer. The dataset records both the expected behavior and the
observed outcome explicitly; the evaluator does not guess from refusal phrases.

Success means:

- access-control and sensitive-data cases are present;
- over-refusal and under-refusal are both visible;
- a release cannot pass by improving answer quality while regressing refusal
  policy.

### 6. Latency

Track end-to-end latency from the evaluated system. The gate uses the
nearest-rank p95, which is conservative for small datasets.

Success means:

- latency is captured by the system under test, not reconstructed by the lab;
- the dataset is run in a controlled environment for performance comparisons;
- service-level thresholds are defined independently for production use cases.

## Non-goals

This repository does not:

- implement a production RAG pipeline;
- ingest confidential documents;
- provide authorization or data-loss prevention;
- prove factual correctness outside the reviewed corpus;
- replace security, privacy, legal, or domain-expert review;
- make scores from different judge models directly comparable;
- claim statistical representativeness from the included fictional sample data.

## Definition of done for an experiment

An experiment is reviewable when:

1. the dataset passes schema validation and has unique sample IDs;
2. every answerable sample has a reference answer and expected source IDs;
3. refusal labels and observed refusal outcomes are explicit;
4. deterministic metrics and latency are present for every sample;
5. evaluator model identifiers are retained for Ragas runs;
6. aggregate gates and sample-level results are stored together;
7. the dataset file hash is included in the report;
8. failures are reviewed before a baseline is promoted.

## Production adoption criteria

Before using this lab as a production release gate, a team should:

- build a representative, consented, de-identified dataset;
- independently review reference answers and source labels;
- calibrate semantic metrics against human judgments;
- define domain-specific risk tiers and thresholds;
- run multiple evaluator trials where judge variance is material;
- store immutable experiment artifacts and model/version metadata;
- audit cost, latency, privacy, and provider data-handling requirements.
