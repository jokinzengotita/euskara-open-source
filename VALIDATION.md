# Local JSON catalog validation

This standalone Python 3.10+ tool compares explicitly selected JSON locale catalogs. It is an initial implementation of the structural checks in QUALITY.md, not the entire acceptance policy. It never writes to the catalog, calls an AI service or publishes anything. Run only on an authorized, stable local worktree; do not run against files being modified concurrently.

## Usage

From the EU-OSS repository, point to a separate upstream candidate worktree:

```sh
python3 scripts/validate_catalogs.py \
  --root /path/to/candidate-worktree --locale eu \
  --pair custom_components/example/translations/en.json custom_components/example/translations/eu.json \
  --base FULL_UPSTREAM_COMMIT_SHA > /path/to/local-evidence.json
```

Replace the example paths and base with real values. Repeat `--pair SOURCE CANDIDATE` for multiple catalogs of the same locale. Run separately for each locale. `--base` checks the exact source bytes against that commit in the given Git worktree. Without it, the source pin is explicitly unverified. Only enable `--allow-partial` if upstream permits incomplete catalogs, and `--case-insensitive-keys` if the upstream lookup uses case-insensitive keys. Missing keys are recorded even when partial coverage is permitted. Files must be relative to the worktree root; symlinks are rejected, and catalogs are limited to 16 MiB each and 100 levels of nesting.

## Results

| Exit | Result | Meaning |
|---|---|---|
| 0 | STRUCTURAL_PASS | Implemented structural comparisons passed; not approval or a native test result. |
| 1 | BLOCKED | Invalid input, mismatched structure or protected token mismatch. Resolve before publication. |
| 2 | REVIEW_REQUIRED | Potential formatting/Unicode issue or unsupported grammar. Investigate with the appropriate upstream tool; not a pass. |

JSON reports contain relative paths, JSON pointers, issue codes, SHA-256, Git SHA-1 blob IDs calculated from exact bytes, file sizes, tool version and Python version. No translation values are printed. Paths and keys can still be sensitive: keep reports local unless explicitly reviewed for safe sharing. Reports are one part of the evidence manifest, not proof of personal approval, upstream policy, test coverage or source provenance when no base is verified.

## Scope and limitations

Checks duplicate keys, strict UTF-8/JSON, structure, types, nonempty translations, key coverage, simple named/indexed brace placeholders, simple Mustache placeholders, common printf tokens, HA key references, URLs, inline code, Markdown link targets, common formatting markers, HTML tag differences, whitespace, Unicode NFC and invisible characters. Token patterns are conservative heuristics; literal percent signs, braces, translated HTML attributes and punctuation near URLs may require manual interpretation. ICU messages, template expressions, complex printf grammars, nested Markdown, YAML, PO, XML, Qt TS and OBS INI require format-specific validators. No general command/path/unit preservation, secret scanning, registry checks, comparison against existing locale edits, build checks, native tests, hardware checks or linguistic review is performed. No automatic exception suppression or normalization is implemented. Resolve false positives using documented upstream-specific evidence rather than weakening checks globally.

Use the exact upstream baseline and candidate tests in addition to this tool, and retain Jokin's review and approval. Re-run after any candidate changes.

## Test the validator itself

```sh
python3 -B -m unittest discover -s scripts -p 'test_validate_catalogs.py' -v
```

The dedicated read-only GitHub Actions workflow runs synthetic unit tests when validator code changes. These tests are not evidence that external translations or upstream native tests pass.
