# SDD Adapter: GitHub Spec Kit

Installed to `.agents/add/sdd.md` in the target project root. Used by ADD skills to manage GitHub Spec Kit specifications.

> **Multi-repo note**: Always execute Spec Kit commands and keep spec folders inside the target repository directory (never in the root planning repository).

## 1. Detection & Layout

- Initialized when `<repo>/.specify/` exists (or `<repo>/specs/` contains Spec Kit feature directories).
- Standard layout:
  - `.specify/` — Spec Kit templates, scripts, and constitution/memory files.
  - `specs/<feature-dir>/` — feature specifications (commonly numbered like `001-<change-name>/`) containing:
    - `spec.md` — functional requirements and acceptance criteria.
    - `plan.md` — technical architecture and implementation plan.
    - `tasks.md` — ordered implementation checklist (`- [ ]` / `- [x]`).
- May provide the `specify` CLI and/or `/speckit.*` prompts/skills depending on the agent integration.

## 2. Initialize

- Run inside `<repo>` if the `specify` CLI is installed:
  ```text
  specify init .
  ```
  (Pass the appropriate AI integration flag if requested, confirming options with the user first.)
- If `specify` is not installed, guide the user to install it or ask whether to scaffold `.specify/` and `specs/` manually following the official GitHub Spec Kit documentation.

## 3. Create / Propose Change

1. Use Spec Kit's workflow (either the installed `/speckit.specify`, `/speckit.plan`, `/speckit.tasks` commands/skills or creating the files directly under `specs/<feature-dir>/` following `.specify/` templates):
   - Create `specs/<feature-dir>/spec.md` (if linked to a `PLAN.md` step, include near the top; in multi-repo mode, the `Plan` path is relative to the root planning repository, not `<repo>`):
     ```markdown
     - Plan: ./ideas/<idea_dir>/PLAN.md
     - Plan-ID: <plan-id>
     ```
   - Create `specs/<feature-dir>/plan.md` describing design, dependencies, and verification strategy.
   - Create `specs/<feature-dir>/tasks.md` with discrete `- [ ]` tasks, including tests/checks and `README.md` updates when public behavior or commands change.
2. Verify all three artifacts (`spec.md`, `plan.md`, `tasks.md`) exist and are internally consistent before moving to implementation.

## 4. List Active Changes & Status

- Scan `<repo>/specs/` for subdirectories containing `tasks.md`.
- For each feature directory, count unchecked (`- [ ]`) and checked (`- [x]` / `- [X]`) tasks in `tasks.md`:
  - Report progress as `<completed>/<total>`.
  - A directory is **active** if `spec.md`/`plan.md`/`tasks.md` is incomplete or `tasks.md` still has unchecked `- [ ]` items.
  - Because Spec Kit keeps completed specs in place, a directory with all tasks checked (`<M>/<M>`) is still **pending finalization** (valid target for `spec-iterate` and `spec-finish`) if its linked `PLAN.md` step has `Status: in_progress` (or no `Archive` field yet), or if it matches the current working branch.
  - A directory is **complete** (already finalized) when all required files exist, every task is checked, and it is finalized in `PLAN.md` (or ad-hoc work has already been merged).
- Read `Plan` / `Plan-ID` from `spec.md` when correlating with `PLAN.md`.

## 5. Apply Tasks

1. Verify `spec.md`, `plan.md`, and `tasks.md` all exist in `specs/<feature-dir>/`. If any required artifact is missing, stop and offer to create it first.
2. Read `spec.md`, `plan.md`, `tasks.md`, and `.specify/memory/constitution.md` (if present).
3. If all tasks are already checked, hand off to `/spec-finish`.
4. Implement unchecked tasks sequentially (or invoke `/speckit.implement` if available), updating each completed item in `tasks.md` from `- [ ]` to `- [x]`.

## 6. Finalize / Archive Change

- Spec Kit keeps completed feature specs in place under `specs/<feature-dir>/` rather than moving them to an archive directory.
1. Verify all tasks in `specs/<feature-dir>/tasks.md` are marked `- [x]`.
2. Record `specs/<feature-dir>` in the `Archive` field of `PLAN.md` (when linked to a plan).

## 7. Language Rule

Write all Spec Kit artifacts (`spec.md`, `plan.md`, `tasks.md`, and updates to `.specify/` prose) exclusively in the language configured by `sdd_language` in `ADD_config.yml`. Keep English technical terms, identifiers, code paths, and abbreviations unchanged.
