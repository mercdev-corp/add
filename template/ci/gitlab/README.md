# GitLab CI Preset (Auto-MR, Manual Merge, Auto-Tag)

Native GitLab CI/CD templates that run entirely inside GitLab pipelines (no external webhook servers required):
- **Auto-MR** (`reusable-auto-mr.yml`): opens a merge request automatically when you push a non-base branch (with `remove_source_branch: true`). Branches matching `plan/*` are prefixed with `Draft: ` so they cannot be merged prematurely before `spec-finish` marks them ready. The `ci` job runs on MR pipelines and `release_branch` pushes so initial branch pushes do not run checks twice.
- **Manual Merge** (`reusable-auto-merge.yml`): adds a manual `approve_and_merge` job to MR pipelines (gated on `needs: [ci]`). Triggering it verifies the MR is open and not a draft, then merges it and removes the source branch.
- **Auto-Tag** (`reusable-auto-tag.yml`): creates a version tag on the release branch after merge (idempotent; works regardless of whether you merged via `approve_and_merge`, the GitLab quick action `/merge`, or the UI **Merge** / **Auto-merge** button).

> **Note on `/approve` comments**: GitLab CI has no native pipeline trigger for MR comments without an external webhook bot. Use the manual `approve_and_merge` job, GitLab's native `/merge` quick action, or the UI **Auto-merge** button instead.

## Installation Modes

### Single-Repo
Copy `.gitlab-ci.yml` and `.gitlab/ci/*.yml` into the repository root. Update the `ci` job script, `base_branch` (and `main` in `workflow.rules` if `release_branch` differs), and `versioning` (`semver`, `calver`, `branch`, or `none`).

### Multi-Repo
1. **Host repository (`ci_reusable_repo`, e.g., `<group>/<project>-infra`)**: copy `.gitlab-ci.yml` and `.gitlab/ci/*.yml`.
2. **Other repositories (root and child repos)**: copy only `.gitlab-ci.yml` and switch `include:` entries from `local:` to `project: '<ci_reusable_repo>'` with `ref: '<release_branch>'` (where `ci_reusable_repo` is `group/project`; supported on GitLab Free and paid tiers).
   - Set `versioning: none` in the root planning repository.
   - Set `versioning` in each child repository according to its release strategy.

## Required CI/CD Variable

Create a masked (and protected only if you restrict push pipelines accordingly) **Project or Group Access Token** stored as `GITLAB_TOKEN`:
- **`api`** scope — required by `auto_create_mr`, `approve_and_merge`, and `auto_tag` (MR lookup).
- **`write_repository`** scope — required by `auto_tag` to push version tags back to the repository.

## Versioning Modes

| Mode | Behavior |
| :--- | :--- |
| `semver` | `vMAJOR.MINOR.PATCH` tags. `breaking/*` or `major/*` bumps major (`v1.0.0` initial); `feat*` bumps minor (`v0.1.0` initial); all other branches bump patch (`v0.0.1` initial). |
| `calver` | `vYY.M.N` tags (UTC year, month without leading zero, sequential counter starting at `1` each month). |
| `branch` | Extracts `<tag>` from `release/<tag>` or `test/<tag>` branch names (e.g., `release/v1.4.0` -> `v1.4.0`). Non-matching branches are skipped. |
| `none` | Disables automatic tagging. |
