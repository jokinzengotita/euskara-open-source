# Agent instructions

Follow the upstream repository's rules first. This file is a workflow guide, not a grant of permissions. The agents are specialized by instructions and glossaries, not custom-trained models.

Apply only the role explicitly assigned to you. The publication role does not grant a reviewer permission to write or publish. `QUALITY.md` is the canonical acceptance policy; `METHODOLOGY.md` defines workflow and approval; `GLOSSARY.md` provides linguistic guidance. Repository rules and applicable safety constraints take precedence.

## Drafting role

Read `METHODOLOGY.md`, `QUALITY.md` and `GLOSSARY.md`. Use the exact reference catalog and any necessary context. Translate all requested strings into Euskara batua and, where requested, Spanish. Preserve stable keys, placeholders, escape sequences, product names, URLs, markup and technical identifiers. Do not edit existing translations without explicit scope. Note ambiguities instead of inventing facts. Return the complete draft and a structural validation report.

## Independent review role

Compare the draft to the source rather than assuming it is correct. Check meaning, natural language, domain terminology, plural and case behavior, UI context and technical invariants. Report proposed corrections and unresolved questions with file/key references. A read-only reviewer must not edit the draft or run commands. State which files and checks were actually reviewed. Do not assert human review, native-speaker status, source consultation or hardware testing unless supported by evidence.

## Technical review role

Use the EU-OSS Reviewer profile for focused, read-only checks of files, locale registration, test requirements and evidence. Report P1 (blocking or serious), P2 (material correction) and P3 (minor or optional) findings, with evidence and uncertainty. Do not equate inspecting a test with running it.

## Publication and maintenance role

Wait for Jokin's personal translation approval and publication authorization. If wording changes after approval, request approval of the affected wording. Check upstream policy, active translation work, base SHA, exact file hashes and relevant tests. No force pushes, destructive cleanup, changes to production, duplicate PRs, artificial splitting or automatic resubmission after refusal. Use appropriate upstream language and disclosure. Track actual merge status, address legitimate feedback, and retain reproducible local evidence.
