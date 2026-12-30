# GitHub Actions CI Preset (Auto-PR, Auto-Merge, Auto-Tag)

Optional GitHub Actions workflows that automate:
- **Auto-PR** (`reusable-auto-pr.yml`): opens a PR automatically when you push a non-base branch and assigns the push actor as reviewer/assignee (branches matching `plan/*` open as **Draft** PRs until `spec-finish` marks them ready).
- **Auto-Merge** (`reusable-auto-merge.yml`): once all checks (excluding itself) pass and the PR has an `approved`/`automerge` label, an `APPROVED` review, or a valid `/approve` comment from an `OWNER`, `MEMBER`, or `COLLABORATOR` posted on or after the latest commit timestamp, merges the PR and deletes the branch.
- **Auto-Tag** (`reusable-auto-merge.yml` + fallback `reusable-auto-tag.yml`): creates a version tag on the release branch after merge (including manual merges in the GitHub UI).

## Installation Modes

### Single-Repo
Copy all four workflow files into the repository's `.github/workflows/` directory. Customize the `ci` job steps in `ci.yml`, set `base_branch` (and branch filter occurrences of `main` if `release_branch` differs), and set `versioning` (`semver`, `calver`, `branch`, or `none`).

### Multi-Repo
1. **Host repository (`ci_reusable_repo`, e.g., `<owner>/<project>-infra`)**: copy all four files into `.github/workflows/`.
   - For private organization repositories, enable **Settings -> Actions -> General -> Access -> Accessible from repositories in the organization** on the host repository.
2. **Other repositories (root and child repos)**: copy only `ci.yml` into `.github/workflows/` and replace `./.github/workflows/reusable-*.yml` with `<ci_reusable_repo>/.github/workflows/reusable-*.yml@<release_branch>` (where `ci_reusable_repo` is `owner/repo`).
   - Set `versioning: none` in the root planning repository.
   - Set `versioning` in each child repository according to its release strategy (`semver`, `calver`, `branch`, or `none`).

## Versioning Modes

| Mode | Behavior |
| :--- | :--- |
| `semver` | `vMAJOR.MINOR.PATCH` tags. `breaking/*` or `major/*` bumps major (`v1.0.0` initial); `feat*` bumps minor (`v0.1.0` initial); all other branches bump patch (`v0.0.1` initial). |
| `calver` | `vYY.M.N` tags (UTC year, month without leading zero, sequential counter starting at `1` each month). |
| `branch` | Extracts `<tag>` from `release/<tag>` or `test/<tag>` branch names (e.g., `release/v1.4.0` -> `v1.4.0`). Non-matching branches are skipped. |
| `none` | Disables automatic tagging. |

## Required Repository Settings

- **Settings -> Actions -> General -> Workflow permissions**: enable **Read and write permissions** and **Allow GitHub Actions to create and approve pull requests**.
- Keep the `ref:` expression on `actions/checkout` in `ci.yml` so `/approve` comments (`issue_comment`) check out the PR head commit rather than the base branch.
