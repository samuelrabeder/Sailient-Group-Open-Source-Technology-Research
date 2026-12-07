# Civilian sensor and edge hardware

## Abstract

Evaluate a non-actuating indoor environmental monitor that produces useful evidence even if it is offline or temporarily malfunctioning.

## Problem

Intermittent connectivity and missing sensor values are easy to mistake for normal operation. Reviewers need to know whether a reported result was measured, stale, estimated, or unavailable.

## Background

IETF SenML describes a portable format for measurements and time information. IETF's IoT firmware architecture provides context for update responsibilities. Referencing these documents is not a claim of conformance or a deployed device.

## Proposed architecture

Start with a simulator using synthetic room temperature and humidity. Keep timestamp, units, and quality markers together. Buffer a bounded number of readings locally and test what happens when clock alignment or connectivity is lost. Present later export as an operator-controlled step rather than a standing cloud connection.

## Applications

Indoor facilities maintenance, low-stakes environmental logging, and classroom monitoring demos. This does not control machinery, identify people, or support autonomous navigation.

## Limitations

Simulated readings are not hardware validation. Real sensors need independent checks for drift, calibration, safe mounting, and intended use. No safety-critical, medical, tracking, or deployment claims. First evaluation measures dropped readings, stale-value detection, and quality labeling.

## Security/privacy

Use synthetic data and avoid collecting personal, location, or surveillance information. Minimize identifiers and make export opt-in. Any future physical trial must remain a passive, authorized civilian evaluation.

## Status

**Proposal.** No hardware, firmware, or device control is shipped here. First deliverable would be a small synthetic measurement dataset.

## Sources

- [IETF RFC 8428: Sensor Measurement Lists](https://www.rfc-editor.org/rfc/rfc8428)
- [IETF RFC 9019: Firmware Update Architecture for IoT](https://www.rfc-editor.org/rfc/rfc9019)
