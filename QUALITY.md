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
