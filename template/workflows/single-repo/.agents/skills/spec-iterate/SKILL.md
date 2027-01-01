---
name: spec-iterate
description: "Iterate on an active SDD change in a single-repo project after manual testing or review: classify feedback across code, SDD specs, and PLAN.md/IDEA.md to prevent spec drift, implement updates with tests, and optionally commit/push only when explicitly requested or confirmed."
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: single-repo
  version: "1.0"
---

# spec-iterate (single-repo)

Apply follow-up fixes, refinements, or requirement adjustments to an active SDD change after `spec-apply` and manual testing — keeping code, SDD specifications, `PLAN.md`, and `IDEA.md` consistent before `spec-finish`.

## Inputs

- Description of the requested fix, refinement, or feedback from testing/review.
- Optional: `<change-name>` and/or an explicit request to commit and/or push after applying the changes.

If the feedback or desired behavior is ambiguous, ask clarifying questions before editing specs or code.

## Steps

### 1. Load Configuration, Select Active Change, and Verify Branch

1. Read `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`, `ci_preset`) and `.agents/add/sdd.md`.
2. Check current branch (`git rev-parse --abbrev-ref HEAD`).
   - **CRITICAL**: if on `release_branch`, STOP, warn the user that direct edits on the release branch are forbidden, list local branches (`git branch`), and ask to switch to (or create) the feature branch first.
3. Resolve the active SDD change via section 4 of `.agents/add/sdd.md` (for in-place SDD tools like `spec-kit`, `kiro`, or `tessl`, treat changes with all tasks checked that match the current branch or an `in_progress` `PLAN.md` step as pending finalization and valid targets):
   - If `<change-name>` was provided, verify it exists.
   - If omitted and `1` active change exists, auto-select it and announce the selection.
   - If multiple active changes exist, ask the user which one to iterate on.
   - If `0` active changes exist, inform the user and ask whether to start a new iteration with `/spec-start`.
4. Read `AGENTS.md`, `README.md`, the active change's context files, and the linked `PLAN.md` / `IDEA.md` (if `Plan` / `Plan-ID` metadata is present).

### 2. Triage Feedback (Prevent Spec Drift)

Classify the requested changes into one or more levels before editing code:

- **Level 1 — Implementation-only**: bugfix, cleanup, refactoring, or polish strictly within existing specification requirements. Only code and tests need updates.
- **Level 2 — Specification adjustment**: behavior, interface/API, UX flow, edge case, or acceptance criteria changed. Active SDD artifacts MUST be updated before (or alongside) code so archived specs stay accurate.
- **Level 3 — Plan / Idea impact**: architectural discovery, changed assumption, deferred follow-up scope, or altered idea-level acceptance criteria. Requires Level 2 updates **plus** updating `PLAN.md` (e.g., `Notes`, adjusted steps, or new follow-up steps), `ideas/INDEX.md`, and `IDEA.md` / `DATA.md` when idea-level requirements change.

If classification is ambiguous, ask the user before proceeding. Briefly announce the detected level(s) and planned scope.

### 3. Update Specs / Plan / Idea (Levels 2 & 3)

1. For **Level 2 & 3**:
   - Update affected active SDD artifacts inside the active change using `sdd_language` from `ADD_config.yml` (keeping English technical terms and identifiers).
   - Append concrete `- [ ]` tasks for this iteration to the change's task checklist.
2. For **Level 3**:
   - Update `./ideas/<idea_dir>/PLAN.md` (keep the current step's `Status` as `` `in_progress` `` — never mark it `done`).
   - Update `IDEA.md` and/or `DATA.md` if idea-level requirements, constraints, or research changed.
   - Refresh `ideas/INDEX.md` directly following [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).

### 4. Implement, Test, and Verify

1. Make minimal, focused changes following `AGENTS.md` and repository conventions.
2. Add or update unit/integration tests covering the iterated behavior.
3. Run the relevant project verification checks (tests, lint, typecheck, build) and fix failures introduced by this iteration.
4. Update `README.md` if public behavior, APIs, structure, or commands changed.
5. Mark newly added SDD tasks as `- [x]` per `.agents/add/sdd.md`.

### 5. Optional Commit & Push (Strict Opt-In)

- **If the user explicitly requested commit (and/or push) in the invocation prompt**:
  1. Check `git status --porcelain` for accidental secrets (`.env*` with real credentials, tokens, private keys), dumps, or temp files. If found, **STOP** and warn the user.
  2. Stage changes and create a Conventional Commit describing the iteration (no `Co-Authored-By`, no AI mention).
  3. Push (`git push -u origin HEAD`) **only** if push was explicitly requested and a remote is configured.
  4. If pushing with an auto-PR `ci_preset`, remind the user **not** to approve or merge the PR until `spec-finish` archives the SDD change and marks `PLAN.md` as `done`.
- **If the user did NOT explicitly request commit/push**:
  - Leave all changes uncommitted in the working tree.
  - Explicitly ask in the summary whether they want you to commit/push now or keep working locally before `/spec-finish`.

## Guardrails

- Never edit or commit directly on `release_branch`.
- Never archive/finalize the SDD change or mark the `PLAN.md` step `done` — that belongs to `spec-finish`.
- Never commit or push without an explicit request in the prompt or subsequent user confirmation.
- Never approve or merge PRs on behalf of the user.

## 6. Summary

Report:
- Branch and active `<change-name>`
- Triage level(s) applied (Code / SDD Specs / `PLAN.md` & `IDEA.md`)
- Summary of updated files, spec artifacts, and plan/idea docs
- Verification check results and `README.md` status
- Git status: commit hash & push result (if requested), OR explicit question asking whether to commit/push now or keep changes local
- Next step: run `/spec-iterate` again for more feedback, or `/spec-finish <change-name>` when ready to finalize
