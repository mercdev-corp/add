# SDD Adapter: Custom / Generic

Installed to `.agents/add/sdd.md` in the target project root.

> **Setup instruction for `APPLY.md`**: Replace the placeholders in sections 1–6 using the user's SDD documentation URL or existing repository conventions. Preserve all seven section headings so ADD skills can follow this adapter uniformly.

## 1. Detection & Layout

- How to detect whether the SDD tool is initialized in `<repo>` (config files, marker directories, CLI binaries).
- Standard directory layout for specifications, active changes, task checklists, and archived/completed specs.

## 2. Initialize

- Exact command(s) or manual steps to initialize the SDD tool in `<repo>` if not yet present.
- Note any interactive choices that require user confirmation.

## 3. Create / Propose Change

- How to create a new change/specification for a kebab-case `<change-name>`.
- Which required artifacts must be created and in what order.
- Where to record `Plan: ./ideas/<idea_dir>/PLAN.md` and `Plan-ID: <plan-id>` metadata when linked to a `PLAN.md` step (noting that in multi-repo mode the `Plan` path is relative to the root planning repository, not `<repo>`).
- Reminder to include verification checks (tests/lint/build) and `README.md` updates in the task list.

## 4. List Active Changes & Status

- How to discover all active changes/specs in `<repo>`.
- How to determine artifact readiness and count completed vs total tasks (`<completed>/<total>`).
- How to match a change back to a `PLAN.md` step via `Plan` / `Plan-ID`.

## 5. Apply Tasks

- How to load context files for the active change and handle blocked/incomplete artifact states.
- How to handle `all_done` state (hand off to `/spec-finish`).
- How to mark each completed task (`- [ ]` -> `- [x]` or tool-equivalent).

## 6. Finalize / Archive Change

- How to verify completion before finalizing.
- Exact command(s) or manual steps to archive/finalize the change (or note that completed specs stay in place).
- Which relative path inside `<repo>` should be recorded in the `Archive` field of `PLAN.md`.

## 7. Language Rule

Write all specifications, proposals, design documents, and task lists exclusively in the language configured by `sdd_language` in `ADD_config.yml`. Keep English technical terms, identifiers, code paths, and abbreviations unchanged.
