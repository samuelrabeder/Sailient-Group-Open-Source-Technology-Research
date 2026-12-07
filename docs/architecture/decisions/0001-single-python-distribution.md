# ADR 0001 · One typed Python distribution

**Status:** Accepted for the initial development baseline.

## Context

The first utilities share file handling, validation, redaction, and a small set of public Python operations. Publishing multiple packages or separate SDK stubs would add version coupling before a stable external interface exists.

## Decision

Use one `src/sailient` distribution for the CLI and typed Python API on Python 3.11+. Keep the command layer separate from reusable operations. Package typing with the module and test public behavior through the installed entry point as well as direct calls. Do not advertise a PyPI release until one exists.

## Consequences

The initial install and test workflow stays simple. Every new command must respect the local-file boundary and remain independently testable. Revisit this decision only when a distinct release lifecycle or safely separable dependency surface warrants it.
