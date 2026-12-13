# Methodology

The goal is useful, maintainable localization, not a particular number of pull requests. The upstream project decides whether a contribution belongs in its codebase.

## Roles and responsibilities

| Role | Responsibility |
|---|---|
| Project coordinator (Jokin) | Selects and approves the scope, personally reviews translations, resolves wording decisions, authorizes publication, and responds to maintainers. |
| Drafting agent (normally Claude) | Produces a complete draft from a pinned source catalog using the working glossary and project-specific context. |
| Review agent (normally ChatGPT) | Independently compares the draft with the source, identifies semantic and technical problems, records corrections and prepares validation. This is AI-assisted review, not a second human review. |
| Technical review agent (normally Copilot) | Focused read-only review of catalogs, registration, evidence and small code changes when useful; does not replace linguistic review or run tests in the read-only profile. |
| Validation tools | Check catalog integrity, preserve exact candidate hashes, and run relevant upstream tests against the baseline and proposed changes. |

Roles are defined by responsibilities rather than model names. A replacement must meet the same evidence, permission and quality requirements. Avoid redundant reviews; escalate difficult technical issues to Codex or another suitable reviewer. Reports to Jokin are normally in Spanish; upstream PR text follows the upstream language convention.

These roles describe the established workflow; they do not imply that either model has been fine-tuned for Basque, or that every historical contribution has the same evidence or test coverage.

## Workflow

1. **Check upstream suitability.** Read contribution rules, AI policies, translation platform instructions, source catalog, license and relevant open issues and PRs. Respect native-speaker, issue-first and human-review requirements. Do not bypass an English-only policy or a maintainer's refusal. Use the project's preferred contribution channel.
2. **Freeze the source.** Record the target branch, base commit, paths, source blob hashes, and existing locale coverage. Include necessary backend, frontend and documentation catalogs. Do not overwrite an existing translation without a justified improvement.
3. **Draft.** Create a reviewable table with stable keys, source text, existing Spanish if any, proposed translations and contextual notes. Use Euskara batua and the terminology of the actual interface. Preserve identifiers, markup, placeholders and source meaning.
4. **Independent AI-assisted review.** Compare all proposed strings against their sources, record justified changes, and surface unresolved linguistic or technical questions. Do not silently invent context or source citations.
5. **Personal review and approval.** Jokin personally reviews the translations before approving publication. Changes affecting wording after approval require renewed review of the affected text. The user may reject any suggestion. This step cannot be replaced by an automated check or by an agent's assurance.
6. **Technical validation.** Verify exact keys, placeholders, data types, formatting and references. Run applicable native tests, build checks and locale-registration checks in an isolated environment. Distinguish baseline failures, candidate regressions, skipped tests and tests not available. Never change tests merely to conceal a failure.
7. **Publish with authorization.** Recheck upstream base and overlap. Commit only approved changes; use signed commits when available, and describe actual scope, AI assistance and actual test results in English unless upstream requests otherwise. Prefer the upstream grouping convention; never split contributions to inflate statistics.
8. **Follow through.** Respond to maintainers, correct issues, check conflicts and new source strings, and record accepted, open and closed contributions separately.

## Evidence

Keep source snapshots, translation versions, review notes, approved file hashes, relevant logs and links locally. Follow the evidence manifest and coverage requirements in `QUALITY.md`. Publish only material safe to share and permitted by upstream licenses; do not expose credentials, local paths, private Home Assistant configuration, unrelated personal data or raw diagnostics.
