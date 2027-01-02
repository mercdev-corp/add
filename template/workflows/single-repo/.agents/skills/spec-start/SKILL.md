---
name: spec-start
description: "Start a new SDD iteration in a single-repo project: verify branch and dependencies, initialize and generate SDD artifacts in the configured language, and mark the PLAN.md step in_progress."
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: single-repo
  version: "1.0"
---

# spec-start (single-repo)

Start a new SDD iteration: ensure you are on a valid working branch, generate SDD artifacts via `.agents/add/sdd.md`, and mark progress in `PLAN.md` and `ideas/INDEX.md` (when linked to a plan).

## Inputs

- A reference to a step in `./ideas/<idea>/PLAN.md` (e.g., `001.1.a`) and optional kebab-case `<change-name>`, OR
- An ad-hoc task description / `<change-name>` without a `PLAN.md` step.

If inputs are missing or ambiguous, ask clarifying questions before creating a branch or artifacts.

## Steps

### 1. Load Configuration and Context

1. Read `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`, `ci_preset`) and `.agents/add/sdd.md`.
2. Read `AGENTS.md` and `README.md` (if present).
   - When `ci_preset` is not `none`, inspect the CI workflow file (e.g., `.github/workflows/ci.yml`, `.gitlab-ci.yml`, or `bitbucket-pipelines.yml`) to check whether it is missing, still contains `# TODO` placeholder steps (e.g., from empty-repo setup), or needs updates for the stack or checks introduced by this iteration.
3. If working from a `PLAN.md` step:
   - Read `IDEA.md`, optional `DATA.md`, and `PLAN.md`.
   - Verify every ID listed in `Depends on` has status `done` or `skipped`. If any dependency is unfinished, warn the user and ask whether to proceed anyway.
4. Determine the canonical branch prefix (`breaking/`, `major/`, `feat/`, `fix/`, `hotfix/`, `chore/`, `refactor/`, `docs/`, `test/` — use `breaking/` or `major/` for breaking changes so `semver` auto-tagging bumps major) and a kebab-case `<change-name>`.

### 2. Ensure Working Branch

1. Check git status and current branch:
   - `git rev-parse --abbrev-ref HEAD`
   - `git status --porcelain`
2. If you are **already on a non-release branch** that matches this idea or step (for example, created earlier by `idea-refine`), stay on that branch.
3. If you are on `release_branch`:
   - If unrelated uncommitted changes exist, stop and ask how to proceed (stash or commit separately).
   - Determine the branch name:
     - With `plan-id`: `<prefix>/<plan-id>/<change-name>`
     - Without `plan-id`: `<prefix>/<change-name>`
   - Check whether remote `origin` exists (`git remote`):
     - **Brand-new empty repository (no commits yet)**: ensure the initial branch is named `<release_branch>`, inform the user, create an initial commit and push `origin/<release_branch>` (if remote exists), then branch off it.
     - **Remote `origin` exists with `origin/<release_branch>`**: run `git fetch origin` and create the branch via `git checkout --no-track -b "<branch-name>" "origin/<release_branch>"`.
     - **Local-only repository**: create the branch via `git checkout -b "<branch-name>"`.
   - If the target branch already exists locally, ask or switch to it with `git checkout "<branch-name>"`.

### 3. Initialize SDD and Generate Artifacts

Follow sections 1–3 and 7 of `.agents/add/sdd.md`:
1. If SDD is not yet initialized in this repository, run the adapter's initialization step (confirming interactive prompts with the user).
2. Propose/create the change `<change-name>` and generate all required artifacts in dependency order.
3. Write every artifact in `sdd_language` from `ADD_config.yml` (keeping English technical terms and identifiers).
4. When linked to a `PLAN.md` step, include `Plan: ./ideas/<idea_dir>/PLAN.md` and `Plan-ID: <plan-id>` metadata as specified in `.agents/add/sdd.md`.
5. Include test/lint/build verification tasks, dependency vulnerability verification tasks (when applicable and not already enforced in CI), `README.md` updates (when public behavior, APIs, or commands change), and CI workflow setup/updates (if Step 1 found a missing, placeholder `# TODO`, or outdated CI workflow) in the task checklist.
6. Confirm artifact readiness per section 4 of `.agents/add/sdd.md`.

### 4. Update `PLAN.md` and `ideas/INDEX.md` (If Linked to a Plan)

Skip this step for ad-hoc changes without a `PLAN.md` step.
1. In `./ideas/<idea_dir>/PLAN.md`:
   - Set the selected step's `Status` to `` `in_progress` ``.
   - If frontmatter `status` is `ready`, update it to `in_progress`.
2. Refresh `ideas/INDEX.md` directly following [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).

### 5. Summary

Report:
- Working branch name
- SDD initialization status (if performed)
- Created change path and list of artifacts
- CI workflow updates planned (if any)
- `PLAN.md` / `ideas/INDEX.md` update status (if linked)
- Next step: run `/spec-apply <change-name>`.
