# Changelog

This log records changes relevant to users and maintainers. The historical functional MVP ran from source and provided collection, filtering, scoring, a terminal digest, and local tracking. As of the ENG-008 release review, no formal v0.1.0 tag or GitHub Release was found. The `0.1.0` project metadata identified the source baseline.

## [Unreleased]

## [0.2.0] - 2026-12-25

Engineering foundation for the personal CLI. This release makes installation reproducible, restores category-specific JustJoinIT results and removes candidate-specific defaults from profile generation and scoring.

### Compatibility and upgrade

- Use CPython 3.14.10 and uv 0.13.10. Follow the [installation guide](README.md#installation) in a separate checkout and run `uv sync --locked`. For runtime only, use `uv sync --locked --no-dev` and verify with `uv run --locked --no-dev python -m agent.track --help`.
- The CLI and SQLite schema are unchanged from the migrated baseline. No database migration or new provider credentials are required. JustJoinIT may return more listings, so review scoring batch limits before running the full pipeline.
- Preserve private files and the current database. Existing reviewed profiles can be retained. Back up the profile before regenerating it, then restore preferences and verify skills. Check `scoring.experience_years`, `primary_stack`, `target_roles` and `prompt_version` in your private configuration.
- For rollback, retain the previous checkout and locked environment. Follow [upgrade and rollback guidance](docs/RELEASING.md#upgrade-and-rollback) before reusing data.

### Known limitations

Previously scored listings can retain stale scores. Tracking by bare listing ID can confuse jobs across sources. Database file copies may omit pending SQLite WAL changes. Cloud scoring still sends redacted career information and processes untrusted listing text. Review the [privacy guidance](docs/SECURITY_AND_PRIVACY.md) and [open follow-ups](BACKLOG.md#next).

### Added

- Added a mocked two-run pipeline regression test and reproducible line and branch coverage reporting. (ENG-001)
- Added GitHub Actions validation for pushes and pull requests targeting the original `master` branch. (ENG-002)
- Added Ruff linting and formatting checks locally and in CI. (ENG-003)
- Added a feature-branch, pull request, and maintainer approval workflow with a PR template and a required `test` check on the original `master` branch. (ENG-004)
- Documented the approved product vision and strategic roadmap, current CLI architecture, and architectural decisions. The ADR for source-qualified listing identity remains proposed. (ENG-007A–C)
- Added the changelog and manual release, upgrade, and rollback procedure. (ENG-008)

### Changed

- Replaced the pip requirements files with uv-managed, locked runtime and development environments. Development and CI use a pinned Python 3.14 patch. (ENG-006)

### Fixed

- Restored CI for pushes and pull requests targeting `main` after migration. Updated development and release commands. (ENG-010)
- Fixed JustJoinIT returning the same ten offers across categories. Collection now requests up to 50 offers each for Data, Python and DevOps. (COL-003)
- Corrected the documentation for description deduplication and score reuse. A prompt version change alone leaves scored rows in place. (ENG-007B)
- Reconciled CLI, configuration, scoring, privacy, and project governance documentation with the implementation and approved decisions. (ENG-009)

### Security

- Enabled Dependabot alerts and documented repeatable secret and locked dependency checks. (SEC-F06)
- Replaced candidate-derived fixtures and examples with synthetic data. Historical exposure remains under review. (SEC-F01)
- Profile generation now leaves target preferences empty and derives skills from the resume. Review preferences before replacing an existing profile. Scoring no longer assumes experience, seniority or a technology stack. Review private overrides and update explicit prompt versions for the revised rubric (default `v1.2`). Previously scored rows retain their scores. (SEC-F02)
- Expanded ignore rules for local private files and SQLite sidecars and documented privacy boundaries and exposure response. (ENG-005)
- Extended scoring redaction to candidate rubric text, stopped sending malformed model responses back in corrective retries, and sanitized newly recorded scoring diagnostics. Security follow-ups remain open. (ENG-005)
