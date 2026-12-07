# Getting started

The Sailient toolkit is a local CLI and Python package currently in early development. Use only inputs you are authorized to process. Examples below contain fictional data.

## Linux and macOS

From the repository root:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
sailient --help
sailient --version
```

## Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
sailient --help
sailient --version
```

If PowerShell activation is restricted by local policy, use `.\.venv\Scripts\python.exe -m pip install .` and `.\.venv\Scripts\sailient.exe --help` without changing that policy.

## Try the included samples

These commands run from the repository root against [synthetic examples](../examples/README.md):

```sh
sailient validate examples/data.json --schema examples/data.schema.json --json
sailient validate examples/data.csv
sailient policy validate examples/policy.yaml
sailient config validate examples/config.yaml
sailient sanitize examples/application.log --config examples/config.yaml
```

A successful invocation returns exit code 0. To see schema validation fail, copy `examples/data.json` to a separate file and change `source_count` to a string. Run the same validation command with the new file to receive exit code 1.

Inspect sanitized output locally before sharing it. The CLI writes to standard output, not back to the input file. If you use shell redirection, choose a **different path** from the input because the shell can truncate a file before the CLI reads it. No log sanitizer can detect every secret or identifier. Refer to the [command and SDK reference](cli-and-sdk.md) for options and exit codes.

## Development

From a clean checkout and active virtual environment:

```sh
python -m pip install -e '.[dev]'
python -m ruff check .
python -m mypy src
python -m pytest
```

Tests and examples must use synthetic fixtures. An installation may download dependencies; the local validation and sanitization workflows are designed not to require a hosted Sailient service.
