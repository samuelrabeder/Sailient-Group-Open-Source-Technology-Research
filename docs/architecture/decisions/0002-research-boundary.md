# ADR 0002 · Separate proposals from shipped capabilities

**Status:** Accepted for the initial development baseline.

## Context

Public concepts can signal research direction without implying that Sailient delivers production systems, certified products, or private deployments.

## Decision

Keep exploratory design material in `research/` and label its status, unknowns, limitations, and privacy boundaries. Keep implementation docs in `docs/`. Proposals use public references and synthetic examples. Do not include private architecture, customer material, or claims without supporting evidence.

## Consequences

A proposal may exist without code or a date. A proposal only moves into implementation documentation after maintainers can demonstrate and test the behavior. Research links must point to official specifications or original sources where practical.
