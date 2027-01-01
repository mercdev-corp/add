---
name: idea-refine
description: Refine an IDEA.md in ./ideas/ for a single-repo project, ensure work happens off the release branch, update IDEA.md, optionally add DATA.md, create PLAN.md, and refresh ideas/INDEX.md.
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: single-repo
  version: "1.0"
---

# idea-refine (single-repo)

Refine and detail an idea in `./ideas/` before starting SDD implementation, following [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).

## Core Rules

- **Pre-SDD stage**: Bridges a raw idea to formal SDD specifications (`spec-start`).
- **Config-driven**: Read `ADD_config.yml` for `release_branch` and `sdd_language`.
- **Language**: Keep structural markers in `PLAN.md` (`## Phase`, `### Step`, field names, status enums) in English; write prose in `sdd_language` (or the language of the existing `IDEA.md` if explicitly requested), keeping English technical terms.
- **Clarify before locking in**: Do NOT make silent assumptions on ambiguous requirements, UX, or architecture — present options with `(Recommended)` defaults and ask the user.
- **No `idea/*` or `plan/*` branches**: In single-repo mode, ideas are refined on a regular working branch (`breaking/`, `major/`, `feat/`, `fix/`, `hotfix/`, `chore/`, `refactor/`, `docs/`, or `test/`).

## Inputs

Path or identifier of an idea under `./ideas/` (e.g., `./ideas/001_user_auth` or `001`).
If omitted or ambiguous:
1. List subdirectories inside `./ideas/` (ignore `HOW_TO_USE_IDEAS.md` and `INDEX.md`).
2. Ask the user which idea to refine.

## Steps

### 1. Load Configuration, Idea, and Check Branch

1. Read `ADD_config.yml` (extract `release_branch`, `sdd_language`, `sdd_framework`).
2. Resolve `./ideas/<number_prefix>_<idea_title>/` and read `IDEA.md`, plus `DATA.md` and `PLAN.md` if present. If assigning a new numeric prefix, check `ideas/` on `origin/<release_branch>` (if remote exists) and open branches to avoid prefix collisions.
3. If git is initialized, check the current branch and working tree:
   - `git rev-parse --abbrev-ref HEAD`
   - `git status --porcelain`
   - If the current branch equals `release_branch`:
     - Choose the most fitting prefix for the idea (`breaking/`, `major/`, `feat/`, `fix/`, `hotfix/`, `chore/`, `refactor/`, `docs/`, or `test/`; use `breaking/` or `major/` for breaking changes so `semver` auto-tagging bumps major).
     - Propose and (with confirmation if unrelated dirty files exist) create a working branch named `<prefix>/<number_prefix>_<idea_title>` from the current HEAD (or `origin/<release_branch>` if clean and remote exists):
       - With clean repo and remote: `git fetch origin` then `git checkout --no-track -b "<prefix>/<number_prefix>_<idea_title>" "origin/<release_branch>"`
       - With local-only repo or uncommitted new `IDEA.md` for this idea: `git checkout -b "<prefix>/<number_prefix>_<idea_title>"`
     - Never overwrite or discard unrelated uncommitted changes.

### 2. Analyze Codebase and Identify Gaps

1. Read `AGENTS.md`, `README.md`, and only the source modules/config relevant to the idea.
2. Check affected areas (data model/migrations, backend/API, UI/UX states, config/env, tests, security, performance).
3. Identify contradictions with existing architecture, missing edge cases, error/empty/loading states, and backward-compatibility concerns.

### 3. Interactive Clarification

If open questions or design trade-offs exist:
1. Group questions by topic (Requirements & Data, Architecture, UI/UX, Operations/Tests).
2. Provide concrete options with a `(Recommended)` choice and brief trade-offs for each.
3. Wait for the user's answers before updating the idea documents.

### 4. Update `IDEA.md`

Preserve the author's original intent and organize `IDEA.md` with applicable sections:
- Goals and context
- User scenarios and behavior (UI/UX, if applicable)
- Data model, interfaces/contracts, and migrations
- Edge cases and error handling
- Constraints and non-goals
- Acceptance criteria

### 5. Create or Update `DATA.md` (Optional)

Create or update `DATA.md` only when substantive research data exists or collected during session (library comparisons, benchmarks, draft schemas, sample payloads). Do not create empty placeholder files.

### 6. Create or Update `PLAN.md`

- For a **single-step idea** (default in single-repo): create a minimal 1-step `PLAN.md` pointing to `IDEA.md` for details.
- For a **larger multi-step idea**: split into ordered phases and steps so each step can ship in its own working branch/PR.

Use this exact structure (English structural markers; prose in `sdd_language`):

```markdown
---
idea: <number_prefix>_<idea_title>
status: ready
---

# Implementation Plan

## Phase 1: <Phase title> (optional for single-step plans)

### Step <plan-id>: <Step title>
- **ID**: `<plan-id>` (e.g., `001.1.a`)
- **Depends on**: `<plan-id>` or `—`
- **Status**: `pending`
- **Goal**: ...
- **Scope**: ... (for single-step ideas, referencing `IDEA.md` is sufficient)
- **Acceptance criteria**: ...
- **Start command**: `/spec-start <plan-id> <change-name>`
```

Lifecycle fields added later during implementation: `Archive`, `PR` (optional), `Reason` (required when `Status` is `skipped`), `Notes`.

Validate `PLAN.md` consistency per [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md) before proceeding.

### 7. Refresh `ideas/INDEX.md`

Update `ideas/INDEX.md` directly by scanning all `<num>_<title>` directories in `./ideas/`, sorted alphabetically by directory name:
- Columns: `| Idea | Title | Status | Completed Phases | Docs |`
- `Idea`: `` `<dir_name>` ``
- `Title`: first `# ` heading from `IDEA.md` (escape `|` as `\|`; fall back to directory name)
- `Status`: `` `draft` `` (no `PLAN.md`) or frontmatter `status`
- `Completed Phases`: `—` (no phases), `— (of N)`, `1, 2 (of N)`, or `all (N/N)`
- `Docs`: relative links for existing `IDEA.md`, `DATA.md`, `PLAN.md` (e.g., `[IDEA.md](./<dir_name>/IDEA.md)`)

### 8. Summary

Report:
- Current working branch (noting if newly created).
- Key clarifications added to `IDEA.md` (and whether `DATA.md` was created/updated).
- Summary of `PLAN.md` (single-step or multi-step) and confirmation that `ideas/INDEX.md` is updated.
- Recommended next step: run `/spec-start <plan-id> <change-name>`.
