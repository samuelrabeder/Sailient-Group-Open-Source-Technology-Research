import json
from pathlib import Path

import pytest

from sailient import SailientError, SanitizerConfig, sanitize_file


def write(tmp_path: Path, name: str, content: str) -> Path:
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return path


def test_text_redaction_preserves_unrelated_content_and_original(tmp_path: Path) -> None:
    original = (
        'info user=alex@example.test host=example.test Password="mock value" api-key=mock-value\n'
        "context authorization=Bearer example-bearer code=200\n"
        "Cookie: first=example-cookie; second=second-cookie\r\n"
    )
    path = write(tmp_path, "app.log", original)
    sanitized = sanitize_file(path)
    assert sanitized == (
        'info user=[REDACTED] host=example.test Password="[REDACTED]" api-key=[REDACTED]\n'
        "context authorization=[REDACTED] code=200\n"
        "Cookie: [REDACTED]\r\n"
    )
    assert path.read_bytes() == original.encode()
    assert sanitize_file(path) == sanitized
    assert sanitize_file(write(tmp_path, "redacted.log", sanitized)) == sanitized


def test_nested_json_redacts_fields_strings_and_email_keys(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "app.json",
        '{"nested":[{"apiKey":{"value":"fixture-secret"},"message":"alex@example.test"}],'
        '"alex@example.test":1,"another@example.test":2,"[REDACTED]":3}',
    )
    assert json.loads(sanitize_file(path)) == {
        "nested": [{"apiKey": "[REDACTED]", "message": "[REDACTED]"}],
        "[REDACTED]:2": 1,
        "[REDACTED]:3": 2,
        "[REDACTED]": 3,
    }


def test_configuration_keeps_default_fields_and_supports_custom_settings(tmp_path: Path) -> None:
    path = write(tmp_path, "app.log", "pin=1234 password=abc email=a@example.test\n")
    config = write(
        tmp_path,
        "custom.yml",
        "version: 1\nsanitizer: {redact_email: false, credential_fields: [pin], replacement: '[X]'}",
    )
    expected = "pin=[X] password=[X] email=a@example.test\n"
    assert sanitize_file(path, config=config) == expected
    assert sanitize_file(path, config=SanitizerConfig(False, ("pin",), "[X]")) == expected


def test_json_lines_never_return_partial_content(tmp_path: Path) -> None:
    original = '{"token":true}\n\n{"user":"a@example.test","n":5}\n'
    path = write(tmp_path, "app.ndjson", original)
    assert sanitize_file(path) == '{"token":"[REDACTED]"}\n{"n":5,"user":"[REDACTED]"}\n'
    path.write_text(original + '{"private-test-marker"', encoding="utf-8")
    with pytest.raises(SailientError, match="valid supported JSON") as error:
        sanitize_file(path)
    assert "private-test-marker" not in str(error.value)
