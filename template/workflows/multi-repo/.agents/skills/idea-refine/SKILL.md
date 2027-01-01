---
name: idea-refine
description: Refine an IDEA.md in ./ideas/ for a multi-repo root repository according to HOW_TO_USE_IDEAS.md: analyze affected child repos, ask clarifying questions, update IDEA.md, optionally add DATA.md, create a cross-repo PLAN.md, and refresh ideas/INDEX.md.
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: multi-repo
  version: "1.0"
---

# idea-refine (multi-repo)

Refine and detail an idea in the root planning repository `./ideas/` before starting SDD iterations in target child repositories, following [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).

## Core Rules

- **Pre-SDD stage**: Connects a high-level idea to formal SDD iterations (`spec-start`).
- **Dynamic repository discovery**: Discover child repositories from root `AGENTS.md` (`## Repositories` table) and/or root `manifest.yml`. Never assume hardcoded repo names.
- **Language**: Keep structural markers in `PLAN.md` (`## Phase`, `### Step`, field names, status enums) in English; write prose in `sdd_language` from `ADD_config.yml` (keeping English technical terms).
- **Clarify before locking in**: Do NOT make silent assumptions on ambiguous requirements, contracts, UX, or architecture — present options with `(Recommended)` defaults and ask the user.
- **Root git hygiene**: In the root repository, never edit ideas directly on `release_branch`; use branch `idea/<number_prefix>_<idea_title>`.

## Inputs

Path or identifier of an idea under `./ideas/` (e.g., `./ideas/004_audio_support` or `004`).
If omitted or ambiguous:
1. List subdirectories inside `./ideas/` (ignore `HOW_TO_USE_IDEAS.md` and `INDEX.md`).
2. Ask the user which idea to refine.

## Steps

### 1. Load Configuration, Idea, and Check Root Branch

1. Read `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`).
2. Read root `AGENTS.md` and root `manifest.yml` (if present) to list all project repositories and their roles/aliases.
3. Resolve `./ideas/<number_prefix>_<idea_title>/` and read `IDEA.md`, plus `DATA.md` and `PLAN.md` if present. If assigning a new numeric prefix, check `ideas/` on `origin/<release_branch>` (if remote exists) and open `idea/*` branches to avoid prefix collisions.
4. Check the current branch in the root repo (`git rev-parse --abbrev-ref HEAD`). If it equals `release_branch`, warn the user and propose creating `idea/<number_prefix>_<idea_title>`:
   - Check `git remote`: if `origin` exists and no uncommitted new `IDEA.md` is waiting locally, fetch `origin` and branch from `origin/<release_branch>` (`git checkout --no-track -b "idea/<number_prefix>_<idea_title>" "origin/<release_branch>"`).
   - Otherwise (local-only repo / `git_platform: local` or uncommitted local `IDEA.md`), create the branch locally via `git checkout -b "idea/<number_prefix>_<idea_title>"`.
   - Never discard unrelated dirty files.

### 2. Multi-Repo Analysis and Gap Discovery

Determine which child repositories are affected and inspect only the relevant parts:
1. Read `<target-repo>/AGENTS.md`, `<target-repo>/README.md`, and `<target-repo>/manifest.yml` (for repositories already cloned locally).
2. Analyze affected layers:
   - Shared contracts/schemas (new/changed APIs, backward compatibility, test vectors).
   - Backend services (data models, expand-and-contract migrations, validation, auth, quotas/limits).
   - Frontend/clients (user flows, loading/error/empty states, offline/sync).
   - Infrastructure & E2E tests (env vars/secrets, external services, deployment order, end-to-end checks).
3. Identify architectural conflicts, missing edge cases, error states, and rollout/migration risks.

### 3. Interactive Clarification

If open questions or trade-offs exist:
1. Group questions by topic (Contracts & Data, Backend, UI/UX, Infra/Tests).
2. Provide concrete options with a `(Recommended)` choice and brief trade-offs.
3. Wait for user answers before updating idea documents.

### 4. Update `IDEA.md`

Preserve the author's intent and structure `IDEA.md` with applicable sections:
- Goals and context
- User scenarios and behavior (UI/UX, if applicable)
- API contracts, data model, and migrations
- Edge cases and error handling
- Affected repositories and constraints
- Acceptance criteria

### 5. Create or Update `DATA.md` (Optional)

Create or update `DATA.md` only when substantive research data exists or collected during session (library comparisons, benchmarks, draft schemas, sample payloads). Do not create empty placeholder files.

### 6. Create or Update `PLAN.md`

- For a single-step idea in one repository: create a minimal 1-step `PLAN.md` pointing to `IDEA.md`.
- For multi-repo or multi-iteration ideas: split into phases and steps following dependency rollout order (typically contracts/schemas -> backend/services & clients -> E2E tests & infra/release).

Use this exact structure (English structural markers; prose in `sdd_language`):

```markdown
---
idea: <number_prefix>_<idea_title>
status: ready
---

# Implementation Plan

## Phase 1: <Phase title> (optional for single-step plans)

### Step <plan-id>: <Step title>
- **ID**: `<plan-id>` (e.g., `004.1.a`)
- **Target repo**: `<child-repo-name>`
- **Depends on**: `<plan-id>` or `—`
- **Status**: `pending`
- **Goal**: ...
- **Scope**: ... (for single-step ideas, referencing `IDEA.md` is sufficient)
- **Acceptance criteria**: ...
- **Start command**: `/spec-start <target-repo> <plan-id> <change-name>`
```

Lifecycle fields added later during implementation: `PR`, `Archive`, `Reason` (required when `Status` is `skipped`), `Notes`.

Validate `PLAN.md` consistency per [HOW_TO_USE_IDEAS.md](../../../ideas/HOW_TO_USE_IDEAS.md).

### 7. Refresh `ideas/INDEX.md`

Update `ideas/INDEX.md` directly by scanning all `<num>_<title>` directories in `./ideas/`, sorted alphabetically by directory name:
- Columns: `| Idea | Title | Status | Completed Phases | Docs |`
- `Idea`: `` `<dir_name>` ``
- `Title`: first `# ` heading from `IDEA.md` (escape `|` as `\|`; fall back to directory name)
- `Status`: `` `draft` `` (no `PLAN.md`) or frontmatter `status`
- `Completed Phases`: `—` (no phases), `— (of N)`, `1, 2 (of N)`, or `all (N/N)`
- `Docs`: relative links for existing `IDEA.md`, `DATA.md`, `PLAN.md`

### 8. Summary

Report:
- Clarifications added to `IDEA.md` (and `DATA.md` status).
- `PLAN.md` breakdown and confirmation that `ideas/INDEX.md` is updated.
- Offer to commit and push `idea/<number_prefix>_<idea_title>` (if the user confirms; skip push for local-only repos) and remind them to merge its PR into `release_branch` in the root repo before starting implementation.
- Recommended first `/spec-start <target-repo> <plan-id> <change-name>` command.
