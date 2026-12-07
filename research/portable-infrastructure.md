# Portable infrastructure

## Abstract

Study whether the same small service can be reviewed and reproduced in two isolated, non-production environments using documented configuration and release evidence.

## Problem

Teams can describe an environment as portable without preserving the build inputs, configuration assumptions, or distinctions between stateful systems and replaceable components.

## Background

SLSA provides vocabulary for software supply-chain integrity and provenance. The NIST Privacy Framework helps account for data processing risks where logs and system metadata can carry sensitive content.

## Proposed architecture

Begin with one fictional service and synthetic traffic in disposable local environments. Record dependency versions, build provenance, input contracts, and required storage. Define which deployment inputs are portable, which are site-specific, and how an operator compares observed behavior with a saved configuration.

## Applications

Evaluating a local development baseline and comparing two non-production hosting layouts. Later operator guides may separate data retention, configuration, and control boundaries, but no deployment is represented here.

## Limitations

A reproducible example is not evidence that workloads survive production failures or are compliant. Performance comparisons must report hardware, inputs, and error conditions. Measure reproducibility, configuration drift, and time to recover a synthetic service.

## Security/privacy

No real infrastructure inventories, authority credentials, customer records, or endpoints. Shell output, build artifacts, and telemetry need review before publication. Use throwaway local resources and do not assume production permissions.

## Status

**Proposal.** This public repository has no production deployment template or operational control plane.

## Sources

- [SLSA specification](https://slsa.dev/spec/v1.1/)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
