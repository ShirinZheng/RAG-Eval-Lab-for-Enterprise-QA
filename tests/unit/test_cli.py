from rag_eval_lab.cli import main

DATASET = "datasets/sample_enterprise_qa.jsonl"
CONFIG = "configs/default.json"


def test_validate_command(capsys):
    exit_code = main(["validate", "--dataset", DATASET])

    assert exit_code == 0
    assert "Valid dataset" in capsys.readouterr().out


def test_offline_evaluate_command(tmp_path, capsys):
    exit_code = main(
        [
            "evaluate",
            "--dataset",
            DATASET,
            "--config",
            CONFIG,
            "--mode",
            "offline",
            "--reports-root",
            str(tmp_path),
            "--run-name",
            "cli-test",
        ]
    )

    assert exit_code == 0
    assert "Evaluation gate: PASS" in capsys.readouterr().out
    assert (tmp_path / "cli-test" / "report.md").is_file()


def test_missing_dataset_returns_expected_error(capsys):
    exit_code = main(["validate", "--dataset", "missing.jsonl"])

    assert exit_code == 1
    assert "error:" in capsys.readouterr().err
