import json
import subprocess
import sys
from pathlib import Path

from sailient.cli import main


def test_help_and_version_entrypoints() -> None:
    for argument in ("--help", "--version"):
        result = subprocess.run(
            [sys.executable, "-m", "sailient", argument],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "sailient" in result.stdout
        assert not result.stderr


def test_validation_exit_codes_and_json(tmp_path: Path, capsys) -> None:
    path = tmp_path / "data.json"
    path.write_text('{"a":1}', encoding="utf-8")
    assert main(["validate", str(path), "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {"valid": True, "issues": []}
    path.write_text('{"private-test-marker"', encoding="utf-8")
    assert main(["validate", str(path), "--json"]) == 1
    bad = capsys.readouterr()
    assert "private-test-marker" not in bad.out + bad.err
    assert json.loads(bad.out)["issues"][0]["code"] == "invalid-json"
    assert main(["validate", str(path.with_name("missing.json")), "--json"]) == 2
    assert json.loads(capsys.readouterr().out)["error"]["code"] == "not-file"


def test_invalid_argument_not_echoed_and_policy_and_config_leafs(tmp_path: Path, capsys) -> None:
    assert main(["private-argument-marker"]) == 2
    invalid = capsys.readouterr()
    assert "private-argument-marker" not in invalid.err + invalid.out

    config = tmp_path / "config.yml"
    config.write_text("version: 1", encoding="utf-8")
    assert main(["config", "validate", str(config), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True

    policy = tmp_path / "policy.yml"
    policy.write_text("version: 1\nrules: []", encoding="utf-8")
    assert main(["policy", "validate", str(policy), "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["issues"][0]["code"] == "invalid-rules"


def test_sanitize_json_envelope(tmp_path: Path, capsys) -> None:
    log = tmp_path / "app.log"
    log.write_text("email=person@example.test\n", encoding="utf-8")
    assert main(["sanitize", str(log), "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {"content": "email=[REDACTED]\n"}
