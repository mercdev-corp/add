---
name: spec-finish
description: Verify completed SDD tasks in a single-repo project, run checks, verify README and secret hygiene, finalize the SDD change, update PLAN.md/ideas/INDEX.md on the same branch, commit, push, and check PR/CI.
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: single-repo
  version: "1.0"
---

# spec-finish (single-repo)

Complete an SDD iteration in the current working branch: verify tasks and checks, finalize the SDD change, update `PLAN.md` and `ideas/INDEX.md` in place, commit, push, and monitor PR/CI according to `ADD_config.yml`.

## Inputs

Optional `<change-name>`. If omitted, discover active (or pending-finalization, for in-place SDD tools like `spec-kit`, `kiro`, `tessl`) SDD changes via `.agents/add/sdd.md` and ask the user to choose if more than one exists.

## Steps

### 1. Verify Branch and Task Completion

1. Read `ADD_config.yml` (`release_branch`, `git_platform`, `ci_preset`, `sdd_framework`) and `.agents/add/sdd.md`.
2. Check current branch (`git rev-parse --abbrev-ref HEAD`).
   - **CRITICAL**: if on `release_branch`, STOP and warn the user.
3. Verify the target `<change-name>` has NO remaining unchecked tasks (`- [ ]`) per section 4 of `.agents/add/sdd.md`.
   - **CRITICAL**: if any task is incomplete, STOP, list remaining tasks, and do NOT finalize, commit, or push.

### 2. Run Verification Checks

1. Run the project's full test, lint, typecheck, build, and dependency vulnerability audit checks defined in `AGENTS.md` / project tooling (skip the local dependency vulnerability check if the project's CI/CD pipeline already runs it).
2. **CRITICAL**: if any check fails, STOP, report the failure output, and do NOT finalize, commit, or push.

### 3. Verify `README.md`, CI Workflow, and Secret Hygiene

1. Inspect changed files (`git status --porcelain`). If a remote exists with `origin/<release_branch>`, also inspect `git diff --stat origin/<release_branch>...HEAD`.
2. Confirm `README.md` reflects any changes to public behavior, APIs, structure, or commands. Update it or confirm with the user if outdated.
3. When `ci_preset` is not `none`, verify the CI workflow file (e.g., `.github/workflows/ci.yml`, `.gitlab-ci.yml`, or `bitbucket-pipelines.yml`) exists, has no remaining `# TODO` placeholder steps if runnable checks now exist, and stays in sync with any test/lint/build/dependency-audit commands added or changed in this iteration.
4. Check for accidental secrets (`.env*` with real credentials, tokens, private keys), local dumps/backups, or temp artifacts. If found, **STOP** and warn the user.

### 4. Finalize / Archive SDD Change

Follow section 6 ("Finalize / Archive Change") of `.agents/add/sdd.md`. Record the resulting spec/archive path if the adapter produces one.

### 5. Update `PLAN.md` and `ideas/INDEX.md` (If Linked to a Plan)

1. Check `Plan` / `Plan-ID` metadata in the finalized/archived spec (or match `<plan-id>` from the branch name). Skip if ad-hoc.
2. In `./ideas/<idea_dir>/PLAN.md`:
   - Set step `Status` to `` `done` `` (or `` `skipped` `` with a required `Reason` if intentionally skipped).
   - Set `Archive` to the relative path returned by `.agents/add/sdd.md` (if applicable).
   - Keep `PR` optional (do not invent a PR URL before push).
   - Add concise `Notes` if relevant.
   - Update frontmatter `status`:
     - All steps `done` or `skipped` with at least one `done` -> `done`.
     - All steps `skipped` -> confirm with user and set `cancelled` with `cancel_reason`.
     - Otherwise -> `in_progress`.
3. Refresh `ideas/INDEX.md` directly following [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).

### 6. Commit and Push

1. Review `git status --porcelain` and stage only change-related files (`git add <paths...>`). If unrelated untracked or modified files exist, **stop** and ask the user whether to include or leave them out.
2. Write a Conventional Commit message describing the actual change (`feat`, `fix`, `refactor`, `chore`, `docs`, `test`), using imperative mood:
   - **No** `Co-Authored-By` trailers.
   - **No** mention of AI tools.
3. Commit the changes.
4. If remote `origin` is configured, push the branch (`git push -u origin HEAD`). If local-only, note that push was skipped.

### 7. PR and CI Check (Platform-Aware)

Based on `git_platform` and `ci_preset` in `ADD_config.yml`:
- **`github` with `gh` CLI available**:
  - If `ci_preset` is `github-auto-pr-merge-tag`: poll `gh pr list --head "<branch>" --state open --json number,url,title` for up to ~45 seconds until the auto-PR appears, then watch checks (`gh pr checks "<branch>" --watch`). On failure, inspect `gh run view --log-failed`. Remind the user to review and comment `/approve` (or add the `approved` label / approve review) to merge.
  - Otherwise: check if an open PR exists; if not, offer to create one (`gh pr create`) or print the branch link; if open, watch checks (`gh pr checks "<branch>" --watch`).
- **`gitlab` with `glab` CLI available**:
  - If `ci_preset` is `gitlab-auto-mr-merge-tag`: wait briefly for the auto-MR if needed, check pipeline status, and remind the user to trigger the manual `approve_and_merge` job, comment `/merge`, or merge in the GitLab UI.
  - Otherwise: check/offer MR creation and inspect pipeline status.
- **`bitbucket`**:
  - If `ci_preset` is `bitbucket-auto-pr-merge-tag`: remind the user that Bitbucket Pipelines will auto-create the PR and expose the manual `Approve & Merge PR` step after checks pass.
  - Otherwise: print clear manual next steps.
- **`local` / `other` (or CLI unavailable)**: skip automated PR checks and print clear manual next steps.

### 8. Summary

Report:
- Branch name and commit hash
- Verification check results and `README.md` status
- Finalized/archived SDD spec path
- `PLAN.md` and `ideas/INDEX.md` update status (if linked)
- Push, PR URL, and CI status (or manual next steps)
