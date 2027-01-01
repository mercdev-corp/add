# SDD Adapter: OpenSpec

Installed to `.agents/add/sdd.md` in the target project root. Used by ADD skills to manage OpenSpec changes.

> **Multi-repo note**: Always execute `openspec` commands inside the target repository directory (never in the root planning repository).

## 1. Detection & Layout

- Initialized when `<repo>/openspec/` exists.
- Standard layout:
  - `openspec/specs/` — accepted baseline specifications.
  - `openspec/changes/` — active change proposals (`<change-name>/` with `proposal.md`, `design.md`, `tasks.md`, and optional delta `specs/`).
  - `openspec/changes/archive/` — completed changes (`YYYY-MM-DD-<change-name>/`).
- Requires the `openspec` CLI to be installed and available on `PATH`.

## 2. Initialize

- Run inside `<repo>`:
  ```text
  openspec init
  ```
- If the CLI prompts for interactive selections (e.g., agent integrations or defaults), confirm the choices with the user before proceeding.

## 3. Create / Propose Change

1. Create a new change folder in `<repo>` using a kebab-case `<change-name>`:
   ```text
   openspec new change "<change-name>"
   ```
2. Inspect required artifacts and order:
   ```text
   openspec status --change "<change-name>" --json
   ```
3. For each artifact listed in `applyRequires` in dependency order:
   - Fetch generation instructions:
     ```text
     openspec instructions <artifact-id> --change "<change-name>" --json
     ```
   - Write the artifact file inside `openspec/changes/<change-name>/`.
   - If the change is linked to a `PLAN.md` step, add these metadata lines near the top of `proposal.md` (in multi-repo mode, the `Plan` path is relative to the root planning repository, not `<repo>`):
     ```markdown
     - Plan: ./ideas/<idea_dir>/PLAN.md
     - Plan-ID: <plan-id>
     ```
   - In `tasks.md`, include verification checks (tests/lint/build) and documentation updates (`README.md`) when behavior, APIs, or commands change.
4. Re-run `openspec status --change "<change-name>" --json` until every item in `applyRequires` has status `done`.

## 4. List Active Changes & Status

- List active changes inside `<repo>`:
  ```text
  openspec list --json
  ```
- Each item in `changes` provides `name`, `completedTasks`, `totalTasks`, `status`, and `lastModified`.
- For detailed readiness of a specific change:
  ```text
  openspec status --change "<change-name>" --json
  ```
- If a change is no longer active, inspect `openspec/changes/archive/` for folders ending with `-<change-name>`.

## 5. Apply Tasks

1. Fetch apply instructions inside `<repo>`:
   ```text
   openspec instructions apply --change "<change-name>" --json
   ```
2. Check the returned `state`:
   - `blocked`: stop, list missing required artifacts, and offer to finish them first.
   - `all_done`: report that all tasks are complete and hand off to `/spec-finish`.
3. Read every file listed in `contextFiles` (resolved relative to `<repo>/`; do not assume fixed filenames).
4. Implement unchecked tasks (`- [ ]`) sequentially, updating each completed task to `- [x]`.

## 6. Finalize / Archive Change

1. Verify all tasks in `openspec/changes/<change-name>/tasks.md` are marked `- [x]` and `openspec status --change "<change-name>" --json` reports completion.
2. Archive the change inside `<repo>`:
   ```text
   openspec archive -y "<change-name>"
   ```
3. If `openspec archive -y` fails, perform the manual fallback inside `<repo>`:
   - Sync delta specs from `openspec/changes/<change-name>/specs/` into `openspec/specs/` (if present).
   - Move `openspec/changes/<change-name>/` to `openspec/changes/archive/YYYY-MM-DD-<change-name>/` using the current UTC/local ISO date.
4. Record `openspec/changes/archive/YYYY-MM-DD-<change-name>` in the `Archive` field of `PLAN.md` (when linked to a plan).

## 7. Language Rule

Write all OpenSpec artifacts (`proposal.md`, `design.md`, `tasks.md`, and delta specs) exclusively in the language configured by `sdd_language` in `ADD_config.yml`. Keep English technical terms, identifiers, code paths, and abbreviations unchanged.
