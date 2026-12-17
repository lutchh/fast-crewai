# Changelog

All notable changes to Fast-CrewAI are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
See the [supported-versions policy](SUPPORT.md) for the meaning of releases before
1.0 and the deprecation notice period.

## [Unreleased]

### Added

- Add this changelog and a supported-versions policy covering 0.x versioning,
  CrewAI and Python support, and deprecation notices ([#32](https://github.com/neul-labs/fast-crewai/issues/32)).
- Add an expanded MkDocs documentation site, contribution and security guides,
  a PyPI badge, and automated GitHub Release creation for tag pushes.
- Add `is_rust_available()` to report whether the native Rust extension is
  active and stop silently skipping Rust-path tests ([#18](https://github.com/neul-labs/fast-crewai/pull/18)).
- Add Hypothesis property-based parity tests for Rust and Python memory search,
  memory listing, message serialization, and serializer output
  ([#26](https://github.com/neul-labs/fast-crewai/pull/26)).

### Changed

- Standardize Neul Labs project metadata, documentation links, and navigation.
- Clarify the README's CrewAI compatibility and performance claims.
- Run macOS test jobs on pushes and manual workflow dispatches rather than pull requests.

### Fixed

- Treat SQL `LIKE` wildcards literally in Python memory search ([#13](https://github.com/neul-labs/fast-crewai/pull/13)).
- Return memory IDs as integers on the Rust path as well as the Python path ([#15](https://github.com/neul-labs/fast-crewai/pull/15)).
- Quote search terms before passing them to FTS5 `MATCH`, so punctuation and
  operator-like words do not cause syntax errors or change query meaning
  ([#16](https://github.com/neul-labs/fast-crewai/pull/16)).
- Report a missing task dependency by name instead of as a circular dependency
  in `get_execution_order()` ([#22](https://github.com/neul-labs/fast-crewai/pull/22)).
- Match whole tokens for simple-word queries in Python memory search, aligning
  it with the Rust FTS5 path ([#28](https://github.com/neul-labs/fast-crewai/pull/28)).
- Fold diacritics in simple-word Python memory searches to match FTS5
  `unicode61` behavior ([#29](https://github.com/neul-labs/fast-crewai/pull/29)).
- Restrict CrewAI to `>=0.5.0,<1.10.0` so installation does not select a release
  whose memory APIs the shim does not support ([#2](https://github.com/neul-labs/fast-crewai/issues/2)).

## [0.1.5] - 2026-05-06

### Added

- Add the MkDocs documentation site with installation, usage, API, and contributor guides.
- Declare CrewAI as an explicit runtime dependency.
- Add bounded tool caches, expired-entry cleanup, and additional input validation.

### Changed

- Update GitHub Actions for Node.js 24 compatibility and migrate development
  dependencies to `dependency-groups.dev`.
- Target Python 3.11 with Black and improve shim logging and thread safety.
- Make the compatibility workflow non-blocking while its reliability is addressed.

### Fixed

- Shut down Tokio runtimes when task executors are dropped to prevent worker-thread leaks.
- Fix lint errors and duplicate-tag handling in the publish workflow.

### Removed

- Drop Python 3.9 and 3.10 support; Python 3.11 is now the minimum version.

### Security

- Upgrade PyO3 from 0.23.5 to 0.24.2 to address the `PyString::from_object` buffer overflow.
- Upgrade `rusqlite` to 0.39.0 and `r2d2_sqlite` to 0.33.0 to address the
  high-severity `libsqlite3-sys` array-index validation vulnerability.

## [0.1.4] - 2025-12-10

### Fixed

- Use an explicit Python interpreter in the package publishing workflow.
- Refresh the recorded CrewAI compatibility results.

## [0.1.3] - 2025-12-10

### Fixed

- Fix macOS package publishing and update the compatibility report.

## [0.1.2] - 2025-12-10

### Changed

- Update the package publishing workflow.

## [0.1.1] - 2025-12-10

### Changed

- Reissue the initial release; this tag points to the same source revision as 0.1.0.

## [0.1.0] - 2025-12-10

### Added

- Add Rust-backed memory storage, SQLite FTS5 search, tool-result caching,
  concurrent task scheduling, and message serialization, with Python fallbacks.
- Add the CrewAI acceleration shim, integration and compatibility tests,
  benchmarks, CI workflows, and initial documentation.

[Unreleased]: https://github.com/neul-labs/fast-crewai/compare/v0.1.5...HEAD
[0.1.5]: https://github.com/neul-labs/fast-crewai/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/neul-labs/fast-crewai/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/neul-labs/fast-crewai/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/neul-labs/fast-crewai/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/neul-labs/fast-crewai/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/neul-labs/fast-crewai/releases/tag/v0.1.0
