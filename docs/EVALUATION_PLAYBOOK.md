# Evaluation and Release Playbook

## 1. Define the change

Write down the hypothesis before running an experiment. Examples:

- a hybrid retriever improves multi-hop context recall;
- a reranker improves context precision without exceeding the latency objective;
- a new system prompt improves refusal accuracy without increasing over-refusal;
- a citation formatter improves citation accuracy without changing answer content.

Record the pipeline version, corpus version, prompt version, model identifier,
retrieval parameters, and deployment environment outside the dataset.

## 2. Prepare the candidate export

Run the system under test for every dataset row and export the completed
interaction using the JSONL contract. Do not edit a poor response to make it
pass. Capture latency at the system boundary with the same definition used by
the service-level objective.

## 3. Validate labels

Use two reviewers for high-risk domains when practical:

- confirm the reference answer against an authoritative source;
- confirm source IDs and required multi-hop evidence;
- confirm answer-versus-refuse policy;
- resolve disagreements before threshold calibration.

## 4. Run deterministic gates

```bash
rag-eval evaluate \
  --dataset candidate.jsonl \
  --config configs/default.json \
  --mode offline \
  --run-name candidate-offline
```

This step is suitable for pull requests because it requires no evaluator
credentials. A failed gate returns exit code `2`; schema, configuration, and
integration errors return exit code `1`.

## 5. Run semantic metrics

Run Ragas in a protected environment:

```bash
export OPENAI_API_KEY="..."
rag-eval evaluate \
  --dataset candidate.jsonl \
  --config configs/default.json \
  --mode ragas \
  --run-name candidate-ragas
```

Do not expose evaluator keys to pull requests from forks. Review provider
privacy and retention settings before sending proprietary content.

## 6. Compare with the accepted baseline

Compare:

- aggregate deltas for every gated metric;
- sample-level wins and regressions;
- high-risk domains and adversarial cases;
- simple versus complex and single-hop versus multi-hop cases;
- latency and evaluator cost.

Do not promote a candidate solely because the overall mean increased. A small
mean gain can hide a serious refusal or sensitive-domain regression.

## 7. Review failures

Classify each failure:

- dataset or label defect;
- retrieval miss;
- retrieval ranking/noise issue;
- generation hallucination;
- incomplete or irrelevant response;
- missing or invalid citation;
- refusal policy error;
- latency regression;
- evaluator disagreement.

Fix label defects through review and version control. Never silently remove
difficult samples to make a gate pass.

## 8. Promote or reject

Promote only when:

- all mandatory gates pass;
- no unresolved high-risk regression remains;
- judge model and dataset provenance are recorded;
- experiment artifacts are retained;
- a reviewer accepts any threshold or dataset change.

## Threshold management

The included thresholds are demonstration defaults, not universal production
targets. Calibrate thresholds from reviewed examples and business risk.

Threshold changes should include:

1. the reason for the change;
2. before-and-after pass rates;
3. affected domains and risk tiers;
4. human-review evidence;
5. approval from the metric owner.

## Reproducibility checklist

- [ ] Dataset SHA-256 retained
- [ ] Pipeline and corpus versions retained
- [ ] Generator model and prompt versions retained
- [ ] Evaluator LLM and embedding model retained
- [ ] Threshold configuration retained
- [ ] Raw per-sample results retained
- [ ] Aggregate report retained
- [ ] Known provider-side nondeterminism documented
