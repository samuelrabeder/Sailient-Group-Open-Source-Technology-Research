"""Small shared building blocks for safe, file-based tooling."""

from __future__ import annotations

import json
import math
from collections.abc import Hashable
from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias

import yaml

FilePath: TypeAlias = str | Path
Value: TypeAlias = "None | bool | int | float | str | list[Value] | dict[str, Value]"
MAX_INPUT_BYTES = 8 * 1024 * 1024
MAX_OUTPUT_BYTES = 16 * 1024 * 1024
MAX_DEPTH = 128
MAX_NODES = 500_000


@dataclass(frozen=True, slots=True)
class Issue:
    """A stable finding code and a message that omits file contents."""

    code: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message}


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """Validation findings. An empty issue tuple means the input is valid."""

    issues: tuple[Issue, ...] = ()

    @property
    def valid(self) -> bool:
        return not self.issues

    def as_dict(self) -> dict[str, bool | list[dict[str, str]]]:
        return {"valid": self.valid, "issues": [issue.as_dict() for issue in self.issues]}


class SailientError(Exception):
    """A privacy-safe public error. Input errors have exit code 1, I/O errors 2."""

    def __init__(self, code: str, message: str, *, exit_code: int = 1) -> None:
        super().__init__(message)
        self.issue = Issue(code, message)
        self.exit_code = exit_code


def fail(code: str, message: str) -> ValidationResult:
    return ValidationResult((Issue(code, message),))


def read_utf8(path: FilePath) -> str:
    """Read one bounded, regular, local UTF-8 input without printing its name."""
    try:
        candidate = Path(path)
        if not candidate.is_file():
            raise SailientError("not-file", "Input is not a readable regular file.", exit_code=2)
        with candidate.open("rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
    except (OSError, ValueError):
        raise SailientError("read-failed", "Could not read the input file.", exit_code=2) from None
    if len(raw) > MAX_INPUT_BYTES:
        raise SailientError("input-too-large", "Input exceeds the 8 MiB limit.")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise SailientError("invalid-encoding", "Input must be valid UTF-8.") from None


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise SailientError("duplicate-key", "An object contains a duplicate key.")
        result[key] = value
    return result


def _nonfinite(_: str) -> None:
    raise SailientError("invalid-number", "Non-finite numbers are not supported.")


def _parse_float(value: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        _nonfinite(value)
    return result


def _checked_value(value: object, *, depth: int, budget: list[int]) -> Value:
    budget[0] -= 1
    if depth > MAX_DEPTH or budget[0] < 0:
        raise SailientError("input-too-complex", "Input exceeds the nesting or item limit.")
    if value is None or isinstance(value, (bool, int, str)):
        if isinstance(value, str) and any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            raise SailientError("invalid-text", "A string contains invalid Unicode.")
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise SailientError("invalid-number", "Non-finite numbers are not supported.")
        return value
    if isinstance(value, list):
        return [_checked_value(item, depth=depth + 1, budget=budget) for item in value]
    if isinstance(value, dict):
        result: dict[str, Value] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise SailientError("invalid-key", "Object keys must be strings.")
            _checked_value(key, depth=depth + 1, budget=budget)
            result[key] = _checked_value(item, depth=depth + 1, budget=budget)
        return result
    raise SailientError("unsupported-value", "Only JSON-compatible values are supported.")


def parse_json(text: str) -> Value:
    try:
        obj: object = json.loads(
            text, object_pairs_hook=_pairs, parse_constant=_nonfinite, parse_float=_parse_float
        )
    except (ValueError, RecursionError):
        raise SailientError("invalid-json", "Input is not valid supported JSON.") from None
    return _checked_value(obj, depth=0, budget=[MAX_NODES])


class _UniqueSafeLoader(yaml.SafeLoader):
    def construct_mapping(
        self, node: yaml.MappingNode, deep: bool = False
    ) -> dict[Hashable, object]:
        result: dict[Hashable, object] = {}
        for key_node, value_node in node.value:
            key: object = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise SailientError("invalid-key", "YAML mapping keys must be strings.")
            if key in result:
                raise SailientError("duplicate-key", "A mapping contains a duplicate key.")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def parse_yaml(text: str) -> Value:
    """Accept only a single JSON-compatible document without aliases or merges."""
    try:
        depth = 0
        for index, event in enumerate(yaml.parse(text, Loader=_UniqueSafeLoader)):
            if index > MAX_NODES:
                raise SailientError("input-too-complex", "Input exceeds the nesting or item limit.")
            if isinstance(event, yaml.AliasEvent):
                raise SailientError("yaml-alias", "YAML aliases are not supported.")
            if isinstance(event, (yaml.MappingStartEvent, yaml.SequenceStartEvent)):
                depth += 1
                if depth > MAX_DEPTH:
                    raise SailientError(
                        "input-too-complex", "Input exceeds the nesting or item limit."
                    )
            elif isinstance(event, (yaml.MappingEndEvent, yaml.SequenceEndEvent)):
                depth -= 1
        value: object = yaml.load(text, Loader=_UniqueSafeLoader)
    except (yaml.YAMLError, ValueError, RecursionError, OverflowError):
        raise SailientError("invalid-yaml", "Input is not valid supported YAML.") from None
    return _checked_value(value, depth=0, budget=[MAX_NODES])


def read_document(path: FilePath) -> Value:
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        return parse_json(read_utf8(path))
    if suffix in {".yaml", ".yml"}:
        return parse_yaml(read_utf8(path))
    raise SailientError("unsupported-format", "Expected a JSON or YAML file.")
