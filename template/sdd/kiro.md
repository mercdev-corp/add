# SDD Adapter: Kiro

Installed to `.agents/add/sdd.md` in the target project root. Used by ADD skills to manage Kiro-style specifications without requiring an external CLI.

> **Multi-repo note**: Always keep `.kiro/specs/` inside the target repository directory (never in the root planning repository).

## 1. Detection & Layout

- Initialized when `<repo>/.kiro/specs/` exists (or `<repo>/.kiro/` exists).
- Standard layout:
  - `.kiro/specs/<change-name>/requirements.md` — requirements written in EARS format (`WHEN ... THE SYSTEM SHALL ...`, `IF ... THEN ...`, acceptance criteria).
  - `.kiro/specs/<change-name>/design.md` — architecture, components, interfaces, data model, error handling, and testing strategy.
  - `.kiro/specs/<change-name>/tasks.md` — ordered implementation checklist (`- [ ]` / `- [x]`).
- No external CLI is required; agents read and update the Markdown files directly.

## 2. Initialize

- Ensure `<repo>/.kiro/specs/` exists (create it when proposing the first spec).
- If the repository also uses `.kiro/steering/` files, read them as additional project context.

## 3. Create / Propose Change

1. Choose a kebab-case `<change-name>` and create `<repo>/.kiro/specs/<change-name>/`.
2. Create the three files in order:
   - `requirements.md`: EARS-formatted requirements and acceptance criteria. If linked to a `PLAN.md` step, include near the top (in multi-repo mode, the `Plan` path is relative to the root planning repository, not `<repo>`):
     ```markdown
     - Plan: ./ideas/<idea_dir>/PLAN.md
     - Plan-ID: <plan-id>
     ```
   - `design.md`: technical design covering architecture, affected modules, contracts, edge cases, and test plan.
   - `tasks.md`: discrete, testable `- [ ]` tasks, including test/lint/build verification and `README.md` updates when behavior or commands change.
3. Confirm all three files exist and align with each other before starting implementation.

## 4. List Active Changes & Status

- Scan `<repo>/.kiro/specs/` for subdirectories.
- For each `<change-name>`, check presence of `requirements.md`, `design.md`, and `tasks.md`, and count checked (`- [x]` / `- [X]`) vs unchecked (`- [ ]`) items in `tasks.md`.
- Report progress as `<completed>/<total>`.
- A change is **active** if any of the three files is missing or `tasks.md` contains unchecked items.
- Because Kiro keeps completed specs in place, a directory with all tasks checked (`<M>/<M>`) is still **pending finalization** (valid target for `spec-iterate` and `spec-finish`) if its linked `PLAN.md` step has `Status: in_progress` (or no `Archive` field yet), or if it matches the current working branch.
- Read `Plan` / `Plan-ID` from `requirements.md` when correlating with `PLAN.md`.

## 5. Apply Tasks

1. Verify `requirements.md`, `design.md`, and `tasks.md` all exist. If any file is missing, stop and offer to complete it first.
2. Read all three files (plus any `.kiro/steering/*.md` files if present).
3. If all tasks in `tasks.md` are checked, hand off to `/spec-finish`.
4. Implement unchecked tasks sequentially, marking each completed item `- [ ]` -> `- [x]`.

## 6. Finalize / Archive Change

- Kiro keeps completed specs in place under `.kiro/specs/<change-name>/`.
1. Verify every task in `.kiro/specs/<change-name>/tasks.md` is marked `- [x]`.
2. Record `.kiro/specs/<change-name>` in the `Archive` field of `PLAN.md` (when linked to a plan).

## 7. Language Rule

Write all Kiro spec artifacts (`requirements.md`, `design.md`, `tasks.md`) exclusively in the language configured by `sdd_language` in `ADD_config.yml`. Keep English technical terms, identifiers, code paths, and abbreviations unchanged.
