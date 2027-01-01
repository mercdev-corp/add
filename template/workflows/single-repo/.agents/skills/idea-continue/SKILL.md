---
name: idea-continue
description: Inspect an idea's progress in a single-repo project (PLAN.md, git branch, SDD state, and remote PR/CI on demand), auto-resume unfinished work, or present status and next options.
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: single-repo
  version: "1.0"
---

# idea-continue (single-repo)

Restore the exact state of an idea from `PLAN.md`, local git, the configured SDD adapter (`.agents/add/sdd.md`), and remote PR/CI only when needed.

## Inputs

Optional `<idea-ref>` (numeric prefix like `001`, folder name like `001_user_auth`, path, or title substring).

If omitted:
1. Read `ideas/INDEX.md` and list subdirectories under `./ideas/`.
2. If exactly **one** idea has status `in_progress`, select it automatically and announce the choice.
3. Otherwise, ask the user to choose among unfinished ideas (`in_progress`, `ready`, `draft`).

## Steps

### 1. Inspect Idea and `PLAN.md`

1. Read `ADD_config.yml` (`release_branch`, `git_platform`, `ci_preset`, `sdd_framework`) and `.agents/add/sdd.md`.
2. Resolve `./ideas/<idea_dir>/` and check for `IDEA.md`, `DATA.md`, and `PLAN.md`.
3. Check local git state (if git is initialized):
   - `git rev-parse --abbrev-ref HEAD`
   - `git status --porcelain`
   - `git branch --list "*<num>*"`
4. Determine plan state:
   - Missing `PLAN.md` -> `draft`.
   - Present `PLAN.md` -> parse frontmatter (`status`, `cancel_reason`) and group steps into:
     - completed (`done` / `skipped`)
     - in progress (`in_progress`)
     - unblocked `pending` (all `Depends on` are `done` / `skipped`, or `—`)
     - blocked `pending` (waiting on unfinished dependencies)

### 2. Inspect Local SDD State (No Network)

Follow section 4 ("List Active Changes & Status") of `.agents/add/sdd.md`:
- Match active SDD changes via `Plan` / `Plan-ID` metadata.
- Record artifact readiness and task progress (`<completed>/<total>`).
- If a step is `in_progress` in `PLAN.md` with no active SDD change, check the adapter's archive/completed location and the step's `Archive` field.
- For in-place SDD tools (`spec-kit`, `kiro`, `tessl`), if all tasks are checked (`M/M`) while the linked `PLAN.md` step is still `in_progress` (no `Archive` recorded yet), treat it as **pending finalization** (ready for `spec-finish`), not already completed.

### 3. Remote PR / CI Checks (On Demand Only)

Skip remote calls whenever local state is already sufficient to determine the next step.
Query remote status only when needed (e.g., step is finalized/pushed, or status of a prior step's PR is unclear):
- If `git_platform` is `github` and `gh` CLI is available: `gh pr list --state all --head "<branch>" --json number,url,state,title`, `gh pr view`, `gh pr checks`.
- If `git_platform` is `gitlab` and `glab` CLI is available: equivalent MR/CI commands.
- If `git_platform` is `bitbucket`: ADD does not assume a Bitbucket CLI; report the branch name and instruct the user to check PR/pipeline status in the Bitbucket UI when remote status is required.
- If `git_platform` is `local` / `other` or CLI fails while remote state is strictly required to decide the next step: stop, report the exact command error and fix suggestion (e.g., auth check or network), and wait for user confirmation.

### 4. Status Summary and Decision

Start with a concise summary:
- Idea and overall status (`draft` / `ready` / `in_progress` / `done` / `cancelled`).
- Step/phase progress (`done`, `in_progress`, unblocked `pending`, blocked `pending`).
- Local git branch, working tree cleanliness, SDD progress (`<completed>/<total>`), and any remote PR/CI info checked.
- Blockers or actions awaiting the user.

Then follow the matching scenario:
1. **Auto-resume (safe, unambiguous in-progress work)**:
   - Incomplete SDD artifacts for an active change -> finish them following `spec-start`.
   - Active change on a non-release branch with unchecked tasks -> continue implementing following `spec-apply`.
   - All tasks checked on a non-release branch, not yet finalized/pushed, clean scope -> finalize following `spec-finish`.
2. **Ask confirmation / choice**:
   - `draft` (no `PLAN.md`) -> offer to run `/idea-refine`.
   - Ready to start a new step -> show the step and `/spec-start` command; ask before starting (offer a choice if multiple steps are unblocked).
   - Open PR with failing CI -> show failing details and ask whether to fix in the current branch.
   - Dirty `git status` on `release_branch`, mismatched branch, or `PLAN.md`/git/SDD drift -> describe the mismatch and ask how to proceed.
3. **Waiting on user / remote**:
   - Open PR/MR with green checks -> provide URL and remind the user to merge (comment `/approve` for `github-auto-pr-merge-tag`; trigger manual `approve_and_merge` or use `/merge` for `gitlab-auto-mr-merge-tag`; trigger manual `Approve & Merge PR` for `bitbucket-auto-pr-merge-tag`).
   - CI still running -> report status and offer to watch until completion.
4. **Completed or cancelled (`done` / `cancelled`)**:
   - Print final summary (include `cancel_reason` if cancelled) and stop.

## Guardrails

- Never edit or commit directly on `release_branch`.
- When handing off to `idea-refine`, `spec-start`, `spec-apply`, `spec-iterate`, or `spec-finish`, read and follow that skill's `SKILL.md` instead of duplicating its checklist.
- Never merge PRs or post `/approve` on behalf of the user.

## Lifecycle Actions (Cancel, Skip, Abort)

When the user explicitly asks to cancel an idea, skip a step, or abort an unfinished `spec-start`:

1. **Cancel idea**: confirm `cancel_reason`, ensure work is on a non-release branch, set `PLAN.md` frontmatter `status: cancelled` and `cancel_reason: "<reason>"`, and refresh `ideas/INDEX.md` per [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).
2. **Skip step**: confirm `Reason`, ensure work is on a non-release branch, set the step's `Status` to `` `skipped` `` with `Reason: ...`, recalculate frontmatter `status` (`done` if remaining steps are done/skipped with at least one `done`; `cancelled` with `cancel_reason` if all steps are `skipped`; otherwise `in_progress`), and refresh `ideas/INDEX.md`.
3. **Abort unfinished `spec-start`**: confirm with the user, revert the step's `Status` back to `` `pending` `` (and frontmatter `in_progress` -> `ready` if no other steps started), refresh `ideas/INDEX.md`, remove the unmerged SDD change folder (or leave it if the user wants to keep notes), and guide deleting the aborted branch (never deleting commits without confirmation).
