# Governance

## Scope and responsibility

This public repository is a small, independent workspace for shareable tools and research. It is not a mirror of internal Sailient work. Public design notes are proposals or experiments unless a released implementation and its documentation establish otherwise.

People with repository maintainer access decide what merges and what is released. Contributors can propose changes, report problems, improve documentation, and review public pull requests. A contribution does not imply membership in Sailient or authority to make commitments on its behalf.

## Decisions and review

- Routine changes go through a focused pull request with stated scope, reproducible checks, and human review.
- Changes to supported environments, public interfaces, dependencies, data handling, or licensing get a recorded decision before release. Note the alternatives, tradeoffs, and responsible maintainer.
- On disputed changes, maintainers should explain the decision in the relevant issue or pull request. Protect private reports and data.
- A release must have a version, changelog, and checks actually run. No automatic publication follows from a merge. See the [roadmap](ROADMAP.md) and [security policy](SECURITY.md).

## Licensing decision (pending)

The comparison below is a recommendation, not a license grant or repository metadata decision.

| Candidate | Tradeoff |
| --- | --- |
| [MIT](https://opensource.org/license/mit) | Short permissive license with a copyright/permission notice condition. Its text does not include an explicit patent grant. |
| [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Permissive license with explicit contributor patent terms, plus more detailed redistribution and notice obligations. |

**Recommendation: review Apache-2.0 first** for an infrastructure toolkit intended for contributions from multiple organizations. Choose MIT if the maintainers prefer simpler notices and have separately considered the absence of express patent terms in the text. A maintainer needs to approve the license and verify copyright and third-party rights before adding a license file, declaring package metadata, or releasing artifacts under it. Nothing here changes the rights in existing material.
