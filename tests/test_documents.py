from pathlib import Path

import pytest

from sailient import SailientError, SanitizerConfig, validate_config, validate_policy


def write(tmp_path: Path, filename: str, content: str) -> Path:
    path = tmp_path / filename
    path.write_text(content, encoding="utf-8")
    return path


def test_policy_accepts_yaml_and_json(tmp_path: Path) -> None:
    valid = write(
        tmp_path,
        "p.yaml",
        "version: 1\nrules:\n  - id: local.audit\n    effect: require\n    description: Review\n",
    )
    assert validate_policy(valid).as_dict() == {"valid": True, "issues": []}
    valid = write(tmp_path, "p.json", '{"version": 1, "rules":[{"id":"local","effect":"deny"}]}')
    assert validate_policy(valid).valid


@pytest.mark.parametrize(
    ("content", "code"),
    [
        ("version: true\nrules: []\n", "invalid-policy"),
        ("version: 1\nrules: []\n", "invalid-rules"),
        (
            "version: 1\nrules: [{ id: same, effect: allow },{id: same, effect: deny}]",
            "duplicate-rule-id",
        ),
        ("version: 1\nrules: [{ id: rules, effect: hidden-test-marker }]", "invalid-rule-effect"),
        ("version: 1\nversion: 2\nrules: []\n", "duplicate-key"),
        ("version: 1\nrules: [&rule {id: x, effect: allow}, *rule]\n", "yaml-alias"),
        ("!unsupported-tag ['hidden-test-marker']\n", "invalid-yaml"),
        ("version: 1\nrules: [{id: rule, effect: allow}]\n---\n{}\n", "invalid-yaml"),
        ("version: 1\n1: value\n", "invalid-key"),
    ],
)
def test_policy_bad_input_is_rejected_without_raw_values(
    tmp_path: Path, content: str, code: str
) -> None:
    result = validate_policy(write(tmp_path, "p.yaml", content))
    assert not result.valid
    assert result.issues[0].code == code
    assert "hidden-test-marker" not in repr(result.as_dict())


def test_sanitizer_configuration_shape(tmp_path: Path) -> None:
    assert validate_config(
        write(
            tmp_path,
            "c.yaml",
            "version: 1\nsanitizer:\n  redact_email: false\n"
            "  credential_fields: [pin]\n  replacement: '[MASK]'\n",
        )
    ).valid
    assert validate_config(write(tmp_path, "c.json", '{"version":1}')).valid
    assert not validate_config(write(tmp_path, "c.json", '{"version":true}')).valid
    assert not validate_config(write(tmp_path, "c.json", '{"version":1,"private":true}')).valid
    assert not validate_config(
        write(tmp_path, "c.yaml", "version: 1\nsanitizer: { credential_fields: [x-test, x_test] }")
    ).valid
    with pytest.raises(SailientError):
        SanitizerConfig(replacement="\n")
