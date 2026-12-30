# Bitbucket Pipelines Preset (Auto-PR, Manual Merge, Auto-Tag)

Native Bitbucket Pipelines configuration that runs entirely inside Bitbucket Pipelines (no external webhook servers required):
- **Auto-Create PR** (`branches.'**'`): opens a pull request automatically when you push a non-base branch (with `close_source_branch: true`). Branches matching `plan/*` are prefixed with `[DRAFT] ` until `spec-finish` prepares them for merge.
- **Manual Merge** (`pull-requests.'**'`): runs checks, then exposes a manual `Approve & Merge PR` step. Running it verifies the PR is `OPEN`, targets `BASE_BRANCH`, and is not Draft (`draft: true` or `[DRAFT]` title prefix), then merges it with the configured strategy and closes the source branch.
- **Auto-Tag on Merge** (`branches.main`): creates a version tag on the release branch after checks pass (idempotent; works whether merged via `Approve & Merge PR` or the Bitbucket UI **Merge** button).

> **Note on `/approve` comments**: Bitbucket Pipelines has no native trigger for PR comments without an external webhook service. Use the manual `Approve & Merge PR` step (after green checks) or the Bitbucket UI **Merge** button with branch merge checks enabled.

## Installation Modes

### Single-Repo
Copy `bitbucket-pipelines.yml` into the repository root. Replace the placeholder `Test & Validate` commands, replace `main` under `branches:` if `release_branch` differs, and configure repository variables below.

### Multi-Repo
- **Bitbucket Free / Standard**: copy `bitbucket-pipelines.yml` into each repository (`VERSIONING=none` in the root planning repository; set `VERSIONING` per child repository).
- **Bitbucket Premium**: you may optionally share pipeline definitions across workspace repositories using `export: true` in the host repository and `import:` in consuming repositories.

## Required & Optional Variables

Configure these under **Repository settings -> Pipelines -> Repository variables** (or Workspace variables):

| Variable | Required | Description |
| :--- | :--- | :--- |
| `BITBUCKET_TOKEN` | Yes (secured) | Repository or Workspace Access Token with `pullrequest:write` and `repository:write` scopes. |
| `BASE_BRANCH` | No | Target branch for auto-PRs (default: `main`). |
| `VERSIONING` | No | Tagging mode: `semver` (default), `calver`, `branch`, or `none`. |
| `MERGE_STRATEGY` | No | Merge strategy for manual merge step: `squash` (default), `merge_commit`, or `fast_forward`. |

## Versioning Modes

| Mode | Behavior |
| :--- | :--- |
| `semver` | `vMAJOR.MINOR.PATCH` tags. `breaking/*` or `major/*` bumps major (`v1.0.0` initial); `feat*` bumps minor (`v0.1.0` initial); all other branches bump patch (`v0.0.1` initial). |
| `calver` | `vYY.M.N` tags (UTC year, month without leading zero, sequential counter starting at `1` each month). |
| `branch` | Extracts `<tag>` from `release/<tag>` or `test/<tag>` branch names (e.g., `release/v1.4.0` -> `v1.4.0`). Non-matching branches are skipped. |
| `none` | Disables automatic tagging. |
