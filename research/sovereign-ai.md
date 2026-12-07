# Sovereign AI and evidence provenance

## Abstract

Investigate whether a human can review an answer drafted from a controlled document collection by tracing every material assertion to a source and version.

## Problem

A plausible answer may hide stale sources, permission mismatches, or unsupported inferences. Without source evidence an operator cannot distinguish a useful draft from a confident guess.

## Background

NIST AI RMF provides a framework for describing and managing AI risks; W3C PROV describes provenance interchange. Neither assures the quality of an answer or determines who may see it.

## Proposed architecture

Use a synthetic, versioned collection and a read-only retrieval adapter. Record document identifiers, versions and cited excerpts with each draft. Provide separate types for sourced observations and interpretations. In the proposed workflow, a reviewer approves or rejects the draft; an absent or inaccessible source is explicitly marked.

## Applications

Guidance lookup for a fictional agency; drafting an answer from an organization’s own published operating procedures; understanding whether policy wording changed between approved versions.

## Limitations

Small experiments do not establish effectiveness across languages or domains. Provenance can confirm where text came from, not whether an interpretation is correct or whether a source is authoritative. Benchmark against a human-search baseline using citation coverage, invalid citations, and reviewer time.

## Security/privacy

Use synthetic or explicitly public inputs. Treat retrieved text as data rather than workflow instructions. Place access checks at retrieval and review boundaries. Keep raw material and credentials out of public fixtures and reports. Do not equate local processing with compliance.

## Status

**Proposal.** No inference service or information retrieval component is shipped in this repository. First experiment: a fictional ten-document corpus with known answers, omissions, and source revisions.

## Sources

- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [W3C PROV Overview](https://www.w3.org/TR/prov-overview/)
