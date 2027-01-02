---
name: spec-finish
description: Verify completed SDD tasks in a multi-repo child repository, run checks, verify README and secret hygiene, finalize the SDD change, commit and push, watch PR/CI checks, and update PLAN.md/ideas/INDEX.md on the root plan branch.
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: multi-repo
  version: "1.0"
---

# spec-finish (multi-repo)

Complete an SDD iteration in a target child repository: verify tasks and checks, finalize the SDD change, commit and push, monitor PR/CI, and update `PLAN.md` and `ideas/INDEX.md` on the root repository's `plan/...` branch (when linked to a plan).

## Inputs

Optional `<target-repo>` and `<change-name>`.
If omitted, scan locally cloned child repositories (from root `AGENTS.md` / `manifest.yml`) for active (or pending-finalization, for in-place SDD tools like `spec-kit`, `kiro`, `tessl`) SDD changes via `.agents/add/sdd.md`. Ask the user to choose if multiple exist.

## Steps

### 1. Verify Branch and Task Completion

1. Read root `ADD_config.yml` (`release_branch`, `git_platform`, `ci_preset`, `versioning`, `sdd_framework`) and `.agents/add/sdd.md`.
2. Check branch in `<target-repo>` (`git -C <target-repo> rev-parse --abbrev-ref HEAD`).
   - **CRITICAL**: if on `release_branch`, STOP and warn the user.
3. Verify `<change-name>` has NO remaining unchecked tasks (`- [ ]`) per section 4 of `.agents/add/sdd.md`.
   - **CRITICAL**: if any task is incomplete, STOP, list remaining tasks, and do NOT finalize, commit, or push.

### 2. Run Verification Checks

1. Inspect `<target-repo>/AGENTS.md` and project build/test configs to identify all required checks (tests, lint, typecheck, build, contract validation, and dependency vulnerability audit unless already enforced by CI/CD).
2. Run all required checks inside `<target-repo>`.
3. **CRITICAL**: if any check fails, STOP, report errors, and do NOT finalize, commit, or push.

### 3. Verify `README.md`, Bootstrap Files, and Hygiene

1. Inspect changed files: `git -C <target-repo> status --porcelain` and `git -C <target-repo> diff --stat origin/<release_branch>...HEAD`.
2. Confirm `<target-repo>/README.md` reflects any changes to public behavior, APIs, structure, or commands. Update or confirm with the user if outdated.
3. When `ci_preset` is not `none`, verify the CI workflow file inside `<target-repo>` (e.g., `.github/workflows/ci.yml`, `.gitlab-ci.yml`, or `bitbucket-pipelines.yml`) exists, has no remaining `# TODO` placeholder steps if runnable checks now exist, and stays in sync with any test/lint/build/dependency-audit commands added or changed in this iteration.
4. If the change included `repo-bootstrap` files, verify they contain real project data (no empty stubs or TODO placeholders) and commands work.
5. Check for accidental secrets (`.env*` with real credentials, tokens, private keys), local dumps/backups, or fetched dependencies not excluded by `.gitignore`. Also confirm no `../<sibling-repo>` references were introduced. If any issue is found, **STOP** and warn the user.

### 4. Finalize / Archive SDD Change

Follow section 6 ("Finalize / Archive Change") of `.agents/add/sdd.md` inside `<target-repo>`. Record the resulting relative archive/spec path.

### 5. Commit and Push Target Repository

1. Review `git -C <target-repo> status --porcelain` and stage only change-related files (`git -C <target-repo> add <paths...>`). If unrelated untracked or modified files exist, **stop** and ask the user whether to include or leave them out.
2. Write a Conventional Commit message reflecting the actual change (`feat`, `fix`, `refactor`, `chore`, `docs`, `test`), imperative mood:
   - **No** `Co-Authored-By` trailers.
   - **No** mention of AI tools.
3. Commit the changes. If remote `origin` is configured (`git -C <target-repo> remote`), push (`git -C <target-repo> push -u origin HEAD`); otherwise (local-only / `git_platform: local`), skip push and note it in the summary.

### 6. Check PR and CI in Target Repository

Based on `git_platform` and `ci_preset` in root `ADD_config.yml`:
- **`github` with `gh` CLI available**:
  - If `ci_preset` is `github-auto-pr-merge-tag`: poll `gh pr list --head "<branch>" --state open --json number,url,title` (inside `<target-repo>`) for up to ~45 seconds until the auto-PR appears, then watch checks (`gh pr checks "<branch>" --watch`). On failure, fetch logs via `gh run view --log-failed`.
  - Otherwise: check if an open PR exists; if not, offer `gh pr create` or report the branch link; if open, watch checks.
- **`gitlab` with `glab` CLI available**:
  - If `ci_preset` is `gitlab-auto-mr-merge-tag`: wait briefly for the auto-MR if needed, check pipeline status, and remind the user to trigger the manual `approve_and_merge` job, use `/merge`, or merge in the GitLab UI.
  - Otherwise: equivalent MR and pipeline check.
- **`bitbucket`**:
  - If `ci_preset` is `bitbucket-auto-pr-merge-tag`: note that Bitbucket Pipelines will auto-create the PR and expose the manual `Approve & Merge PR` step after checks pass.
  - Otherwise: skip automated PR checks and note manual steps.
- **`local` / `other` (or CLI unavailable)**: skip automated PR checks and note manual steps.

Record the target PR URL (if available) for step 7.

### 7. Update `PLAN.md` and `ideas/INDEX.md` in Root Repo (If Linked to a Plan)

1. Detect plan link from `Plan` / `Plan-ID` metadata in the finalized/archived spec inside `<target-repo>` (or `<plan-id>` in the branch name). Skip if ad-hoc.
2. Verify root working tree is clean (`git status --porcelain`). If unrelated changes exist, **stop** and ask the user.
3. Switch to the existing `plan/<plan-id>` (or opt-in shared phase branch `plan/<num>-phase-<N>`):
   - If remote `origin` exists: run `git fetch origin`. When updating an existing `plan/...` branch and `origin/<release_branch>` has moved ahead, rebase onto `origin/<release_branch>` (if conflicts occur, **stop** and ask the user). When creating a new branch, run `git checkout --no-track -b "plan/<plan-id>" "origin/<release_branch>"`.
   - If local-only (no `origin` remote): switch to the existing branch or create it locally via `git checkout -b "plan/<plan-id>"`.
4. Update `./ideas/<idea_dir>/PLAN.md`:
   - Set step `Status` to `` `done` `` (or `` `skipped` `` with required `Reason`).
   - Set `PR` to the target repository PR URL (when remote platform is configured and URL is available; if CLI/API could not retrieve it, e.g., Bitbucket or missing CLI, record `pending-pr-url` and ask the user to fill it in).
   - Set `Archive` to the relative path inside `<target-repo>` (if provided by the SDD adapter).
   - Add concise `Notes` if useful.
   - Recalculate frontmatter `status`:
     - All steps `done`/`skipped` with at least one `done` -> `done`.
     - All steps `skipped` -> confirm with user and set `cancelled` with `cancel_reason`.
     - Otherwise -> `in_progress`.
5. Refresh `ideas/INDEX.md` directly following [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).
6. Stage only `./ideas/<idea_dir>/PLAN.md` and `ideas/INDEX.md`, commit (Conventional Commit, no `Co-Authored-By`, no AI mention, e.g., `docs(plan): mark <plan-id> done`), and push `git push -u origin HEAD` (if `origin` is configured; use `--force-with-lease` only if step 3 rebased an already-pushed `plan/...` branch).
7. Update root Draft PR/MR readiness (when remote platform and CLI are available):
   - **`github` (`gh`)**: locate the root PR, mark it ready (`gh pr ready`), add `Depends on: <target-PR-URL>` in its body (`gh pr edit`), and watch its CI checks.
   - **`gitlab` (`glab`)**: locate the root MR, mark it ready and append `Depends on: <target-PR-URL>` (`glab mr update --ready`), and inspect its pipeline.
   - **`bitbucket` (or CLI unavailable)**: remind the user to remove the `[DRAFT]` prefix from the root `plan/...` PR title and add `Depends on: <target-PR-URL>` before merging after the target repo PR.
8. **NEVER** merge the root `plan/...` PR before the target repository PR is merged.

### 8. Summary

Report:
- Target repo, branch, commit hash, and push status
- Verification checks and `README.md` status
- Finalized/archived SDD spec path
- Target repo PR URL and CI status
- Root `plan/...` branch, `PLAN.md`/`ideas/INDEX.md` status, root PR URL and CI status (if linked)
- Merge order reminder: approve/merge the **target repo PR first**, then approve/merge the **root `plan/...` PR** (or close unneeded PRs).
