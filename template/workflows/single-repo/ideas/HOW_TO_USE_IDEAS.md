# Ideas and New Features (Single-Repo)

This folder stores ideas and implementation plans chronologically. Folder names carry numeric prefixes to preserve creation order. Older ideas may become outdated or even contradict the current codebase — that is expected.

It provides a lightweight pre-SDD layer for **Specification-Driven Development (SDD)** so you can refine ideas, plan iterations, track progress, and preserve the **WHAT** and **WHY** behind changes.

## Folder Structure

```text
ideas/
├── HOW_TO_USE_IDEAS.md          # This guide
├── INDEX.md                     # Registry of all ideas and statuses (maintained by ADD skills)
└── <number_prefix>_<idea_title>/
    ├── IDEA.md                  # Idea description (IDEA.md alone = status `draft`)
    ├── DATA.md                  # (Optional) Research notes, schemas, benchmarks, sample payloads
    └── PLAN.md                  # Implementation plan (created during idea-refine)
```

- **`IDEA.md`**: Created by the developer and refined with AI using `idea-refine` to clarify requirements, edge cases, and trade-offs. Until `PLAN.md` exists, the idea is a `draft`.
- **`DATA.md`**: Optional supporting file with research findings, schemas, benchmarks, or test examples collected during refinement.
- **`PLAN.md`**: Stable filename containing YAML frontmatter and an ordered list of SDD steps.
  - Frontmatter fields:
    - `idea`: must match `<number_prefix>_<idea_title>`.
    - `status`: `ready` | `in_progress` | `done` | `cancelled`.
    - `cancel_reason`: required when `status` is `cancelled`.
  - Step heading: `### Step <plan-id>: <title>` (optionally grouped under `## Phase <N>: <title>`).
  - Required step fields:
    - `ID`: matches `<plan-id>` (e.g., `001.1.a`).
    - `Depends on`: comma-separated step IDs or `—`.
    - `Status`: `pending` | `in_progress` | `done` | `skipped`.
  - Optional / lifecycle step fields:
    - `Archive`: relative path to the completed/archived SDD spec.
    - `PR`: pull request URL (optional in single-repo because `PLAN.md` is updated before push).
    - `Reason`: required when `Status` is `skipped`.
    - `Notes`: concise implementation notes, trade-offs, or follow-ups.

## Single-Step vs Multi-Step Ideas

- **Single-step (most common)**: One working branch handles the entire lifecycle (`idea-refine` -> `spec-start` -> `spec-apply` -> optional `spec-iterate` -> `spec-finish`). Even for a single-step idea, `idea-refine` creates a minimal 1-step `PLAN.md` referencing `IDEA.md` so `ideas/INDEX.md` stays uniform.
- **Multi-step (optional for larger ideas)**: `idea-refine` groups work into multiple steps or phases. There are **no** separate `idea/*` or `plan/*` branches — the first step runs on the branch created for the idea (or its step branch), and each subsequent step runs in its own feature branch and updates `PLAN.md` and `ideas/INDEX.md` directly in that same branch.

## Language & Maintenance Rules

- **Structural markers** in `PLAN.md` (`## Phase`, `### Step`, field names, and status enums) and table headers in `ideas/INDEX.md` MUST remain in **English**.
- **Prose content** in `IDEA.md`, `DATA.md`, and `PLAN.md` is written in the language configured by `sdd_language` in `ADD_config.yml` (keeping English technical terms and identifiers).
- **Idea numbering & collision guard**: Before assigning the next `<number_prefix>`, inspect existing folders in `ideas/` on `origin/<release_branch>` (if remote exists) and any open remote/local idea branches. If parallel work claims the same numeric prefix before merge, renumber the unmerged folder, `PLAN.md` `idea` / step IDs, and `ideas/INDEX.md`.
- **`Completed Phases` column format**: Use `—` (when `draft` or no phases exist), `— (of N)` (no phases completed yet), `1, 2 (of N)` (completed phase numbers), or `all (N/N)`. A phase is completed when every step in it is `done` or `skipped` with at least one `done` (a phase with all steps `skipped` is not counted as completed).
- **Lifecycle actions (`cancel`, `skip`, `abort`)**: To cancel an idea (requiring `cancel_reason`), skip a step (requiring `Reason`), or abort an unfinished `spec-start`, use `idea-continue` (see its **Lifecycle Actions** section).
- **`ideas/INDEX.md` consistency**: ADD skills (`idea-refine`, `spec-start`, `spec-iterate`, `spec-finish`, `idea-continue`) update `ideas/INDEX.md` directly without requiring external build tools or scripts. Before writing `ideas/INDEX.md`, verify:
  - Every `<num>_<title>` folder contains `IDEA.md` (title taken from its first `# ` heading, falling back to the folder name).
  - If `PLAN.md` is missing -> status is `draft`, completed phases is `—`.
  - If `PLAN.md` exists -> frontmatter `idea` matches the folder name, step IDs are unique and dependencies exist without self-references, `skipped` steps have `Reason`, and frontmatter `status` matches step statuses (`ready` when all `pending`, `done` when all `done`/`skipped` with at least one `done`, `cancelled` with `cancel_reason` when cancelled or all `skipped`, otherwise `in_progress`).
