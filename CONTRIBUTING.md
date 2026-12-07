# Contributing to Sailient's public repository

This repository is for public, reproducible work. Proposed contributions should be small enough to review, runnable locally, and based on code and data that can be shared publicly.

## Before opening a pull request

1. Read the [README](README.md), the [roadmap](ROADMAP.md), and the [code of conduct](CODE_OF_CONDUCT.md). For security issues, follow the [security policy](SECURITY.md) instead of opening a public issue.
2. Check for an existing issue. For a new dependency, public interface change, repository restructuring, or major new feature, open a proposal before writing the implementation.
3. Use Python 3.11 or newer. Follow the [README](README.md) for the editable installation and development checks. A contribution must not require a paid service, hosted model, account, API key, or network access for its core behavior.
4. Keep changes typed. Test normal and failure cases, update the relevant documentation, and add an entry under **Unreleased** in the [changelog](CHANGELOG.md) if behavior changes.
5. Explain what you changed and which checks you actually ran. Smaller, independent pull requests are easier to verify.

## Local checks

From the repository root, in a Python virtual environment:

```sh
python -m pip install -e ".[dev]"
python -m ruff check .
python -m mypy
python -m pytest
```

Dependency installation may require network access. The toolkit's core behavior and its synthetic test data must not.

## Data and provenance

- Use invented or redistributable examples. Do not include production data, personal information, credentials, internal documents, or code copied from private repositories.
- Do not paste raw records, original identifiers, or sensitive payloads into issues, pull requests, fixtures, logs, or screenshots. Replace them with synthetic equivalents.
- Only submit work you have permission to publish. Identify third-party material, its source and applicable terms. Ask before adding an asset or dependency with unclear terms.
- Automation-assisted contributions are welcome when a human reviews the diff, understands its behavior, checks provenance, and can reproduce its results.
- Third-party code contributions should wait until maintainers publish an approved contribution and licensing basis. These guidelines do not themselves grant a license.

Scope and decisions are described in [governance](GOVERNANCE.md). For usage questions, see [support](SUPPORT.md).
