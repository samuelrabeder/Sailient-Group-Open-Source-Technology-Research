"""Validation and typed settings for the local sanitizer."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .core import FilePath, SailientError, ValidationResult, read_document

DEFAULT_CREDENTIAL_FIELDS = (
    "access_token",
    "api_key",
    "authorization",
    "client_secret",
    "cookie",
    "credential",
    "credentials",
    "password",
    "passwd",
    "private_key",
    "refresh_token",
    "secret",
    "set_cookie",
    "token",
)
_FIELD_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,63}\Z")


def normalise_key(key: str) -> str:
    return re.sub(r"[_.-]", "", key.lower())


@dataclass(frozen=True, slots=True)
class SanitizerConfig:
    """Sanitizer settings; custom credential fields extend the built-in set."""

    redact_email: bool = True
    credential_fields: tuple[str, ...] = ()
    replacement: str = "[REDACTED]"

    def __post_init__(self) -> None:
        if type(self.redact_email) is not bool:
            raise SailientError("invalid-redact-email", "redact_email must be a boolean.")
        fields = self.credential_fields
        if (
            not isinstance(fields, tuple)
            or len(fields) > 64
            or any(not isinstance(item, str) or not _FIELD_NAME.fullmatch(item) for item in fields)
            or len({normalise_key(item) for item in fields}) != len(fields)
        ):
            raise SailientError(
                "invalid-credential-fields", "Expected up to 64 unique credential field names."
            )
        replacement = self.replacement
        if (
            not isinstance(replacement, str)
            or not replacement.strip()
            or len(replacement) > 64
            or not replacement.isprintable()
        ):
            raise SailientError(
                "invalid-replacement", "Replacement must be 1–64 printable characters."
            )


def load_config(path: FilePath) -> SanitizerConfig:
    """Load a checked JSON or YAML configuration."""
    value = read_document(path)
    if (
        not isinstance(value, dict)
        or set(value) - {"version", "sanitizer"}
        or type(value.get("version")) is not int
        or value["version"] != 1
    ):
        raise SailientError(
            "invalid-config", "Configuration must use version 1 and recognised fields."
        )
    settings = value.get("sanitizer", {})
    if not isinstance(settings, dict) or set(settings) - {
        "redact_email",
        "credential_fields",
        "replacement",
    }:
        raise SailientError(
            "invalid-sanitizer", "Expected a sanitizer object with recognised fields."
        )
    email = settings.get("redact_email", True)
    fields = settings.get("credential_fields", [])
    replacement = settings.get("replacement", "[REDACTED]")
    if not isinstance(email, bool):
        raise SailientError("invalid-redact-email", "redact_email must be a boolean.")
    if not isinstance(fields, list) or not all(isinstance(item, str) for item in fields):
        raise SailientError(
            "invalid-credential-fields", "Expected a list of credential field names."
        )
    if not isinstance(replacement, str):
        raise SailientError("invalid-replacement", "Replacement must be a string.")
    names = tuple(item for item in fields if isinstance(item, str))
    return SanitizerConfig(email, names, replacement)


def validate_config(path: FilePath) -> ValidationResult:
    """Validate config shape and rule consistency without printing values."""
    try:
        load_config(path)
    except SailientError as error:
        if error.exit_code == 2:
            raise
        return ValidationResult((error.issue,))
    return ValidationResult()
