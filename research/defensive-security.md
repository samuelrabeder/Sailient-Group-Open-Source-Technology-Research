# Defensive security and evidence preparation

## Abstract

Study a local workflow for assembling, validating, and reducing the sensitive content of authorized security audit evidence.

## Problem

Administrative exports arrive in different forms and can expose credentials, identifiers, or irrelevant records. Manual preparation obscures what changed and which checks a human performed.

## Background

NIST CSF groups cybersecurity outcomes across governance and operational work. NIST's Privacy Framework supplies a complementary vocabulary for managing privacy risks.

## Proposed architecture

Work only with synthetic exports at first. Normalize approved input, validate it against a known schema, apply conservative redaction, and emit a manifest recording source references and transformation versions without raw data. Separate an expected-evidence inventory from reviewer notes. Keep the output unapproved until a person checks and releases it.

## Applications

A fictional utility preparing patch inventory evidence or a public-sector IT team reviewing changes to maintenance documentation. This design does not connect to, scan, or act on a network or third-party system.

## Limitations

Schema validity does not prove a system is secure or that evidence is accurate. Redaction will miss some sensitive data. Compare review time, malformed-input detection, seeded redaction misses, and false positives against a manual baseline.

## Security/privacy

Enforce source authorization outside the research experiment. Keep outputs local and separate from originals. Have a second reader inspect seeded examples before a report is shared. No secrets, real incident data, or offensive functionality belong in this research line.

## Status

**Proposal.** Existing local validation and sanitization utilities are building blocks only; there is no audit product, event platform, or certification.

## Sources

- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12)
