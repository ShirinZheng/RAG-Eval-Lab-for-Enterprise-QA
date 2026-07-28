"""Command-line entry point for validation and evaluation."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import load_config
from .dataset import load_dataset
from .errors import EvaluationError
from .ragas_adapter import RagasSettings
from .reporting import make_run_name, unique_report_directory, write_reports
from .runner import evaluate_samples

DEFAULT_CONFIG = Path("configs/default.json")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rag-eval",
        description="Validate and evaluate enterprise RAG QA experiment exports.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="Validate a JSONL evaluation dataset.")
    validate.add_argument("--dataset", "-d", type=Path, required=True)

    evaluate = subparsers.add_parser(
        "evaluate", help="Score a dataset, apply gates, and write reports."
    )
    evaluate.add_argument("--dataset", "-d", type=Path, required=True)
    evaluate.add_argument("--config", "-c", type=Path, default=DEFAULT_CONFIG)
    evaluate.add_argument("--mode", choices=("offline", "ragas"), default="offline")
    evaluate.add_argument("--reports-root", type=Path, default=Path("reports"))
    evaluate.add_argument("--run-name")
    evaluate.add_argument("--no-gate", action="store_true", help="Always exit zero after a run.")
    evaluate.add_argument("--llm-model", default="gpt-4.1-mini")
    evaluate.add_argument("--embedding-model", default="text-embedding-3-small")
    evaluate.add_argument("--api-key", help=argparse.SUPPRESS)
    evaluate.add_argument("--base-url")
    evaluate.add_argument("--max-concurrency", type=int, default=4)
    return parser


def _run(args: argparse.Namespace) -> int:
    samples = load_dataset(args.dataset)
    if args.command == "validate":
        print(f"Valid dataset: {args.dataset} ({len(samples)} samples)")
        return 0

    config = load_config(args.config)
    run_name = args.run_name or make_run_name(args.mode)
    ragas_settings = None
    if args.mode == "ragas":
        ragas_settings = RagasSettings(
            llm_model=args.llm_model,
            embedding_model=args.embedding_model,
            api_key=args.api_key,
            base_url=args.base_url,
            max_concurrency=args.max_concurrency,
        )
    summary, results, gates = evaluate_samples(
        samples,
        config,
        mode=args.mode,
        dataset_path=args.dataset,
        run_name=run_name,
        ragas_settings=ragas_settings,
    )
    report_directory = unique_report_directory(args.reports_root, run_name)
    write_reports(report_directory, summary, results, gates)

    status = "PASS" if summary["passed"] else "FAIL"
    print(f"Evaluation gate: {status}")
    for gate in gates:
        actual = "not available" if gate["actual"] is None else f"{gate['actual']:.4f}"
        print(
            f"  {gate['metric']}: {actual} {gate['comparator']} "
            f"{gate['threshold']:.4f} -> {'PASS' if gate['passed'] else 'FAIL'}"
        )
    print(f"Report: {report_directory / 'report.md'}")
    return 0 if summary["passed"] or args.no_gate else 2


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except EvaluationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
