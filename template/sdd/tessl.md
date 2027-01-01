# SDD Adapter: Tessl

Installed to `.agents/add/sdd.md` in the target project root. Used by ADD skills to manage Tessl specifications.

> **Multi-repo note**: Always execute Tessl commands and keep spec files inside the target repository directory (never in the root planning repository).

## 1. Detection & Layout

- Initialized when `tessl.json` (or Tessl configuration) exists or `*.spec.md` files are present under the repository's spec directory (commonly `specs/` or alongside source modules).
- Inspect `tessl.json` and project docs to confirm the active spec layout and installed `tessl` CLI version, since Tessl conventions evolve across releases.

## 2. Initialize

- Confirm with the user whether the `tessl` CLI is installed and authenticated.
- Initialize using the repository's documented `tessl` command (for example, `tessl init` if supported by the installed version), confirming interactive prompts with the user.
- Do not guess deprecated or unavailable CLI flags; inspect `tessl --help` before running unfamiliar commands.

## 3. Create / Propose Change

1. Create or update the relevant `*.spec.md` specification file(s) following the project's Tessl conventions and templates.
2. If linked to a `PLAN.md` step, record the reference near the top of the spec (or companion plan/tasks file; in multi-repo mode, the `Plan` path is relative to the root planning repository, not `<repo>`):
   ```markdown
   - Plan: ./ideas/<idea_dir>/PLAN.md
   - Plan-ID: <plan-id>
   ```
3. Capture concrete requirements, interfaces, edge cases, and verification expectations.
4. Maintain an implementation task checklist (`- [ ]` / `- [x]`) in the spec companion file (e.g., `tasks.md` or inside the spec's Tasks section) if Tessl does not generate one automatically. Include test/check verification and `README.md` updates.

## 4. List Active Changes & Status

- Inspect `tessl.json`, the configured spec directory, and any `*.spec.md` / task checklist files (plus `tessl` status commands if supported by the installed CLI).
- For each active spec/change, report completed vs total tasks (`<completed>/<total>`) or spec sync/verification state.
- Because Tessl keeps living specs in place, a spec with all checklist tasks checked (`<M>/<M>`) is still **pending finalization** (valid target for `spec-iterate` and `spec-finish`) if its linked `PLAN.md` step has `Status: in_progress` (or no `Archive` field yet), or if it matches the current working branch.
- Read `Plan` / `Plan-ID` metadata when correlating with `PLAN.md`.

## 5. Apply Tasks

1. Read the target `*.spec.md`, any linked context files, and its task checklist.
2. If required spec sections are incomplete or ambiguous, stop and clarify with the user first.
3. If all checklist tasks are already complete (`all_done`), hand off to `/spec-finish`.
4. Implement each task (or run Tessl's generation/sync workflow as configured by the project), ensuring the implementation satisfies the spec and checking off completed items (`- [ ]` -> `- [x]`).

## 6. Finalize / Archive Change

- Tessl keeps living specifications in place rather than moving them to an archive directory.
1. Verify all checklist tasks are marked `- [x]` and any configured Tessl validation/build checks pass.
2. Record the spec file or directory path (for example, `specs/<change-name>.spec.md`) in the `Archive` field of `PLAN.md` (when linked to a plan).

## 7. Language Rule

Write all Tessl spec prose and task descriptions exclusively in the language configured by `sdd_language` in `ADD_config.yml`. Keep English technical terms, identifiers, code paths, and abbreviations unchanged.
