---
name: spec-iterate
description: "Iterate on an active SDD change in a multi-repo child repository after manual testing or review: classify feedback across code, SDD specs, and root PLAN.md/IDEA.md to prevent spec drift, implement updates with tests, and optionally commit/push only when explicitly requested or confirmed."
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: multi-repo
  version: "1.0"
---

# spec-iterate (multi-repo)

Apply follow-up fixes, refinements, or requirement adjustments to an active SDD change inside a target child repository after `spec-apply` and manual testing — keeping `<target-repo>` code/specs and root `PLAN.md`/`IDEA.md` consistent before `spec-finish`.

## Inputs

- Description of the requested fix, refinement, or feedback from testing/review.
- Optional: `<target-repo>` (from root `AGENTS.md` / `manifest.yml`), `<change-name>`, and/or an explicit request to commit and/or push after applying the changes.

If the feedback or desired behavior is ambiguous, ask clarifying questions before editing specs or code.

## Steps

### 1. Load Configuration, Select Target Repo & Active Change, and Verify Branch

1. Read root `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`, `ci_preset`) and `.agents/add/sdd.md`.
2. Resolve `<target-repo>` and the active SDD change via section 4 of `.agents/add/sdd.md` (scanning cloned child repos from root `AGENTS.md` / `manifest.yml` if omitted; for in-place SDD tools like `spec-kit`, `kiro`, or `tessl`, treat changes with all tasks checked that match the current branch or an `in_progress` `PLAN.md` step as pending finalization and valid targets).
   - If `0` active changes exist, inform the user and ask whether to start a new iteration with `/spec-start`.
   - If multiple exist, ask the user to choose.
3. Verify the branch inside `<target-repo>`:
   ```text
   git -C <target-repo> rev-parse --abbrev-ref HEAD
   ```
   - **CRITICAL**: if on `release_branch`, STOP, warn the user that direct edits on the release branch are forbidden, list branches (`git -C <target-repo> branch`), and ask to switch to (or create) the feature branch first.
4. Read `<target-repo>/AGENTS.md`, `<target-repo>/README.md`, the active change's context files, and the linked root `PLAN.md` / `IDEA.md` (if `Plan` / `Plan-ID` metadata is present).

### 2. Triage Feedback (Prevent Spec Drift)

Classify the requested changes into one or more levels before editing code:

- **Level 1 — Implementation-only**: bugfix, cleanup, refactoring, or polish strictly within existing specification requirements inside `<target-repo>`. Only code and tests need updates.
- **Level 2 — Specification adjustment**: behavior, API contract, UX flow, edge case, or acceptance criteria changed in `<target-repo>`. Active SDD artifacts inside `<target-repo>` MUST be updated before (or alongside) code so archived specs stay accurate.
- **Level 3 — Plan / Idea impact**: architectural discovery, changed cross-repo assumption, deferred follow-up scope, or altered idea-level acceptance criteria. Requires Level 2 updates in `<target-repo>` **plus** updating `PLAN.md` (`Notes`, adjusted steps, or new follow-up steps), `ideas/INDEX.md`, and `IDEA.md` / `DATA.md` in the **root repository** on the active `plan/...` branch.

If classification is ambiguous (or affects another child repository), stop and clarify with the user before editing. Briefly announce the detected level(s) and affected repo(s).

### 3. Update Specs / Plan / Idea (Levels 2 & 3)

1. For **Level 2 & 3** (inside `<target-repo>`):
   - Update affected active SDD artifacts inside `<target-repo>` using `sdd_language` from root `ADD_config.yml` (keeping English technical terms and identifiers).
   - Append concrete `- [ ]` tasks for this iteration to the change's task checklist.
2. For **Level 3** (inside root repository `.`):
   - Check root branch (`git rev-parse --abbrev-ref HEAD`) and cleanliness (`git status --porcelain`).
   - **CRITICAL**: if the root repo is on `release_branch` or has unrelated uncommitted changes, STOP and ask the user before switching to/creating the `plan/<plan-id>` branch or editing root files.
   - Update `./ideas/<idea_dir>/PLAN.md` (keep the current step's `Status` as `` `in_progress` `` — never mark it `done`).
   - Update `IDEA.md` and/or `DATA.md` if idea-level requirements, constraints, or research changed.
   - Refresh `ideas/INDEX.md` directly following [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).

### 4. Implement, Test, and Verify in `<target-repo>`

1. Make minimal, focused changes inside `<target-repo>`, respecting `<target-repo>/AGENTS.md` and repository isolation (no `../<sibling-repo>` references in code, scripts, or CI).
2. Add or update unit/integration tests covering the iterated behavior.
3. Run the relevant verification checks inside `<target-repo>` and fix failures introduced by this iteration.
4. Update `<target-repo>/README.md` if public behavior, APIs, structure, or commands changed.
5. Mark newly added SDD tasks as `- [x]` per `.agents/add/sdd.md`.

### 5. Optional Commit & Push (Strict Opt-In)

- **If the user explicitly requested commit (and/or push) in the invocation prompt**:
  1. Check `git -C <target-repo> status --porcelain` (and root `git status --porcelain` if Level 3 modified root files) for accidental secrets, dumps, or temp files. If found, **STOP** and warn the user.
  2. Stage and create Conventional Commits (no `Co-Authored-By`, no AI mention) in `<target-repo>` (and in root `plan/...` if Level 3 touched root files).
  3. Push (`git -C <target-repo> push -u origin HEAD` and root `git push -u origin HEAD` if applicable) **only** if push was explicitly requested and remotes are configured.
  4. If pushing with an auto-PR `ci_preset`, remind the user **not** to approve or merge either PR until `spec-finish` archives the SDD change and updates `PLAN.md` to `done`.
- **If the user did NOT explicitly request commit/push**:
  - Leave all changes uncommitted in `<target-repo>` (and in root repo if Level 3 edited root files).
  - Explicitly ask in the summary whether they want you to commit/push now or keep working locally before `/spec-finish`.

## Guardrails

- Never edit or commit directly on `release_branch` in root or any child repository.
- Never archive/finalize the SDD change or mark the `PLAN.md` step `done` — that belongs to `spec-finish`.
- Never commit or push without an explicit request in the prompt or subsequent user confirmation.
- Never approve or merge PRs on behalf of the user.
- Maintain strict repository isolation (no `../<sibling-repo>` references in code, scripts, or CI).

## 6. Summary

Report:
- `<target-repo>`, branch, and active `<change-name>` (plus root `plan/...` branch if touched)
- Triage level(s) applied (Code / SDD Specs / root `PLAN.md` & `IDEA.md`)
- Summary of updated files, spec artifacts, and root plan/idea docs
- Verification check results and `<target-repo>/README.md` status
- Git status: commit hash(es) & push result(s) (if requested), OR explicit question asking whether to commit/push now or keep changes local
- Next step: run `/spec-iterate` again for more feedback, or `/spec-finish <target-repo> <change-name>` when ready to finalize
