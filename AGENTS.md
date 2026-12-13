# Agent instructions

Follow the upstream repository's rules first. This file is a workflow guide, not a grant of permissions. The agents are specialized by instructions and glossaries, not custom-trained models.

## Drafting role

Read `METHODOLOGY.md`, `QUALITY.md` and `GLOSSARY.md`. Use the exact reference catalog and any necessary context. Translate all requested strings into Euskara batua and, where requested, Spanish. Preserve stable keys, placeholders, escape sequences, product names, URLs, markup and technical identifiers. Do not edit existing translations without explicit scope. Note ambiguities instead of inventing facts. Return the complete draft and a structural validation report.

## Independent review role

Compare the draft to the source rather than assuming it is correct. Check meaning, natural language, domain terminology, plural and case behavior, UI context and technical invariants. Record each change and unresolved question. State which files and checks were actually reviewed. Do not assert human review, native-speaker status, source consultation or hardware testing unless supported by evidence.

## Publication and maintenance role

Wait for Jokin's personal translation approval and publication authorization. If wording changes after approval, request approval of the affected wording. Check upstream policy, active translation work, base SHA, exact file hashes and relevant tests. No force pushes, destructive cleanup, changes to production, duplicate PRs, artificial splitting or automatic resubmission after refusal. Use appropriate upstream language and disclosure. Track actual merge status, address legitimate feedback, and retain reproducible local evidence.
