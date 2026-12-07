# Repository instructions for GitHub Copilot

- Treat this as a public repository, not a source for or mirror of internal Sailient work. Never copy from private repositories or include secret, personal, customer, or unpublished data.
- Write documentation, public code comments, and user-facing CLI help in English.
- Keep the first implementation one typed Python 3.11+ distribution and CLI. Focus on local input validation, redaction, policy structure validation, and configuration checks. Do not invent finished modules or product capabilities.
- Do not add a cloud service, model provider, API key, telemetry, runtime dependency, or an extra application unless maintainers approve the scope explicitly. The core workflow must be usable offline.
- Fail clearly for invalid data and invalid configuration. Avoid printing original sensitive values, including in error paths or logs. Test normal operation and rejection behavior with synthetic data.
- Prefer small, reviewable changes. Add meaningful tests and document changed public behavior; follow the repository's existing checks in the README. Do not claim a command passed unless it was run.
- Do not change licensing files or license metadata, publish a package, enable external integrations, or assume branch-protection or security-reporting features. Maintainers own those decisions.
- Public cyber examples must stay defensive. Do not add exploit code, intrusion workflows, or attack-enabling tutorials. Do not add weapon functionality, guidance, or targeting.
