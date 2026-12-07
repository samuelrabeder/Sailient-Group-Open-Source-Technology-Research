# Architecture

## Current implementation

Sailient ships one Python 3.11+ distribution. The CLI is an adapter over a small Python API for local JSON and CSV validation, structured or textual log sanitization, and YAML document validation. It does not contain a hosted control plane, AI inference, policy enforcement, or hardware control.

```mermaid
flowchart LR
    A["Local CLI user"] --> B["sailient CLI"]
    C["Local Python caller"] --> D["Public Python API"]
    B --> D
    D --> V["Validate data, policy, or config"]
    D --> S["Sanitize log content"]
    I["Authorized local input"] --> V
    I --> S
    V --> R["Validation result"]
    S --> T["Sanitized copy, review before sharing"]
```

### Data and trust boundaries

- Inbound files are untrusted bytes until parsed and validated. Parse validity describes syntax; it is not authorization or verification of truth.
- The API accepts file inputs and returns results to the caller. A terminal, shell history, CI log, or output path is outside the package's trust boundary.
- Redaction reduces specific exposures. It does not anonymize, classify, or certify information as safe to release.
- Installation can fetch Python dependencies. Routine commands do not call a Sailient service. Deliberately keep research designs and production integrations separate.
- A local schema describes data shape. Supply trusted schemas and choose applicable validation controls at the boundary of the calling application.

### Known non-goals

No remote reference broker, access-control decision engine, production certification, remote execution, automatic disclosure, or promises of regulatory compliance.

## Decision records

- [ADR 0001: One typed Python distribution](decisions/0001-single-python-distribution.md)
- [ADR 0002: Separate research proposals from shipped capability](decisions/0002-research-boundary.md)

Research diagrams are **proposals**, not components of this architecture. See the [research index](../../research/README.md).

## Package and data flow

```mermaid
flowchart TD
    CLI["CLI adapter"] --> SDK["Public package API"]
    SDK --> DV["JSON / CSV validator"]
    SDK --> PV["Policy structure validator"]
    SDK --> CV["Configuration validator"]
    SDK --> LS["Log sanitizer"]
    DV --> CORE["Bounded file input and JSON parsing"]
    PV --> CORE
    CV --> CORE
    LS --> CORE
    LS --> CV
    DV --> DEP["jsonschema + referencing"]
    CORE --> YAML["PyYAML safe loader"]
```

Data validation parses UTF-8 JSON or structured CSV, applies a reviewed local schema if supplied, and returns a finding code if the input is invalid. Policy validation checks the version, field types, and unique rule IDs without interpreting effects. The sanitizer separately applies configured redaction rules to text or structured records and returns a copy. Both CLI and SDK use the same implementation.

## Review and release lifecycle

```mermaid
flowchart LR
    W["Development branch"] --> P["Pull request after maintainer approval"]
    P --> C["Tests, lint, type checks, audit, artifact build"]
    C --> R["Human review and provenance check"]
    R --> D{"License, reporting and release approved?"}
    D -- No --> H["Keep as review candidate"]
    D -- Yes --> M["Maintainer decides whether to release"]
```

CI builds and verifies artifacts for review; no workflow publishes a package, deployment, or release.
