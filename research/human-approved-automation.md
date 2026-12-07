# Human-approved automation

## Abstract

Explore a workflow in which software can prepare routine administrative actions but cannot bypass a designated human review step.

## Problem

An apparently successful automated action may hide missing context, run twice after a retry, or proceed despite disagreement. Operators need to see the proposed change and understand when they can stop it.

## Background

State-machine notation gives explicit transitions and guard conditions. Telemetry conventions provide a common vocabulary for tracing execution; neither substitutes for authorization or business rules.

## Proposed architecture

Represent each action as a draft with a stable identifier and a digest of its proposed inputs. A small state machine tracks drafted, awaiting review, approved, executed, or rejected states. Changed inputs invalidate approval. A synthetic adapter records intended writes without affecting real systems, and events explain why transitions advanced or stopped.

## Applications

Preparing a document routing decision, generating an internal maintenance checklist, or drafting a non-production administrative change request.

## Limitations

A one-step simulation does not establish correctness under concurrency, distributed outages, or complex approval hierarchies. Test duplicate input, stale approval, rejection, and interrupted execution. Report unauthorized transitions and duplicate simulated writes.

## Security/privacy

Keep identities fictional in public fixtures. Minimize captured payloads in event logs. Separate proposal from approval and simulated execution. Do not connect this early experiment to live accounts or infrastructure.

## Status

**Proposal.** Current policy validation does not enforce approval or run jobs.

## Sources

- [W3C State Chart XML recommendation](https://www.w3.org/TR/scxml/)
- [OpenTelemetry specification](https://opentelemetry.io/docs/specs/otel/)
