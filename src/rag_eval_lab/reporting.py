"""Stable JSON and Markdown report generation."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def make_run_name(mode: str) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{mode}"


def unique_report_directory(root: str | Path, run_name: str) -> Path:
    root_path = Path(root)
    candidate = root_path / run_name
    suffix = 2
    while candidate.exists():
        candidate = root_path / f"{run_name}-{suffix}"
        suffix += 1
    candidate.mkdir(parents=True)
    return candidate


def _format_number(value: float | None) -> str:
    if value is None:
        return "not available"
    if abs(value) >= 10:
        return f"{value:.1f}"
    return f"{value:.4f}"


def _markdown(
    summary: dict[str, Any], results: list[dict[str, Any]], gates: list[dict[str, Any]]
) -> str:
    status = "PASS" if summary["passed"] else "FAIL"
    lines = [
        f"# Evaluation Report: {summary['run_name']}",
        "",
        f"**Overall gate:** {status}",
        "",
        "## Run provenance",
        "",
        f"- Mode: `{summary['mode']}`",
        f"- Dataset: `{summary['dataset']}`",
        f"- Dataset SHA-256: `{summary['dataset_sha256']}`",
        f"- Samples: {summary['sample_count']}",
        f"- Generated at: {summary['generated_at']}",
        f"- Evaluator model: `{summary.get('llm_model') or 'not used'}`",
        f"- Embedding model: `{summary.get('embedding_model') or 'not used'}`",
        "",
        "## Quality gates",
        "",
        "| Metric | Actual | Rule | Result |",
        "|---|---:|---:|:---:|",
    ]
    for gate in gates:
        actual = _format_number(gate["actual"])
        threshold = _format_number(gate["threshold"])
        result = "PASS" if gate["passed"] else "FAIL"
        lines.append(
            f"| `{gate['metric']}` | {actual} | {gate['comparator']} {threshold} | {result} |"
        )

    lines.extend(
        [
            "",
            "## Aggregate metrics",
            "",
            "| Metric | Value |",
            "|---|---:|",
        ]
    )
    for metric, value in sorted(summary["aggregates"].items()):
        lines.append(f"| `{metric}` | {_format_number(value)} |")

    lines.extend(
        [
            "",
            "## Samples",
            "",
            "| ID | Expected behavior | Refused | Offline gate summary |",
            "|---|---|:---:|---|",
        ]
    )
    for result in results:
        metrics = result["metrics"]
        compact = ", ".join(
            f"{name}={_format_number(value)}"
            for name, value in sorted(metrics.items())
            if name != "latency_ms" and value is not None
        )
        lines.append(
            f"| `{result['id']}` | {result['expected_behavior']} | "
            f"{str(result['refused']).lower()} | {compact} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "A passing report means that this dataset met the configured thresholds. "
            "It does not prove production safety, factual correctness outside the "
            "reviewed corpus, or performance for unrepresented user segments. Review "
            "sample-level failures and dataset coverage before promotion.",
            "",
        ]
    )
    return "\n".join(lines)


def write_reports(
    directory: Path,
    summary: dict[str, Any],
    results: list[dict[str, Any]],
    gates: list[dict[str, Any]],
) -> None:
    (directory / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    with (directory / "results.jsonl").open("w", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps(result, sort_keys=True) + "\n")
    (directory / "report.md").write_text(
        _markdown(summary, results, gates), encoding="utf-8"
    )
