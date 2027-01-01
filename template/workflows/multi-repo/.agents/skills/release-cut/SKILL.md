---
name: release-cut
description: Coordinate a multi-repo release: verify target repo tags and manifest.yml compatibility, check PLAN.md readiness, prepare release/E2E branches, run release gates, or execute hotfix/rollback.
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: multi-repo
  version: "1.0"
---

# release-cut (multi-repo)

Coordinate multi-repo releases, version tags, and cross-repository dependency manifests (`manifest.yml`).

Reference:
- Schema and examples for `manifest.yml`: [references/manifest.md](./references/manifest.md)

## Inputs

Which release is being cut (affected services/repos, related idea or phase, whether E2E tests need updates, or a `hotfix` / `rollback` request).

## Versioning Policy

Resolve the effective `versioning` strategy per repository in this order:
1. Repository's own `manifest.yml` `versioning` field (if set).
2. Matching entry's `versioning` field in root `manifest.yml` (if set).
3. Root `ADD_config.yml` `versioning` (the root planning repository itself defaults to `none`).

Supported modes:
- `semver`: `vMAJOR.MINOR.PATCH` tags.
- `calver`: `vYY.M.N` tags (UTC year, month without leading zero, sequential release counter).
- `branch`: tag extracted from `release/<tag>` or `test/<tag>` branch name.
- `manual`: ask the user for the exact release version/tag string.
- `none`: no git tags created; track release strictly by `commit` SHA pins in `manifest.yml`.

## Standard Release Steps

### 1. Pre-Flight Checks (Repos, Dependencies, and Plan Readiness)

1. Read root `ADD_config.yml` (`release_branch`, `git_platform`, `versioning`, `ci_preset`), root `AGENTS.md` (`## Repositories`), and root `manifest.yml`.
2. Confirm repository roles: shared contract/library repos -> service/client repos -> infra/release repo (+ optional E2E test repo).
3. Verify all intended changes in upstream repos are merged into `release_branch` and have the expected tags (if effective `versioning` != `none` and remote `origin` exists):
   ```text
   git -C <repo> fetch --tags origin <release_branch>
   git -C <repo> tag --sort=-v:refname
   ```
   *(If `git_platform` is `local` or no `origin` remote exists, skip `fetch`/`push` steps and inspect local refs/tags.)*
4. **Dependency / contract compatibility check**:
   - Inspect `manifest.yml` at the chosen tags/commits of dependent repos:
     ```text
     git -C <repo> show <ref>:manifest.yml
     ```
   - Verify shared contract/library versions match or are compatible across services. If mismatched, **stop** and coordinate rebuilding the lagging service before cutting the release.
5. **Plan readiness check (if releasing an idea or phase)**:
   - Inspect `./ideas/<idea>/PLAN.md` on root `release_branch` (update local ref if needed).
   - Confirm every step in the target phase or idea is `done` or `skipped` (with `Reason`), and root `plan/...` PRs are merged. If not, **stop** and confirm with the user.

### 2. Create Release Branch in the Infra / Release Repo

1. Determine the next release identifier `<release-tag>` per `<infra-repo>`'s effective `versioning`.
2. Ensure `<infra-repo>` is clean, then create `release/<release-tag>`:
   - With remote `origin`: run `git -C <infra-repo> fetch origin` and `git -C <infra-repo> checkout --no-track -b "release/<release-tag>" "origin/<release_branch>"`.
   - Local-only (no `origin`): `git -C <infra-repo> checkout -b "release/<release-tag>"`.
3. Update `<infra-repo>/manifest.yml` per [references/manifest.md](./references/manifest.md):
   - Pin target versions (`tag`, or `commit` SHA when `versioning: none`) for every service/dependency.
   - Add newly introduced services and remove retired ones.
   - Choose E2E strategy:
     - **No E2E updates needed**: use `<tests-repo>` on `<release_branch>`.
     - **E2E updates needed**: configure the release manifest to point to `test/<release-tag>`, push `release/<release-tag>` first so the branch exists, **immediately execute step 3** to create and push `test/<release-tag>`, and then wait for / re-trigger E2E/CI gates.
4. Run local validation checks in `<infra-repo>` and confirm `<infra-repo>/README.md` is up to date.
5. Commit (Conventional Commit, no `Co-Authored-By`, no AI mention) and push (`git -C <infra-repo> push -u origin HEAD`, if `origin` exists).
6. If E2E updates are needed, complete step 3 now before gating. Then open/wait for the release PR and ensure E2E/CI gates run against the **latest commit SHA** of `<infra-repo>` (use `gh`/`glab` when matching `git_platform`; for Bitbucket or missing CLI, provide manual UI check instructions).

### 3. Optional: Update E2E Tests in `<tests-repo>`

Run only when the release requires new or updated E2E tests (immediately after pushing `release/<release-tag>` so the branch already exists):
1. Ensure `<tests-repo>` is clean, fetch `origin <release_branch>` (if `origin` exists), and create `test/<release-tag>`.
2. Pin `branch: release/<release-tag>` for `<infra-repo>` in `<tests-repo>/manifest.yml`.
3. Add/update E2E tests, run them locally, update `README.md` if needed, commit, and push (if `origin` exists).
4. Verify the PR's E2E pipeline passes against `release/<release-tag>` (then re-run/verify the gate on `<infra-repo>`).

### 4. Handling E2E Failures

If E2E detects a defect in a service:
1. Fix the defect in that service repo on a `fix/...` branch -> merge PR -> obtain new tag/commit.
2. Update the pinned version in `<infra-repo>/manifest.yml` on `release/<release-tag>`, push, and re-run E2E on the new commit SHA.

### 5. Approval, Merge, and Deployment

Once all CI and E2E gates are green:
1. If an E2E PR was opened in `<tests-repo>`, ask the user to approve/merge it first.
2. Ask the user to approve/merge the `<infra-repo>` release PR -> tag (per `versioning`) -> deploy per the project's CD pipeline.

## Hotfix and Rollback

### Rollback
1. Create a rollback branch in `<infra-repo>`:
   - If `<infra-repo>` uses `versioning: branch`, create a new `release/<next-tag>` branch (e.g., `release/v1.0.1`) so auto-tagging triggers on merge (`branch` mode only matches `release/*` and `test/*`).
   - Otherwise, create `hotfix/rollback-<release-tag>` (or the next release branch).
   - Revert `manifest.yml` to the previous known-good pinned versions, pass smoke/E2E checks, and merge via PR.
2. **Database caveat**: code rollbacks are safe only when DB migrations are backward-compatible (use expand-and-contract: never drop active columns/tables in the same release that removes their usage).

### Hotfix
1. In the affected service repo, branch `hotfix/<short-name>` from `<release_branch>` (or the deployed tag if `<release_branch>` has diverged).
2. Fix the defect + add a regression test -> `/spec-finish` / merge PR -> obtain the new version tag/commit.
3. Cut the next release in `<infra-repo>` following steps 2–5.
