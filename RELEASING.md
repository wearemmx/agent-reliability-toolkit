# Release process

This repository uses GitHub Actions and PyPI Trusted Publishing. Do not store a long-lived PyPI API token in GitHub secrets.

## One-time PyPI setup

1. Sign in to the PyPI account that will own this package.
2. Open https://pypi.org/manage/account/publishing/.
3. Add a pending publisher with:
   - PyPI project name: `agent-reliability-toolkit`
   - Owner: `wearemmx`
   - Repository name: `agent-reliability-toolkit`
   - Workflow filename: `release.yml`
   - Environment name: `pypi`
4. Confirm that the project name is available or already owned by the intended PyPI account. A pending publisher does not reserve a name against another account's existing project.

## Release checklist

1. Confirm the version in `pyproject.toml`, README, CITATION.cff, and CHANGELOG.md matches the intended release.
2. Confirm the exact commit has a green `tests` workflow on Python 3.10–3.13.
3. Confirm the release commit builds a wheel and source distribution and both pass `twine check --strict`.
4. Create a Git tag named `vX.Y.Z` pointing to the validated commit.
5. Create and publish a GitHub Release for that tag. Publishing the release triggers `.github/workflows/release.yml`.
6. Confirm the build job and PyPI publish job succeed.
7. Verify the project page, uploaded files, version, and PyPI provenance before announcing availability.

## Safety

- The release workflow runs only for a published GitHub Release.
- The build job has read-only repository permissions.
- Only the publish job receives the OIDC `id-token: write` permission.
- The publish job runs in the `pypi` GitHub Environment. Configure required reviewers there if desired.
- Never publish a version that has already been uploaded; PyPI releases are immutable.
- Do not describe a package as published until the PyPI project page and files are independently verified.
