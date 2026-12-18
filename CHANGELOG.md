# Changelog

All notable changes to this project are documented here.

## 0.3.1 — 2026-12-18

- Reject error objects on non-failed steps to keep trace records internally consistent.
- Validate error values and metadata types before appending records.
- Fix README project-history formatting.\n- Restore the complete canonical Apache-2.0 license text.

## 0.3.0 — 2026-12-18

- Added explicit `start_step()` and `finish_step()` lifecycle helpers.
- Detect duplicate active starts and unfinished steps.
- Added a deterministic, dependency-injected research-agent example.
- Added integration tests for successful tool execution and simulated tool failure.
- Added CI coverage for Python 3.10–3.13.
- Documented the prototype's verification boundaries and privacy limitations.

This is a source repository version; a GitHub Release and PyPI publication have not been created.
