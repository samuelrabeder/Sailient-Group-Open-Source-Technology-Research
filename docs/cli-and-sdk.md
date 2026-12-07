# CLI and SDK reference

## Commands

| Command | What it checks or produces |
| --- | --- |
| `sailient --help` | Available subcommands and global help. |
| `sailient --version` | Installed toolkit version. |
| `sailient validate examples/data.json` | Whether the input is valid JSON. |
| `sailient validate examples/data.json --schema examples/data.schema.json` | Whether the data conforms to a supplied local JSON Schema. |
| `sailient validate examples/data.csv` | Whether CSV has unique, nonempty headers and a consistent column count. |
| `sailient sanitize examples/application.log` | Sanitized output from a local text log. The source is not rewritten. |
| `sailient sanitize events.jsonl --format jsonl --config config.yaml` | Sanitized output for explicitly selected newline-delimited JSON, using the supplied settings. Supported formats: `text`, `json`, `jsonl`. |
| `sailient policy validate examples/policy.yaml` | Whether the local YAML document has the supported policy structure. It does not evaluate requests or enforce permissions. |
| `sailient config validate examples/config.yaml` | Whether the local YAML document has the supported configuration structure. It does not check a runtime deployment. |

Add `--json` to a leaf command for machine-readable output. For successful sanitization the JSON output is an object containing a `content` string. Do not pipe raw diagnostics or redacted content to public logs without inspection.

| Exit code | Meaning |
| --- | --- |
| 0 | Success. |
| 1 | Invalid data, schema, policy, or configuration. |
| 2 | Operational error or incorrect command usage. |

## Input boundaries

Data files use `.json` or `.csv` extensions. Schema validation supports Draft 2020-12 and same-document references only. With CSV, the schema sees an array of row objects, keyed by header name, with **string** cell values. CSV uses comma separators; it does not guess the delimiter. Policy and configuration files use `.yaml` or `.yml` and only JSON-compatible YAML data, without aliases. UTF-8 input files are capped at 8 MiB and parsed nesting is bounded. Review the [architecture and trust boundary](architecture/README.md) before use on sensitive data.

## Policy documents

A version 1 policy contains a nonempty `rules` list. Each rule has a unique `id`, an `effect` of `allow`, `deny`, or `require`, and can have a `description`. Example:

```yaml
version: 1
rules:
  - id: human-review
    effect: require
    description: A person reviews the sample output before sharing it.
```

Unknown policy and rule keys are rejected. Rule IDs and descriptions are data, not code. Validation cannot prove that a rule is appropriate, that it matches a specific operation, or that a third party will honor it.

## Configuration documents

A version 1 configuration may include sanitizer preferences:

```yaml
version: 1
sanitizer:
  redact_email: true
  credential_fields: [pin]
  replacement: "[REDACTED]"
```

Unknown configuration and sanitizer keys are rejected. Additional `credential_fields` extend the built-in redaction fields. A configuration that disables or changes redaction should be reviewed before handling anything sensitive. Source files are still sensitive; protect them separately.

## Python package

The CLI and Python entry points ship together as one typed distribution. This example handles validation and an operational error without printing untrusted input:

```python
from pathlib import Path

from sailient import SailientError, validate_data

try:
    result = validate_data(
        Path("examples/data.json"),
        schema=Path("examples/data.schema.json"),
    )
except SailientError:
    print("Unable to read or process the input.")
else:
    if result.valid:
        print("Input passed validation.")
    else:
        for issue in result.issues:
            print(issue.code, issue.message)
```

| Public operation | Inputs and return value |
| --- | --- |
| `validate_data(path, *, schema=None)` | Data path and optional schema path; returns `ValidationResult`. |
| `validate_policy(path)` | Policy path; returns `ValidationResult`. |
| `validate_config(path)` | Configuration path; returns `ValidationResult`. |
| `sanitize_file(path, *, config=None, format="auto")` | Log path, optional config path, and format; returns sanitized text. |

Paths accept `str` or `pathlib.Path`. Inspect `ValidationResult.valid`, `ValidationResult.issues`, or its dictionary representation from `.as_dict()`. Operational errors and invalid sanitizer inputs can raise `SailientError`. These interfaces are in development; avoid private implementation modules.
