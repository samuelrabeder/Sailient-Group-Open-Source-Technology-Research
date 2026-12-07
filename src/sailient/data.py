"""Local JSON, CSV and Draft 2020-12 JSON Schema validation."""

from __future__ import annotations

import csv
import io
import re
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from referencing import Registry
from referencing.exceptions import Unresolvable

from .core import (
    MAX_NODES,
    FilePath,
    SailientError,
    ValidationResult,
    Value,
    fail,
    parse_json,
    read_utf8,
)

_DIALECTS = {
    "https://json-schema.org/draft/2020-12/schema",
    "https://json-schema.org/draft/2020-12/schema#",
}


def _parse_csv(text: str) -> Value:
    result: list[Value] = []
    try:
        rows = csv.reader(io.StringIO(text, newline=""), strict=True)
        headers = next(rows, [])
        if (
            not headers
            or any(not item.strip() for item in headers)
            or len(set(headers)) != len(headers)
        ):
            raise SailientError("invalid-csv-header", "CSV headers must be nonempty and unique.")
        cells = len(headers)
        for row in rows:
            cells += len(row)
            if cells > MAX_NODES:
                raise SailientError("input-too-complex", "Input exceeds the item limit.")
            if len(row) != len(headers):
                raise SailientError(
                    "invalid-csv-row", "A CSV row has a different field count from the header."
                )
            item: dict[str, Value] = dict(zip(headers, row, strict=True))
            result.append(item)
    except csv.Error:
        raise SailientError("invalid-csv", "Input is not valid supported CSV.") from None
    return result


def _check_references(schema: Value) -> None:
    """Check subschemas, without mistaking literal data for schema keywords."""
    if not isinstance(schema, dict):
        return
    for name in ("$ref", "$dynamicRef"):
        reference = schema.get(name)
        if isinstance(reference, str) and not reference.startswith("#"):
            raise SailientError(
                "schema-external-ref", "Only same-document references are supported."
            )
    if "$schema" in schema:
        dialect = schema["$schema"]
        if not isinstance(dialect, str) or dialect not in _DIALECTS:
            raise SailientError("schema-dialect", "Expected JSON Schema Draft 2020-12.")

    for name in ("$defs", "definitions", "properties", "patternProperties", "dependentSchemas"):
        child_map = schema.get(name)
        if isinstance(child_map, dict):
            for child in child_map.values():
                _check_references(child)
    for name in ("allOf", "anyOf", "oneOf", "prefixItems"):
        children = schema.get(name)
        if isinstance(children, list):
            for child in children:
                _check_references(child)
    for name in (
        "additionalProperties",
        "contains",
        "else",
        "if",
        "items",
        "not",
        "propertyNames",
        "then",
        "unevaluatedItems",
        "unevaluatedProperties",
    ):
        _check_references(schema.get(name))


def validate_data(path: FilePath, *, schema: FilePath | None = None) -> ValidationResult:
    """Validate JSON or CSV, optionally against an offline Draft 2020-12 schema."""
    suffix = Path(path).suffix.lower()
    try:
        if suffix == ".json":
            value = parse_json(read_utf8(path))
        elif suffix == ".csv":
            value = _parse_csv(read_utf8(path))
        else:
            return fail("unsupported-format", "Expected a JSON or CSV file.")
        if schema is not None:
            definition = parse_json(read_utf8(schema))
            if not isinstance(definition, (bool, dict)):
                return fail("invalid-schema", "A schema must be a JSON object or boolean.")
            _check_references(definition)
            Draft202012Validator.check_schema(definition)
            # An empty registry has no retrieval callback. Unknown references
            # fail locally, even if a future schema keyword is added.
            validator = Draft202012Validator(definition, registry=Registry())
            if next(validator.iter_errors(value), None) is not None:
                return fail("schema-mismatch", "Input does not conform to the supplied schema.")
    except SailientError as error:
        if error.exit_code == 2:
            raise
        return ValidationResult((error.issue,))
    except (SchemaError, Unresolvable, RecursionError, ValueError, TypeError, re.error):
        return fail("invalid-schema", "Schema could not be evaluated safely.")
    return ValidationResult()
