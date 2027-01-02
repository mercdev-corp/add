---
name: spec-start
description: "Start a new SDD iteration in a target child repository of a multi-repo project: fetch fresh origin release branch, create a prefixed branch, generate SDD artifacts inside the target repo, and record in_progress in the root repo plan branch."
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: multi-repo
  version: "1.0"
---

# spec-start (multi-repo)

Launch a new SDD iteration in a target child repository: fetch the release branch, create a prefixed working branch, generate SDD artifacts strictly inside `<target-repo>`, and mark progress in root `PLAN.md` on a `plan/...` branch (when linked to a plan).

## Inputs

- `<target-repo>` (from root `AGENTS.md` `## Repositories` table / `manifest.yml`), AND
- Task description (or kebab-case `<change-name>`) OR a step reference in `./ideas/<idea>/PLAN.md` (e.g., `004.1.a`).

## Steps

### 1. Load Configuration and Resolve Target Repo & Branch

1. Read root `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`, `ci_preset`, `ci_reusable_repo`, `versioning`) and `.agents/add/sdd.md`.
2. Read root `AGENTS.md` and `manifest.yml` (if present) to resolve `<target-repo>` (accepting documented aliases). If ambiguous, ask the user before proceeding.
3. Determine the canonical branch prefix: `breaking/`, `major/`, `feat/`, `fix/`, `hotfix/`, `chore/`, `refactor/`, `docs/`, or `test/` (use `breaking/` or `major/` for breaking changes so `semver` auto-tagging bumps major).
4. Form a kebab-case `<change-name>`.
5. Build `<branch-name>`:
   - With `plan-id`: `<prefix>/<plan-id>/<change-name>`
   - Without `plan-id`: `<prefix>/<change-name>`

### 2. Read Context and Audit Base Files in `<target-repo>`

1. Check for baseline files inside `<target-repo>`:
   - `<target-repo>/AGENTS.md`
   - `<target-repo>/README.md`
   - `<target-repo>/manifest.yml`
   - Build/automation entrypoint (e.g., `Makefile`, `package.json` scripts, `pyproject.toml`, etc., when runnable checks exist)
   - CI workflow (e.g., `<target-repo>/.github/workflows/ci.yml`, `.gitlab-ci.yml`, or `bitbucket-pipelines.yml` when `ci_preset` is not `none`) — check both whether it is missing **and** whether an existing file still contains `# TODO` placeholders or outdated commands for the stack/checks introduced by this iteration.
2. Read existing baseline files plus relevant `IDEA.md`, `DATA.md`, and `PLAN.md` from root `./ideas/`.
   - When working from `<plan-id>`: check `Depends on` in `PLAN.md`. If any dependency is not `done` or `skipped`, warn the user and confirm whether to proceed.
3. If any baseline file is missing, note the list and read [references/repo-bootstrap.md](./references/repo-bootstrap.md) (and [manifest.md](../release-cut/references/manifest.md) if `manifest.yml` is missing).

### 3. Update Release Branch and Create Branch in `<target-repo>`

Use `git -C <target-repo>` for all git commands:
1. Check cleanliness: `git -C <target-repo> status --porcelain`.
   - If uncommitted changes exist, stop and ask how to proceed.
2. Check whether remote `origin` exists (`git -C <target-repo> remote`):
   - **Local-only repository (no `origin` remote / `git_platform: local`)**: skip `fetch`/`push` and create the branch locally via `git -C <target-repo> checkout -b "<branch-name>"` (if `<branch-name>` already exists locally, switch to it).
   - **Remote `origin` exists**: run `git -C <target-repo> fetch origin`.
     - **Empty repository (no commits and no `origin/<release_branch>`)**: ensure local branch is named `<release_branch>`, create a minimal initial commit (e.g., `.gitignore`), push `origin <release_branch>`, then branch off it.
     - **Default remote branch differs from `release_branch`**: stop and confirm with the user before creating the branch.
     - Create and switch to `<branch-name>` from `origin/<release_branch>`:
       ```text
       git -C <target-repo> checkout --no-track -b "<branch-name>" "origin/<release_branch>"
       ```
       (If `<branch-name>` already exists locally, switch to it with `git -C <target-repo> checkout "<branch-name>"`.)

### 4. Initialize SDD and Generate Artifacts Inside `<target-repo>`

Follow sections 1–3 and 7 of `.agents/add/sdd.md`, strictly scoped to `<target-repo>`:
1. If SDD is not yet initialized in `<target-repo>`, run the adapter's initialization step inside `<target-repo>` (confirming interactive prompts with the user).
2. Create `<change-name>` and generate required artifacts in dependency order.
3. Write all SDD artifacts in `sdd_language` from root `ADD_config.yml` (keeping English technical terms and identifiers).
4. When linked to a `PLAN.md` step, record `Plan: ./ideas/<idea_dir>/PLAN.md` and `Plan-ID: <plan-id>` metadata per `.agents/add/sdd.md`.
5. If baseline files were missing (or an existing CI workflow has `# TODO` placeholders / outdated commands) in step 2:
   - Describe their concrete contents in the design/plan artifact (real stack, dependencies, real checks, CI parameters).
   - Add a **Repository Bootstrap** (or CI update) task block in the task list following [references/repo-bootstrap.md](./references/repo-bootstrap.md) (including `.gitignore` checks for fetched dependencies and secrets).
6. Include project verification checks (tests, lint, build, and dependency vulnerability audit if not enforced in CI) and `<target-repo>/README.md` updates (when public behavior, APIs, or commands change) in the task list.
7. Verify artifact readiness per section 4 of `.agents/add/sdd.md`.

### 5. Record Start in Root Repository (If Linked to `<plan-id>`)

Skip this step completely for ad-hoc changes without `<plan-id>`.
1. Verify root working tree is clean (`git status --porcelain`). If unrelated changes exist, stop and ask the user.
2. Check root `git remote`:
   - Switch to the existing `plan/<plan-id>` (default per step; use opt-in shared phase branch `plan/<num>-phase-<N>` only when explicitly coordinating tightly coupled parallel steps).
   - If creating a new branch: with `origin`, run `git fetch origin` then `git checkout --no-track -b "plan/<plan-id>" "origin/<release_branch>"`; without `origin` (local-only), run `git checkout -b "plan/<plan-id>"`.
3. In `./ideas/<idea_dir>/PLAN.md`:
   - Set step `Status` to `` `in_progress` ``.
   - If frontmatter `status` is `ready`, set it to `in_progress`.
4. Refresh `ideas/INDEX.md` directly following [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).
5. Commit (Conventional Commit, no `Co-Authored-By`, no AI mention, e.g., `chore(plan): start <plan-id> <change-name>`).
   - If `origin` is configured, push `git push -u origin HEAD` immediately so `in_progress` is visible remotely (native CI presets open `plan/*` PRs/MRs as **Draft** until `spec-finish` marks them ready; if opening manually without an auto-PR preset, create as Draft).
   - Do **not** merge the root `plan/...` PR before the target repo PR is merged.

### 6. Summary

Report:
- Target repo and branch name
- SDD init status (if run) and created spec/change path + artifacts
- Missing baseline files added to the plan (if any)
- Root `plan/...` branch and push status (if linked)
- Next step: run `/spec-apply <target-repo> <change-name>`.
