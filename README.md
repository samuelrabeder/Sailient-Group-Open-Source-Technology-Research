# Sailient Group · Open Source Technology & Research

**Build Systems That Matter**

Sailient Group's official public repository for technology research, documentation, experimental projects, and tools for sovereign AI, defensive cybersecurity, intelligent automation, infrastructure, and integrated software and hardware.

This repository contains an **early development toolkit** and **proposed research directions**. It does not expose Sailient's private systems, customer data, or internal infrastructure. The toolkit is not production-ready or a security control on its own. Research notes are not claims of deployed capabilities.

## Start here

| If you want to… | Read… |
| --- | --- |
| Install from this checkout and run a command | [Getting started](docs/getting-started.md) |
| Use the CLI or Python APIs | [CLI and SDK reference](docs/cli-and-sdk.md) |
| Understand the package and its trust boundary | [Architecture](docs/architecture/README.md) |
| Browse proposals and exploratory work | [Research index](research/README.md) |
| Contribute, request help, or report a security issue | [Contributing](CONTRIBUTING.md) · [Support](SUPPORT.md) · [Security](SECURITY.md) |

## Quick start

Requires Python 3.11 or newer. The distribution is `sailient-public-tools`; its import and command are both `sailient`. From a checked-out copy:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
sailient --help
sailient --version
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1` rather than the shell activation above. No PyPI release is advertised; install only from a checkout you intend to use.

The initial commands operate on **local files**:

- `sailient validate examples/data.json` checks JSON. CSV is also supported. Add `--schema examples/data.schema.json` to validate this example against a schema.
- `sailient sanitize examples/application.log` outputs a redacted copy for inspection; it does not overwrite the source or guarantee removal of all sensitive information.
- `sailient policy validate examples/policy.yaml` and `sailient config validate examples/config.yaml` check document structure, not policy enforcement or infrastructure security.

For contributor tooling, run `python -m pip install -e '.[dev]'`, then `python -m ruff check .`, `python -m mypy src`, and `python -m pytest`. See [getting started](docs/getting-started.md) for a worked examples.

## Project status and governance

See the [roadmap](ROADMAP.md), [changelog](CHANGELOG.md), [governance](GOVERNANCE.md), [code of conduct](CODE_OF_CONDUCT.md), and [notice](NOTICE). Please use the private reporting route in [SECURITY.md](SECURITY.md) for vulnerabilities; do not post sensitive details publicly.

**License pending.** No open-source license has been selected or granted for this repository's original code and documentation. Public visibility and the project name do not grant rights to use, modify, or redistribute it. Obtain permission where required. Third-party materials retain their own terms.
