---
name: spec-apply
description: "Implement tasks for an active SDD change in a target child repository of a multi-repo project: select repo and active change, verify branch and repo rules, execute tasks via the SDD adapter, and hand off to spec-finish."
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: multi-repo
  version: "1.0"
---

# spec-apply (multi-repo)

Execute implementation tasks for an active SDD change inside a target child repository without archiving, committing, or pushing (finalization belongs to `spec-finish`).

## Inputs

Optional `<target-repo>` (including aliases from root `AGENTS.md`) and `<change-name>` (kebab-case).

## Steps

### 1. Load Configuration and Select Target Repo & Active Change

1. Read root `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`) and `.agents/add/sdd.md`.
2. Discover known child repositories from root `AGENTS.md` (`## Repositories`) and/or `manifest.yml`.
3. Scan active SDD changes inside each locally cloned child repository following section 4 of `.agents/add/sdd.md`:
   - Both `<target-repo>` and `<change-name>` given: verify both exist; otherwise list active changes and offer a choice.
   - Only `<change-name>` given: search all cloned child repos; auto-select if found in exactly one, prompt if found in multiple.
   - Neither given: list cloned child repos that have active changes along with progress (`<completed>/<total>`). If none exist, suggest `/spec-start` and stop; otherwise ask the user to choose a repo.
   - After `<target-repo>` is chosen (without `<change-name>`): auto-select if `1` active change exists (announcing progress), prompt if multiple, suggest `/spec-start` if `0`.

### 2. Verify Branch and Read Repository Context

1. Check branch inside `<target-repo>`:
   ```text
   git -C <target-repo> rev-parse --abbrev-ref HEAD
   ```
   - **CRITICAL**: if on `release_branch`, STOP, warn the user that direct edits on the release branch are forbidden, list branches (`git -C <target-repo> branch`), and ask to switch to (or create) the feature branch first.
2. Read `<target-repo>/AGENTS.md`, `<target-repo>/README.md`, and build/test configs.
3. If the tasks include repository bootstrapping, also follow [repo-bootstrap.md](../spec-start/references/repo-bootstrap.md) (and [manifest.md](../release-cut/references/manifest.md) when creating `manifest.yml`).

### 3. Load SDD Instructions

Follow section 5 ("Apply Tasks") of `.agents/add/sdd.md` scoped to `<target-repo>`:
- If required artifacts are missing (`blocked`), stop, list missing items, and offer to complete them (in `sdd_language`).
- If all tasks are already complete (`all_done`), hand off to `/spec-finish <target-repo> <change-name>`.
- Read all context files referenced by the active change.
- Print a brief summary: `<target-repo>`, branch, `<change-name>`, progress `<completed>/<total>`, and remaining tasks.

### 4. Implement Tasks

For each unchecked task in order:
1. Announce the current task (`Task K/M: <description>`).
2. Make minimal, focused changes inside `<target-repo>`, respecting `<target-repo>/AGENTS.md`, repository isolation (no `../<sibling-repo>` references in code, scripts, or CI), and secret hygiene.
3. Write or update unit/integration tests and run relevant project checks inside `<target-repo>`.
4. Update `<target-repo>/README.md` if public behavior, APIs, structure, or commands change.
5. Mark the completed task as done (`- [ ]` -> `- [x]`) per `.agents/add/sdd.md`.

**Stop and ask the user if:**
- A requirement is ambiguous or missing.
- Implementation exposes a contradiction with the design/spec (offer to update SDD artifacts in `sdd_language`).
- A blocker or failure cannot be safely resolved within the task scope.

## Guardrails

- Do **NOT** archive/finalize, run `git commit`, or run `git push` inside `<target-repo>` — hand off to `spec-finish`.
- Edit code and specs only inside `<target-repo>`. Exception: you may append concise intermediate `Notes` to the corresponding step in `PLAN.md` on the active root `plan/...` branch (commit and push to that `plan/...` branch only after confirming the root tree is otherwise clean).

## 5. Summary

- When all tasks are done: report `<target-repo>`, branch, `<change-name>`, `<M>/<M>` completed tasks, check results, and recommend running `/spec-iterate` if manual testing reveals needed adjustments or `/spec-finish <target-repo> <change-name>` when ready to finalize.
- When paused: report progress `<N>/<M>`, the blocker, and concrete options to proceed.
