# Public roadmap

This is a sequence of priorities, not a release schedule or a statement of commercial capability. Later phases depend on demonstrated usefulness and maintainer capacity.

## Phase 1: Foundation

- Review the local Python toolkit: JSON and CSV validation, log redaction, policy structure validation, and configuration checks.
- Verify installation, CLI and Python APIs, security boundaries, and packaged artifacts.
- Approve licensing, contribution terms, and a private security reporting route before inviting code contributions or publishing releases.

## Phase 2: Developer tooling

- Improve output compatibility and version the public configuration and policy formats.
- Expand CLI and Python API examples using synthetic data and contributor feedback.
- Add formats or dependencies only when a specific use case warrants the maintenance cost.

## Phase 3: Research and interoperability

- Develop narrowly scoped, reproducible reference implementations for published research proposals.
- Evaluate portable model interfaces without requiring a hosted provider.
- Explore human approval, privacy-oriented tooling, and versioned event or data interfaces.

## Phase 4: Ecosystem expansion

- Consider additional SDKs and tools if there is evidence of downstream interest.
- Document interoperability with civilian sensors and edge hardware as public, synthetic examples become available.
- Establish ongoing maintenance expectations before supporting external integrations or committing to a release cadence.

See the [research index](research/README.md) for proposed work and [governance](GOVERNANCE.md) for decision and release rules.
