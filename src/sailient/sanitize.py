"""Deterministic, local redaction for text, JSON and JSON Lines logs."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Literal, TypeAlias

from .config import DEFAULT_CREDENTIAL_FIELDS, SanitizerConfig, load_config, normalise_key
from .core import MAX_OUTPUT_BYTES, FilePath, SailientError, Value, parse_json, read_utf8

LogFormat: TypeAlias = Literal["auto", "text", "json", "jsonl"]
_EMAIL = re.compile(
    r"(?<![\w.+-])[A-Za-z0-9.!#$%&'*+/?^_{}|~-]{1,64}"
    r"@[A-Za-z0-9](?:[A-Za-z0-9-]{0,62}\.)+[A-Za-z]{2,63}\b"
)
_HEADER = re.compile(r"(?im)^([ \t]*(?:authorization|cookie|set-cookie)[ \t]*:[ \t]*)[^\r\n]*")


class _Redactor:
    def __init__(self, config: SanitizerConfig) -> None:
        self.config = config
        self.names = {normalise_key(key) for key in DEFAULT_CREDENTIAL_FIELDS}
        self.names.update(normalise_key(key) for key in config.credential_fields)
        placeholder = re.escape(config.replacement)
        # Match only known field names. In free-form messages, matching and
        # consuming unrelated assignments first can hide a later credential.
        spellings = [r"[_.-]{0,2}".join(map(re.escape, name)) for name in sorted(self.names)]
        field = "(?:" + "|".join(spellings) + ")"
        self.pair = re.compile(
            rf"""(?<![\w.-])(?P<key>"{field}"|'{field}'|{field})[ \t]*[:=][ \t]*"""
            rf"""(?P<value>{placeholder}|"(?:\\.|[^"\\\r\n])*"|'(?:\\.|[^'\\\r\n])*'"""
            r"""|(?:Bearer|Basic)[ \t]+[^\s,;}\]]+|[^\s,;}\]]+)""",
            re.IGNORECASE,
        )

    def email(self, text: str) -> str:
        if not self.config.redact_email:
            return text
        return _EMAIL.sub(lambda _: self.config.replacement, text)

    def text(self, text: str) -> str:
        replacement = self.config.replacement
        text = _HEADER.sub(lambda match: match[1] + replacement, text)

        def redact(match: re.Match[str]) -> str:
            value = match["value"]
            prefix = match[0][: match.start("value") - match.start()]
            if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
                quote = value[0]
                escaped = replacement.replace("\\", "\\\\").replace(quote, "\\" + quote)
                return prefix + quote + escaped + quote
            return prefix + replacement

        return self.email(self.pair.sub(redact, text))

    def tree(self, value: Value) -> Value:
        if isinstance(value, str):
            return self.text(value)
        if isinstance(value, list):
            return [self.tree(item) for item in value]
        if isinstance(value, dict):
            result: dict[str, Value] = {}
            reserved = {key for key in value if self.email(key) == key}
            suffixes: dict[str, int] = {}
            for key, item in value.items():
                safe_key = self.email(key)
                if safe_key != key and (safe_key in result or safe_key in reserved):
                    n = suffixes.get(safe_key, 2)
                    while f"{safe_key}:{n}" in result or f"{safe_key}:{n}" in reserved:
                        n += 1
                    suffixes[safe_key] = n + 1
                    safe_key = f"{safe_key}:{n}"
                result[safe_key] = (
                    self.config.replacement if normalise_key(key) in self.names else self.tree(item)
                )
            return result
        return value


def _auto_format(path: FilePath) -> LogFormat:
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        return "json"
    if suffix in {".jsonl", ".ndjson"}:
        return "jsonl"
    return "text"


def _dump(value: Value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sanitize_file(
    path: FilePath, *, config: FilePath | SanitizerConfig | None = None, format: LogFormat = "auto"
) -> str:
    """Return sanitized content without modifying the source or writing externally.

    The configured field patterns and common email syntax are not a guarantee
    that arbitrary secrets, names or personal data have all been removed.
    """
    settings = load_config(config) if isinstance(config, (str, Path)) else config
    if settings is not None and not isinstance(settings, SanitizerConfig):
        raise SailientError("invalid-config", "Expected a sanitizer configuration or file path.")
    redactor = _Redactor(settings if settings is not None else SanitizerConfig())
    mode = _auto_format(path) if format == "auto" else format
    if mode not in {"text", "json", "jsonl"}:
        raise SailientError("unsupported-format", "Expected text, JSON or JSONL logs.")
    source = read_utf8(path)
    if mode == "json":
        result = _dump(redactor.tree(parse_json(source))) + "\n"
    elif mode == "jsonl":
        records: list[str] = []
        size = 0
        for line in source.split("\n"):
            if not line.strip():
                continue
            record = _dump(redactor.tree(parse_json(line))) + "\n"
            size += len(record.encode("utf-8"))
            if size > MAX_OUTPUT_BYTES:
                raise SailientError(
                    "output-too-large", "Sanitized output exceeds the 16 MiB limit."
                )
            records.append(record)
        result = "".join(records)
    else:
        result = redactor.text(source)
    if len(result.encode("utf-8")) > MAX_OUTPUT_BYTES:
        raise SailientError("output-too-large", "Sanitized output exceeds the 16 MiB limit.")
    return result
