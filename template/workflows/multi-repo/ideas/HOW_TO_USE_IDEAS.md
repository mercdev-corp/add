# Ideas and New Features (Multi-Repo)

This folder in the root planning repository stores cross-repo ideas and implementation plans chronologically. Folder names carry numeric prefixes to preserve creation order. Older ideas may become outdated or contradict the current state — that is expected.

It provides a high-level pre-SDD layer for **Specification-Driven Development (SDD)** across multiple repositories, keeping ideas, execution order, cross-repo dependencies, and decision history in one place.

## Folder Structure

```text
ideas/
├── HOW_TO_USE_IDEAS.md          # This guide
├── INDEX.md                     # Registry of all ideas and statuses (maintained by ADD skills)
└── <number_prefix>_<idea_title>/
    ├── IDEA.md                  # High-level idea description (IDEA.md alone = status `draft`)
    ├── DATA.md                  # (Optional) Research notes, schemas, benchmarks, sample payloads
    └── PLAN.md                  # Step-by-step cross-repo plan (required after refinement)
```

- **`IDEA.md`**: Created in the root repository on branch `idea/<number_prefix>_<idea_title>`, then refined with AI via `idea-refine` to clarify requirements, edge cases, and cross-repo impact. Until `PLAN.md` exists, the idea is a `draft`.
- **`DATA.md`**: Optional supporting document with research findings, draft schemas, benchmarks, or test examples collected during refinement.
- **`PLAN.md`**: Stable filename containing YAML frontmatter and an ordered list of SDD steps across target repositories.
  - Frontmatter fields:
    - `idea`: must match `<number_prefix>_<idea_title>`.
    - `status`: `ready` | `in_progress` | `done` | `cancelled`.
    - `cancel_reason`: required when `status` is `cancelled`.
  - Step heading: `### Step <plan-id>: <title>` (optionally grouped under `## Phase <N>: <title>`).
  - Required step fields:
    - `ID`: matches `<plan-id>` (e.g., `001.1.a`).
    - `Target repo`: repository name listed in the root `AGENTS.md` `## Repositories` table (or root `manifest.yml`).
    - `Depends on`: comma-separated step IDs or `—`.
    - `Status`: `pending` | `in_progress` | `done` | `skipped`.
  - Lifecycle fields:
    - `PR`: target repository PR URL (required once `Status` is `done` when using a remote git platform and a PR URL is available; if CLI/API cannot retrieve it, record `pending-pr-url` and remind the user to fill it in).
    - `Archive`: relative path to the completed/archived SDD spec inside `<target-repo>`.
    - `Reason`: required when `Status` is `skipped`.
    - `Notes`: concise implementation notes, trade-offs, or follow-ups.

## Branching Model

- **Idea refinement**: Done in the root repository on branch `idea/<number_prefix>_<idea_title>` via `idea-refine`, then merged into `release_branch` (see `ADD_config.yml`).
- **Implementation**: Each step runs in its `<target-repo>` on branch `<prefix>/[<plan-id>/]<change-name>` via `spec-start`, `spec-apply`, optional `spec-iterate`, and `spec-finish`.
- **Plan progress tracking**: Step status updates in the root repository happen on branch `plan/<plan-id>` (default per step) or an opt-in shared phase branch `plan/<num>-phase-<N>` when explicitly coordinating tightly coupled parallel steps. `spec-start` pushes `plan/*` immediately so `in_progress` is visible remotely; native CI presets open `plan/*` PRs/MRs as **Draft** until `spec-finish` marks them ready. A root `plan/...` PR MUST be merged **after** the corresponding `<target-repo>` PR is merged.
- Even for a single-step idea, `idea-refine` creates a minimal 1-step `PLAN.md` referencing `IDEA.md` so `ideas/INDEX.md` tracking stays uniform.

## Language & Maintenance Rules

- **Structural markers** in `PLAN.md` (`## Phase`, `### Step`, field names, and status enums) and table headers in `ideas/INDEX.md` MUST remain in **English**.
- **Prose content** in `IDEA.md`, `DATA.md`, and `PLAN.md` is written in the language configured by `sdd_language` in `ADD_config.yml` (keeping English technical terms and identifiers).
- **Idea numbering & collision guard**: Before assigning the next `<number_prefix>`, inspect existing folders in `ideas/` on `origin/<release_branch>` (if remote exists) and any open remote/local `idea/*` branches. If parallel work claims the same numeric prefix before merge, renumber the unmerged folder, `PLAN.md` `idea` / step IDs, and `ideas/INDEX.md`.
- **`Completed Phases` column format**: Use `—` (when `draft` or no phases exist), `— (of N)` (no phases completed yet), `1, 2 (of N)` (completed phase numbers), or `all (N/N)`. A phase is completed when every step in it is `done` or `skipped` with at least one `done` (a phase with all steps `skipped` is not counted as completed).
- **Lifecycle actions (`cancel`, `skip`, `abort`)**: To cancel an idea (requiring `cancel_reason`), skip a step (requiring `Reason`), or abort an unfinished `spec-start`, use `idea-continue` (see its **Lifecycle Actions** section).
- **`ideas/INDEX.md` consistency**: ADD skills (`idea-refine`, `spec-start`, `spec-iterate`, `spec-finish`, `idea-continue`) maintain `ideas/INDEX.md` directly with zero external script dependencies. Before updating `ideas/INDEX.md`, verify:
  - Every `<num>_<title>` folder contains `IDEA.md` (title taken from its first `# ` heading, falling back to the folder name).
  - If `PLAN.md` is missing -> status is `draft`, completed phases is `—`.
  - If `PLAN.md` exists -> frontmatter `idea` matches the folder name, step IDs are unique, `Target repo` matches a known repository, `Depends on` references exist without self-references, `done` steps include `PR` (when remote platform is configured), `skipped` steps include `Reason`, and frontmatter `status` matches step statuses (`ready` when all `pending`, `done` when all `done`/`skipped` with at least one `done`, `cancelled` with `cancel_reason` when cancelled or all `skipped`, otherwise `in_progress`).
