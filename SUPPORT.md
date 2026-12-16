# Supported Versions

This document defines Fast-CrewAI's version-support policy. The
[compatibility report](COMPATIBILITY.md) records a point-in-time test run; it does
not define the supported dependency range.

## Versioning before 1.0

Fast-CrewAI uses `MAJOR.MINOR.PATCH` versions and follows
[Semantic Versioning](https://semver.org/spec/v2.0.0.html), including its rules
for initial development:

- While the major version is `0`, the public API is not yet stable. A new minor
  release may add features or make backward-incompatible API and behavior changes.
- Patch releases are intended for backward-compatible bug fixes and security fixes.
- Every user-facing change, breaking change, and deprecation is recorded in the
  [changelog](CHANGELOG.md). Review the changelog before upgrading between 0.x
  minor releases.

## CrewAI and Python support

| Fast-CrewAI minor | Supported CrewAI range | Supported CPython versions |
|-------------------|------------------------|----------------------------|
| 0.1.x (0.1.5 and later) | `>=0.5.0,<1.10.0` | 3.11, 3.12, 3.13 |

Use the latest patch release within the selected minor release. CrewAI 1.10
replaced the memory and storage APIs targeted by the shim, so CrewAI 1.10 and
later are not supported yet. The upper bound will be raised only after the new
APIs are supported and compatibility tests pass. The last recorded passing
compatibility run used CrewAI 1.7.2; support does not mean that every dependency
combination has been tested in CI.

Releases 0.1.0-0.1.4 had historical package metadata allowing Python 3.9-3.13 and
did not declare a CrewAI dependency. The published 0.1.5 metadata declared an
open-ended `crewai>=0.5.0` dependency. Those historical metadata choices do not
expand the supported range. When installing an existing release, explicitly pin
`crewai>=0.5.0,<1.10.0`. The package metadata in the next release enforces the
same range.

### Python end-of-life policy

Python support removal follows the
[upstream CPython end-of-life schedule](https://devguide.python.org/versions/).
After a supported CPython version reaches end of life, Fast-CrewAI may remove
support in the next minor release and records that removal in the changelog. New
CPython versions are added to the support matrix after CI validation. The Python
classifiers in `pyproject.toml` list supported interpreters, while
`requires-python` sets the installation floor.

Fast-CrewAI 0.1.5 removed Python 3.9 and 3.10 in a patch release before this
policy was introduced. The minor-release requirement applies to future removals.

## Deprecation notices

- A deprecated public API is marked in its documentation and announced in the
  changelog, with a replacement or migration path where one exists.
- The API remains available for at least **90 calendar days** after the first
  release containing its deprecation notice.
- Removal occurs in a minor release, not a patch release, after that notice period.
- An urgent security fix or an unavoidable upstream CrewAI compatibility change
  may require a shorter period. Such an exception and its rationale are called
  out explicitly in the changelog.

## Updating this policy

A change to a supported CrewAI or Python range must update this page, the
corresponding constraint or classifiers in `pyproject.toml`, and `CHANGELOG.md`
in the same pull request.

## Getting help

Use [GitHub Issues](https://github.com/neul-labs/fast-crewai/issues) for
compatibility bugs and [GitHub Discussions](https://github.com/neul-labs/fast-crewai/discussions)
for upgrade questions. Do not report security vulnerabilities in public issues;
follow [SECURITY.md](SECURITY.md) instead.
