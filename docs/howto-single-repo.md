# How-To: Single-Repo Project (`taskflow-api`)

This step-by-step walkthrough demonstrates ADD in a hypothetical single-repo project: **`taskflow-api`**, a Python FastAPI task management service hosted on GitHub using **OpenSpec**, `semver`, and the **`github-auto-pr-merge-tag`** CI preset.

For background concepts, see [workflows.md](./workflows.md), [skills-reference.md](./skills-reference.md), and [sdd-and-ci.md](./sdd-and-ci.md).

---

## Scenario 0: Installing ADD via `APPLY.md`

### 1. Trigger Installation
Open your AI agent inside the existing `taskflow-api` repository and prompt:

```text
Read https://raw.githubusercontent.com/mercdev-corp/add/refs/heads/main/APPLY.md and follow instructions to apply ADD framework in this project.
```

### 2. Project Detection & Questionnaire
The agent classifies the repo as **State 2a** (non-empty, without ADD or SDD) and creates working branch `add_apply_v0.8`. Confirming detected defaults:

| Question | Answer |
| :--- | :--- |
| `sdd_language` | `english` |
| `sdd_framework` | `openspec` |
| `structure` | `single-repo` |
| `release_branch` | `main` (detected) |
| `git_platform` | `github` (detected from `origin`) |
| `versioning` | `semver` |
| `ci_preset` | `github-auto-pr-merge-tag` |
| Default `AGENTS.md` sections | All 5 optional sections enabled |

### 3. Resulting Configuration & Layout
Generated `ADD_config.yml`:

```yaml
add_version: v0.8
structure: single-repo
sdd_framework: openspec
sdd_language: english
release_branch: main
git_platform: github
versioning: semver
ci_preset: github-auto-pr-merge-tag
ci_reusable_repo: ""
skills_root: .agents/skills
agent_skill_links: []
managed_skills:
  - idea-refine
  - idea-continue
  - spec-start
  - spec-apply
  - spec-iterate
  - spec-finish
```

Installed files on `add_apply_v0.8`:

```text
taskflow-api/
├── ADD_config.yml
├── AGENTS.md
├── .github/workflows/
│   ├── ci.yml                        # Updated with pytest / ruff checks
│   ├── reusable-auto-pr.yml
│   ├── reusable-auto-merge.yml
│   └── reusable-auto-tag.yml
├── .agents/
│   ├── add/sdd.md                    # OpenSpec adapter
│   └── skills/                       # 6 single-repo ADD skills
├── openspec/                         # Initialized via `openspec init`
└── ideas/
    ├── HOW_TO_USE_IDEAS.md
    └── INDEX.md                      # Empty registry table
```

Enable **Settings -> Actions -> General -> Workflow permissions** (**Read and write permissions** + **Allow GitHub Actions to create and approve pull requests**). The agent commits `add_apply_v0.8` and asks whether to push or merge locally; merge it into `main`.

---

## Scenario 1: Single-Step Idea End-to-End

### 1. Create `IDEA.md`
Create `ideas/001_health_metrics/IDEA.md`:

```markdown
# Health and Metrics Endpoint

Add a lightweight `/health` endpoint for readiness checks and a `/metrics`
endpoint exposing request count and latency for Prometheus scraping.
```

### 2. Refine (`/idea-refine 001`)
Prompt: `/idea-refine 001`

What the agent does:
1. Sees current branch is `main` (`release_branch`) -> creates `feat/001_health_metrics`.
2. Reads `AGENTS.md`, `README.md`, and `app/main.py`.
3. Asks clarifying questions (e.g., separate `/health` vs `/ready`, auth requirement on `/metrics`, histogram buckets).
4. Updates `ideas/001_health_metrics/IDEA.md` with your answers.
5. Creates minimal 1-step `ideas/001_health_metrics/PLAN.md`:

```markdown
---
idea: 001_health_metrics
status: ready
---

# Implementation Plan

### Step 001.1.a: Add /health and /metrics endpoints
- **ID**: `001.1.a`
- **Depends on**: `—`
- **Status**: `pending`
- **Goal**: Expose health check and Prometheus metrics endpoints.
- **Scope**: See `IDEA.md`.
- **Acceptance criteria**: `/health` returns 200 JSON; `/metrics` returns Prometheus text format with request counters and latency histograms; tests pass.
- **Start command**: `/spec-start 001.1.a health-metrics`
```

6. Updates `ideas/INDEX.md`:

```markdown
| Idea | Title | Status | Completed Phases | Docs |
| :--- | :--- | :--- | :--- | :--- |
| `001_health_metrics` | Health and Metrics Endpoint | `ready` | — | [IDEA.md](./001_health_metrics/IDEA.md), [PLAN.md](./001_health_metrics/PLAN.md) |
```

### 3. Start Spec (`/spec-start 001.1.a health-metrics`)
Prompt: `/spec-start 001.1.a health-metrics`

What the agent does:
1. Stays on `feat/001_health_metrics` (matches the idea).
2. Runs `openspec new change "health-metrics"` and generates `proposal.md`, `design.md`, and `tasks.md` in `english`.
3. Adds plan metadata near the top of `openspec/changes/health-metrics/proposal.md`:
   ```markdown
   - Plan: ./ideas/001_health_metrics/PLAN.md
   - Plan-ID: 001.1.a
   ```
4. Verifies `.github/workflows/ci.yml` has real checks (`pytest`, `ruff`) and no `# TODO`.
5. Updates `PLAN.md` (`status: in_progress`, step `Status: in_progress`) and `ideas/INDEX.md`.

### 4. Implement (`/spec-apply health-metrics`)
Prompt: `/spec-apply health-metrics`

What the agent does:
- Verifies branch is not `main`.
- Implements each task from `openspec/changes/health-metrics/tasks.md` sequentially (endpoint handlers, Prometheus middleware, unit & integration tests, `README.md` endpoint docs).
- Checks off tasks `- [ ]` -> `- [x]`.
- Leaves changes uncommitted and recommends `/spec-iterate` or `/spec-finish`.

### 5. Iterate After Manual Testing (`/spec-iterate`)
You test `/metrics` locally and notice p95 latency buckets are too coarse. Prompt:

```text
/spec-iterate Add finer latency histogram buckets (0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5) for API SLA monitoring.
```

What the agent does:
1. Classifies feedback as **Level 2 — Specification adjustment** (changes observable metric buckets and acceptance criteria).
2. Updates `openspec/changes/health-metrics/design.md` and appends a new task in `tasks.md`.
3. Updates bucket config + tests, runs `pytest`, marks the new task `- [x]`.
4. Leaves everything uncommitted (strict opt-in) and asks whether to commit/push or proceed to `/spec-finish`.

### 6. Finish (`/spec-finish health-metrics`)
Prompt: `/spec-finish health-metrics`

What the agent does:
1. Confirms branch is `feat/001_health_metrics` and zero `- [ ]` tasks remain.
2. Runs full verification suite (`pytest`, `ruff check .`, `mypy .`).
3. Verifies `README.md`, `ci.yml`, and secret hygiene.
4. Archives OpenSpec change: `openspec archive -y "health-metrics"` -> `openspec/changes/archive/2026-12-30-health-metrics`.
5. Updates `PLAN.md` (`Status: done`, `Archive: openspec/changes/archive/2026-12-30-health-metrics`, frontmatter `status: done`) and `ideas/INDEX.md`.
6. Commits (`feat: add health and Prometheus metrics endpoints`, no AI trailer) and runs `git push -u origin HEAD`.
7. Polls for the auto-PR created by `reusable-auto-pr.yml`, watches checks (`gh pr checks --watch`), and reminds you to review and comment `/approve`.
8. After you comment `/approve`, `reusable-auto-merge.yml` squash-merges PR -> deletes branch -> creates tag **`v0.1.0`** (minor bump for `feat*`).

---

## Scenario 2: Multi-Step Idea & Context Recovery

### 1. Plan Split Across Phases
For `ideas/002_jwt_auth/IDEA.md`, `/idea-refine 002` creates a 2-phase, 3-step `PLAN.md`:

| Phase | Step ID | Depends on | Change Name | Branch |
| :--- | :--- | :--- | :--- | :--- |
| Phase 1: Foundations | `002.1.a` | `—` | `jwt-token-utils` | `feat/002_jwt_auth` (reused from refine) |
| Phase 1: Foundations | `002.1.b` | `—` | `user-auth-model` | `feat/002.1.b/user-auth-model` |
| Phase 2: Integration | `002.2.a` | `002.1.a, 002.1.b` | `auth-middleware` | `feat/002.2.a/auth-middleware` |

After merging `002.1.a` into `main`, switch to `main`, pull, and run `/spec-start 002.1.b user-auth-model` — `spec-start` creates `feat/002.1.b/user-auth-model` from `origin/main` and updates `PLAN.md` on that branch.

### 2. Switching Chat Sessions (`/idea-continue`)
Midway through `002.1.b` (3 of 6 tasks done), you close your terminal and open a new session the next day. Prompt:

```text
/idea-continue
```

What the agent does:
1. Reads `ideas/INDEX.md` -> finds exactly **one** `in_progress` idea (`002_jwt_auth`), auto-selects it.
2. Reads `PLAN.md`, `git rev-parse --abbrev-ref HEAD` (`feat/002.1.b/user-auth-model`), and `openspec list --json` (`user-auth-model`: `3/6`).
3. Skips network calls because local state unambiguously identifies the next step.
4. Prints a concise summary and **auto-resumes** via `/spec-apply user-auth-model` from Task 4/6.

When `002.2.a` completes, `ideas/INDEX.md` shows `Completed Phases: all (2/2)` and `Status: done`.

---

## Scenario 3: Ad-Hoc Bugfix (No `PLAN.md`)

For a quick production bug without creating an idea folder:

1. From `main`, prompt: `/spec-start Fix timezone parsing crash when ISO timestamp ends with Z`
   - Creates `fix/timezone-parsing` from `origin/main`.
   - Generates OpenSpec artifacts without `Plan` / `Plan-ID` metadata.
   - Skips `PLAN.md` and `ideas/INDEX.md` updates.
2. Run `/spec-apply timezone-parsing` -> implements fix + regression test.
3. Run `/spec-finish timezone-parsing` -> archives change, commits (`fix: handle trailing Z in ISO timestamps`), pushes, auto-PR opens -> `/approve` -> auto-tags **`v0.1.1`** (patch bump).

---

## Scenario 4: Updating ADD & Onboarding a Second Agent

- **Upgrade (State 3)**: When a new ADD release is published, re-run the `APPLY.md` prompt. The agent compares `add_version` against `VERSION`, creates `add_apply_<new_version>`, prompts only for new `ADD_config.yml` keys, updates `managed_skills`, `HOW_TO_USE_IDEAS.md`, and `.agents/add/sdd.md` without touching `ideas/INDEX.md` or custom skills, and asks to push or merge.
- **Second agent (State 4)**: Open a different AI agent in `taskflow-api` and run the `APPLY.md` prompt. It detects `ADD_config.yml` exists but skills are not auto-loaded, links (Unix symlink) or copies (Windows fallback, recorded in `agent_skill_links`) the ADD skills from `skills_root` into the second agent's skill directory, then checks for framework updates.
