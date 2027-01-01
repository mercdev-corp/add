---
name: idea-continue
description: Inspect progress of an idea across the multi-repo root repository (PLAN.md, idea/plan branches), relevant child repos (git, SDD state), and remote PR/CI/tags on demand; auto-resume unfinished work or present status and next options.
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: multi-repo
  version: "1.0"
---

# idea-continue (multi-repo)

Restore the actual state of an idea across the root planning repository, relevant child repositories, and (only when needed) remote PR/CI/tag status, so you can safely resume in-progress work or present clear next actions.

## Inputs

Optional `<idea-ref>` (numeric prefix like `004`, folder name, path, or title substring).

If omitted:
1. Read `ideas/INDEX.md` and list subdirectories under `./ideas/`.
2. If exactly **one** idea has status `in_progress`, select it automatically and announce the choice.
3. Otherwise, ask the user to choose among unfinished ideas (`in_progress`, `ready`, `draft`).

## Steps

### 1. Inspect Root Repository and `PLAN.md`

1. Read `ADD_config.yml` (`release_branch`, `git_platform`, `versioning`, `ci_preset`, `sdd_framework`) and `.agents/add/sdd.md`.
2. Read root `AGENTS.md` (and `manifest.yml` if present) to get the list of known child repositories.
3. Resolve `./ideas/<idea_dir>/` and check for `IDEA.md`, `DATA.md`, `PLAN.md`.
4. Check root git state:
   - `git rev-parse --abbrev-ref HEAD`
   - `git status --porcelain`
   - `git branch --list "idea/<num>*" "plan/<num>*"`
   - If currently on `release_branch` or another branch, inspect unmerged `PLAN.md` / `IDEA.md` on matching `idea/*` or `plan/*` branches via `git show "<branch>:ideas/<idea_dir>/PLAN.md"`. If **multiple** unmerged `plan/<num>*` branches exist concurrently, compare each branch's step delta against `release_branch`, synthesize a combined status summary, and flag any conflicting edits to the same step.
5. Determine plan state:
   - Missing `PLAN.md` -> `draft`.
   - Present `PLAN.md` -> parse frontmatter (`status`, `cancel_reason`) and group steps into:
     - completed (`done` / `skipped`)
     - in progress (`in_progress`)
     - unblocked `pending` (all `Depends on` are `done` / `skipped`, or `—`)
     - blocked `pending` (waiting on unfinished dependencies)

### 2. Local Audit of Relevant Child Repositories (No Network)

1. Identify relevant child repositories:
   - `Target repo` of all `in_progress` steps.
   - `Target repo` of immediate unblocked `pending` steps.
   - Any other locally cloned child repo containing branches matching `*/<num>.*/*` or active SDD changes with matching `Plan` / `Plan-ID`.
2. For each locally present relevant repo, use cross-platform `git -C <target-repo>` commands:
   - `git -C <target-repo> rev-parse --abbrev-ref HEAD`
   - `git -C <target-repo> branch`
   - `git -C <target-repo> status --porcelain`
3. Inspect SDD state inside `<target-repo>` following section 4 of `.agents/add/sdd.md`:
   - Match active changes by `Plan` / `Plan-ID` metadata and record progress (`<completed>/<total>`).
   - If a step is `in_progress` in `PLAN.md` with no active change, inspect the adapter's archive/completed location and the step's `Archive` field.
   - For in-place SDD tools (`spec-kit`, `kiro`, `tessl`), if all tasks are checked (`M/M`) while the linked `PLAN.md` step is still `in_progress` (no `Archive` recorded yet), treat it as **pending finalization** (ready for `spec-finish`), not already completed.

### 3. Remote Checks (On Demand Only)

Skip remote checks whenever local state already determines the next step unambiguously.
Query only the relevant repositories (`<target-repo>` and/or root `.`) when needed:
- Step is finalized/pushed or marked `in_progress` with no active local change -> check PR/CI in `<target-repo>` (and root `plan/...` PR).
- A `pending` step depends on another step whose merge/tag status is unclear -> fetch tags (`git -C <repo> fetch --tags origin <release_branch>`) and list latest tags (`git -C <repo> tag --sort=-v:refname`).
- Root repo has an `idea/...` or `plan/...` branch -> check its PR and CI.
- All steps of a phase or idea are `done` / `skipped` -> check root `plan/...` PR merge status and service tags before `release-cut`.

Use CLI matching `git_platform` in `ADD_config.yml` (`gh` for GitHub, `glab` for GitLab). For `bitbucket`, ADD does not assume a Bitbucket CLI — report the branch names and ask the user to inspect PR/pipeline status in the Bitbucket UI when remote state is required. If `git_platform` is `local` / `other`, skip remote checks. If a required remote check fails (auth/SSH/network) and the next step cannot be determined locally, **stop**, report the exact error and fix suggestion (e.g., `gh auth status`), and wait for user confirmation.

### 4. Status Summary and Decision

Start with a concise structured summary:
- Idea and overall status (`draft` / `ready` / `in_progress` / `done` / `cancelled`) plus source branch of `PLAN.md`.
- Progress by phase/step (`done`, `in_progress`, unblocked `pending`, blocked `pending`).
- Actual state of relevant repos (branch, `git status`, SDD `<completed>/<total>`, PR/CI/tags if checked).
- Blockers and actions awaiting the user.

Then follow the matching scenario:
1. **Auto-resume (safe, unambiguous in-progress work)**:
   - Incomplete SDD artifacts for an active change -> finish them following `spec-start`.
   - Active change on a non-release branch with unchecked tasks -> continue following `spec-apply`.
   - All tasks checked on a non-release branch, not yet finalized/pushed, clean hygiene -> finalize following `spec-finish`.
   - Target repo PR is already merged, but root `plan/...` update (`PLAN.md` + `ideas/INDEX.md`) is unfinished and root tree is clean -> finish the root update step from `spec-finish` and remind the user to approve/merge the root PR.
2. **Ask confirmation / choice**:
   - `draft` (no `PLAN.md`) -> offer `/idea-refine` (or remind about merging an open green `idea/...` PR).
   - Ready to start a new step -> show step details and `/spec-start` command; ask confirmation before starting (offer choice if multiple steps are unblocked).
   - Ready for `/release-cut` (phase or entire idea complete) -> summarize PR/tag readiness and ask confirmation.
   - Open PR with failing CI -> show failure details and ask whether to fix on that branch.
   - Dirty working tree on `release_branch` / mismatched branch / `PLAN.md` vs git vs SDD drift -> describe the discrepancy and ask how to proceed.
3. **Waiting on developer (+ parallel option)**:
   - Green PRs awaiting merge/approval -> show exact merge order (target repo PR first, THEN root `plan/...` PR) and platform-specific trigger hint (comment `/approve` for `github-auto-pr-merge-tag`; trigger manual `approve_and_merge` or use `/merge` for `gitlab-auto-mr-merge-tag`; remove `[DRAFT]` if present on root PR and trigger manual `Approve & Merge PR` for `bitbucket-auto-pr-merge-tag`).
   - CI still running -> report status and offer to watch.
   - If another independent unblocked `pending` step exists in a different repo, offer either waiting or starting that step in parallel.
4. **Completed or cancelled (`done` / `cancelled`)**:
   - Display final summary (with `cancel_reason` if cancelled) and stop.

## Guardrails

- Never edit or commit directly on `release_branch` in root or any child repo.
- Never duplicate internal checklists of other skills — read and follow the target skill's `SKILL.md` (`idea-refine`, `spec-start`, `spec-apply`, `spec-iterate`, `spec-finish`, `release-cut`) when handing off.
- Never merge PRs or post `/approve` on behalf of the user.

## Lifecycle Actions (Cancel, Skip, Abort)

When the user explicitly asks to cancel an idea, skip a step, or abort an unfinished `spec-start`:

1. **Cancel idea**: confirm `cancel_reason`, ensure root is clean on a non-release branch (e.g., `plan/<num>-cancel` or existing `idea/*` / `plan/*` branch), set `PLAN.md` frontmatter `status: cancelled` and `cancel_reason: "<reason>"`, refresh `ideas/INDEX.md` per [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md), and offer to commit/push.
2. **Skip step**: confirm `Reason`, ensure root is clean on a `plan/<plan-id>` (or active phase) branch, set the step's `Status` to `` `skipped` `` with `Reason: ...`, recalculate frontmatter `status` (`done` if remaining steps are done/skipped with at least one `done`; `cancelled` with `cancel_reason` if all steps are `skipped`; otherwise `in_progress`), refresh `ideas/INDEX.md`, and offer to commit/push.
3. **Abort unfinished `spec-start`**: confirm with the user, revert the step's `Status` back to `` `pending` `` on root `plan/<plan-id>` (and frontmatter `in_progress` -> `ready` if no other steps started), refresh `ideas/INDEX.md`, remove the unmerged SDD change folder inside `<target-repo>`, and guide closing/deleting the aborted `<target-repo>` branch and Draft root `plan/<plan-id>` PR (never deleting commits or remote branches without confirmation).
