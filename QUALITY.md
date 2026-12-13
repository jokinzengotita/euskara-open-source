# Quality policy

## Linguistic acceptance

- Basque: Euskara batua, natural phrasing, appropriate terminology, concise labels, and consistent treatment of the user. Avoid literal translations that change the meaning of controls or statuses.
- Spanish: natural Spanish from Spain, informal second-person address when appropriate, infinitives for actions, third person for system descriptions, unless the upstream style differs.
- Preserve the original meaning and distinguish commands, labels, descriptions, errors, units and technical IDs. Resolve ambiguity with actual source context; flag uncertainties.
- The working glossary is a starting point, not an official dictionary. Consult authoritative resources when available and record actual consultations rather than invented references.
- Personal approval is required before publication; an independent AI review does not certify native-speaker status.

## Technical acceptance

- Source revision and catalog hashes recorded; no duplicate locale contribution.
- Exact key coverage (or upstream-supported partial coverage), valid JSON or relevant syntax, nonempty values, correct types and no duplicate keys.
- Placeholders, escape sequences, technical literals, paths, URLs, markup and formatting protected according to upstream rules.
- All required locale registration, build artifacts and documentation included. Existing languages and runtime behavior preserved.
- Applicable native tests and build checks run on baseline and candidate; no concealed failures or weakened assertions. Where a release changes an expected version, keep the remaining behavioral assertions intact.
- Final files match the validated candidate. Recheck upstream changes before publication.

## Reproducible evidence and format checks

For each candidate, record a machine-readable manifest (JSON or an equivalent upstream format):

- Repository, target branch, base commit, locale, source and candidate paths. Record SHA-256 of exact file bytes as lowercase hexadecimal, byte sizes, and Git blob IDs where applicable. Hashes refer to actual files, not reserialized or normalized text. Record approval of the exact candidate or affected wording; renewed approval is required after linguistic changes.
- Record each check with its scope, command, tool and dependency versions, relevant locale/time-zone/configuration, exit status, and a local log reference or checksum. Record baseline and candidate results separately. Cover every changed catalog, locale registry and required build artifact; mark inapplicable or unavailable tests explicitly with a reason. Do not invent a passing result or a test count.
- Parse catalogs using the upstream format and encoding (UTF-8 unless specified otherwise). Detect duplicate keys before a parser can discard them, and detect relevant normalization or case collisions under the actual lookup rules. Inspect Unicode normalization and invisible characters; do not silently normalize protected literals, source keys or already approved text.
- Check the actual message-format grammar (for example ICU plural/select branches where used), argument names/types, escaping, required fallback forms and locale-specific plural categories. Follow upstream-supported conventions rather than enforcing English plural categories on all languages. Preserve approved technical literals, paths, units and markup; `GLOSSARY.md` provides examples.
- When consulting linguistic references, record the actual resource, URL or edition, access date and relevant term/scope. Do not imply that a glossary entry is authoritative or externally verified without evidence.

## Evidence privacy and file boundaries

Use an explicit allowlist of files and paths. Reject unexpected paths, traversal and symlinks that would escape the authorized worktree. Check file types and sizes against the expected manifest and upstream limits; review generated artifacts rather than blindly including them. Do not publish raw local logs, tokens, credentials, private paths or unrelated configuration. Review evidence for secrets and personal data before sharing; retain only necessary sanitized excerpts publicly. A clean pattern scan is not proof that a file contains no secrets.

## Evidence labels

| Status | Meaning |
|---|---|
| PASS | The stated checks actually ran and passed. |
| Structural validation only | Catalog checks passed; no native suite was identified or executed. |
| BLOCKED | A required check failed or a prerequisite is missing. Do not publish until resolved. |
| Reserved | Upstream policy or overlap makes publication inappropriate. |
| Published | A PR exists; this is not acceptance. |
| Merged | GitHub confirms the PR was merged. |
| Closed without merge | The PR closed without acceptance; do not count it as merged. |

The report must distinguish local tests, CI, browser fixtures, isolated Home Assistant tests and real hardware tests. Never claim one as another. Approval by a maintainer is not proof of linguistic perfection or eligibility for a third-party program.
