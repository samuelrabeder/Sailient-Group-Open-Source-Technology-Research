"""Validation for Sailient's local, declarative version-1 policy documents."""

from __future__ import annotations

import re

from .core import FilePath, SailientError, ValidationResult, fail, read_document

_ID = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,63}\Z")
_EFFECTS = ("allow", "deny", "require")


def validate_policy(path: FilePath) -> ValidationResult:
    """Validate a policy's shape and reject duplicate rule identifiers."""
    try:
        value = read_document(path)
    except SailientError as error:
        if error.exit_code == 2:
            raise
        return ValidationResult((error.issue,))
    if (
        not isinstance(value, dict)
        or set(value) != {"version", "rules"}
        or type(value["version"]) is not int
        or value["version"] != 1
    ):
        return fail("invalid-policy", "Policy must contain version 1 and a rules list.")
    rules = value["rules"]
    if not isinstance(rules, list) or not rules:
        return fail("invalid-rules", "Policy rules must be a nonempty list.")
    ids: set[str] = set()
    for index, rule in enumerate(rules, start=1):
        if not isinstance(rule, dict) or set(rule) - {"id", "effect", "description"}:
            return fail("invalid-rule", f"Rule {index} must contain only recognised fields.")
        identifier = rule.get("id")
        if not isinstance(identifier, str) or not _ID.fullmatch(identifier):
            return fail("invalid-rule-id", f"Rule {index} must have a valid identifier.")
        if identifier in ids:
            return fail("duplicate-rule-id", f"Rule {index} repeats an earlier identifier.")
        ids.add(identifier)
        if rule.get("effect") not in _EFFECTS:
            return fail("invalid-rule-effect", f"Rule {index} must have a supported effect.")
        if "description" in rule and (
            not isinstance(rule["description"], str) or not rule["description"].strip()
        ):
            return fail("invalid-rule-description", f"Rule {index} has an invalid description.")
    return ValidationResult()
