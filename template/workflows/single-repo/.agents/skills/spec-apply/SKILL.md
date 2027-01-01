---
name: spec-apply
description: Implement tasks for an active SDD change in a single-repo project, verify branch hygiene, write tests, run checks, and hand off to spec-finish.
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: single-repo
  version: "1.0"
---

# spec-apply (single-repo)

Execute implementation tasks for an active SDD change without archiving, committing, or pushing (finalization belongs to `spec-finish`).

## Inputs

Optional `<change-name>`.

## Steps

### 1. Load Configuration and Select Active Change

1. Read `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`) and `.agents/add/sdd.md`.
2. Scan active SDD changes following section 4 of `.agents/add/sdd.md`:
   - If `<change-name>` was provided, verify it exists; otherwise list active changes and let the user choose.
   - If omitted and `0` active changes exist, suggest `/spec-start` and stop.
   - If omitted and `1` active change exists, auto-select it and announce the selection and progress (`<completed>/<total>`).
   - If multiple active changes exist, ask the user which one to implement.

### 2. Verify Branch and Project Context

1. Check the current branch (`git rev-parse --abbrev-ref HEAD`).
   - **CRITICAL**: if on `release_branch`, STOP, warn the user that direct edits on the release branch are forbidden, list local branches (`git branch`), and ask to switch to (or create) the feature branch first.
2. Read `AGENTS.md`, `README.md`, and relevant build/test configuration files.

### 3. Load SDD Instructions

Follow section 5 ("Apply Tasks") of `.agents/add/sdd.md`:
- If required artifacts are missing (`blocked`), stop, list missing items, and offer to complete them first (in `sdd_language`).
- If all tasks are already complete (`all_done`), hand off to `/spec-finish <change-name>`.
- Read all context files referenced by the active change.
- Print a brief summary: branch, `<change-name>`, progress `<completed>/<total>`, and remaining tasks.

### 4. Implement Tasks

For each unchecked task in order:
1. Announce the current task (`Task K/M: <description>`).
2. Make minimal, focused changes following `AGENTS.md` and established repository patterns.
3. Write or update unit/integration tests for new or modified behavior and run relevant project verification commands.
4. Update `README.md` if public behavior, APIs, structure, or commands change.
5. Mark the completed task as done (`- [ ]` -> `- [x]`) per `.agents/add/sdd.md`.
6. Optionally append concise implementation notes to the step's `Notes` field in `PLAN.md` if meaningful trade-offs or discoveries occur.

**Stop and ask the user if:**
- A requirement is ambiguous or missing.
- Implementation reveals a contradiction with the design/spec (offer to update SDD artifacts in `sdd_language`).
- A blocker or failure cannot be safely resolved within the task scope.

## Guardrails

- Do **NOT** archive/finalize the SDD change, run `git commit`, or run `git push` — hand off to `spec-finish`.
- Do **NOT** modify unrelated files outside the change scope.

## 5. Summary

- When all tasks are done: report branch, `<change-name>`, `<M>/<M>` completed tasks, test/check results, and recommend running `/spec-iterate` if manual testing reveals needed adjustments or `/spec-finish <change-name>` when ready to finalize.
- When paused: report progress `<N>/<M>`, the blocker, and concrete options to proceed.
