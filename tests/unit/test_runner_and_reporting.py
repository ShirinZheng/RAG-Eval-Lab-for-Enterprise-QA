import json

from rag_eval_lab.config import load_config
from rag_eval_lab.dataset import load_dataset
from rag_eval_lab.reporting import unique_report_directory, write_reports
from rag_eval_lab.runner import evaluate_samples


def test_sample_dataset_passes_offline_gate():
    samples = load_dataset("datasets/sample_enterprise_qa.jsonl")
    config = load_config("configs/default.json")

    summary, results, gates = evaluate_samples(
        samples,
        config,
        mode="offline",
        dataset_path="datasets/sample_enterprise_qa.jsonl",
        run_name="test-run",
    )

    assert summary["passed"] is True
    assert summary["sample_count"] == 4
    assert len(summary["dataset_sha256"]) == 64
    assert len(results) == 4
    assert all(gate["passed"] for gate in gates)


def test_reports_are_machine_and_human_readable(tmp_path):
    samples = load_dataset("datasets/sample_enterprise_qa.jsonl")
    config = load_config("configs/default.json")
    summary, results, gates = evaluate_samples(
        samples,
        config,
        mode="offline",
        dataset_path="datasets/sample_enterprise_qa.jsonl",
        run_name="test-run",
    )
    directory = unique_report_directory(tmp_path, "test-run")

    write_reports(directory, summary, results, gates)

    parsed = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
    assert parsed["passed"] is True
    assert (directory / "results.jsonl").read_text(encoding="utf-8").count("\n") == 4
    assert "**Overall gate:** PASS" in (directory / "report.md").read_text(encoding="utf-8")


def test_report_directory_never_overwrites_existing_run(tmp_path):
    first = unique_report_directory(tmp_path, "same-run")
    second = unique_report_directory(tmp_path, "same-run")

    assert first.name == "same-run"
    assert second.name == "same-run-2"
