from pathlib import Path

import pytest

from sailient import SailientError, validate_data
from sailient.core import MAX_INPUT_BYTES


def write(tmp_path: Path, name: str, data: str) -> Path:
    path = tmp_path / name
    path.write_text(data, encoding="utf-8")
    return path


def test_json_and_csv_can_be_validated(tmp_path: Path) -> None:
    data = write(tmp_path, "d.json", '{"count":4}')
    schema = write(
        tmp_path,
        "s.json",
        '{"type":"object","properties":{"count":{"$ref":"#/$defs/number"}},'
        '"required":["count"],"$defs":{"number":{"type":"integer"}}}',
    )
    assert validate_data(data, schema=schema).valid
    data.write_text('{"count":"4"}', encoding="utf-8")
    assert validate_data(data, schema=schema).issues[0].code == "schema-mismatch"

    csv = write(tmp_path, "d.csv", 'title,count\r\n"Example, Inc",2\r\n')
    schema.write_text(
        '{"type":"array","items":{"type":"object","properties":{"count":{"type":"string"}}}}',
        encoding="utf-8",
    )
    assert validate_data(csv, schema=schema).valid


@pytest.mark.parametrize(
    ("name", "contents", "code"),
    [
        ("d.json", '{"private-test": 1, "private-test": 2}', "duplicate-key"),
        ("d.json", '{"private-test": NaN}', "invalid-number"),
        ("d.json", '{"private-test": 1e999}', "invalid-number"),
        ("d.json", '{"private-test":', "invalid-json"),
        ("d.json", '"\\ud800"', "invalid-text"),
        ("d.csv", "private-test,private-test\nx,y\n", "invalid-csv-header"),
        ("d.csv", "private-test,b\nx\n", "invalid-csv-row"),
        ("d.csv", 'private-test\n"unfinished', "invalid-csv"),
        ("d.txt", "private-test", "unsupported-format"),
        ("d.json", "[" * 131 + "0" + "]" * 131, "input-too-complex"),
    ],
)
def test_invalid_inputs_have_private_diagnostics(
    tmp_path: Path, name: str, contents: str, code: str
) -> None:
    result = validate_data(write(tmp_path, name, contents))
    assert not result.valid
    assert result.issues[0].code == code
    assert "private-test" not in repr(result.as_dict())


@pytest.mark.parametrize(
    ("contents", "code"),
    [
        ('{"$ref":"https://example.invalid/unread"}', "schema-external-ref"),
        ('{"$ref":"file:///never-read-this"}', "schema-external-ref"),
        ('{"$ref":"#/$defs/missing"}', "invalid-schema"),
        ('{"$schema":"http://json-schema.org/draft-07/schema#"}', "schema-dialect"),
        ('{"type":"fake"}', "invalid-schema"),
        ('["fake"]', "invalid-schema"),
    ],
)
def test_offline_schema_failures_are_safe(tmp_path: Path, contents: str, code: str) -> None:
    result = validate_data(
        write(tmp_path, "d.json", "{}"), schema=write(tmp_path, "s.json", contents)
    )
    assert result.issues[0].code == code
    assert "example.invalid" not in repr(result.as_dict())
    assert "never-read-this" not in repr(result.as_dict())


def test_input_limits_and_missing_file(tmp_path: Path) -> None:
    path = tmp_path / "input.json"
    with pytest.raises(SailientError) as error:
        validate_data(path)
    assert error.value.exit_code == 2

    with path.open("wb") as file:
        file.truncate(MAX_INPUT_BYTES + 1)
    assert validate_data(path).issues[0].code == "input-too-large"
