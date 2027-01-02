# Skills Technical Reference

Every ADD skill resides at `.agents/skills/<skill-name>/SKILL.md` (with optional `references/*.md` files) and declares `metadata.managed_by: add` and `metadata.workflow: single-repo | multi-repo` in YAML frontmatter.

```yaml
---
name: <skill-name>
description: <concise English description>
license: MIT
metadata:
  author: add-framework
  managed_by: add
  workflow: single-repo # or multi-repo
  version: "1.0"
---
```

> **Source files**:
> - Single-repo: `template/workflows/single-repo/.agents/skills/` (6 skills)
> - Multi-repo: `template/workflows/multi-repo/.agents/skills/` (7 skills + 2 reference docs)

---

## 1. Master Skills Matrix

| Skill | Workflows | Inputs | Config Keys Read | Writes | Git Mutations | Remote / PR Actions | Updates `PLAN.md` / `INDEX.md` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [idea-refine](#3-idea-refine) | Single, Multi | Optional idea path/ID | `release_branch`, `sdd_language`, `sdd_framework` | `IDEA.md`, optional `DATA.md`, `PLAN.md`, `INDEX.md` | Single: may create `<prefix>/<num>_<title>`; Multi: proposes `idea/<num>_<title>` | None | Yes (`ready`) |
| [spec-start](#4-spec-start) | Single, Multi | Step ID / task + optional `<change-name>` (Multi: + `<target-repo>`) | `release_branch`, `sdd_language`, `sdd_framework`, `ci_preset` (+ Multi: `ci_reusable_repo`, `versioning`) | SDD artifacts, `PLAN.md`, `INDEX.md` | Creates/reuses working branch (+ Multi: root `plan/<plan-id>` commit) | Single: empty-repo initial push; Multi: pushes root `plan/...` | Yes (`in_progress`) |
| [spec-apply](#5-spec-apply) | Single, Multi | Optional `<change-name>` (Multi: + `<target-repo>`) | `release_branch`, `sdd_language`, `sdd_framework` | Code, tests, `README.md`, SDD checkboxes, optional `Notes` | None (forbidden) | None (forbidden) | Optional `Notes` only |
| [spec-iterate](#6-spec-iterate) | Single, Multi | Feedback + optional `<change-name>`, commit/push flag (Multi: + `<target-repo>`) | `release_branch`, `sdd_language`, `sdd_framework`, `ci_preset` | Code, tests, `README.md`; L2/L3 specs; L3 `PLAN.md`/`IDEA.md`/`DATA.md`/`INDEX.md` | Opt-in only (explicit request/confirmation) | Opt-in only | L3 only (keeps `in_progress`) |
| [spec-finish](#7-spec-finish) | Single, Multi | Optional `<change-name>` (Multi: + `<target-repo>`) | `release_branch`, `git_platform`, `ci_preset`, `sdd_framework` (+ Multi: `versioning`) | Archived/finalized SDD spec, `PLAN.md`, `INDEX.md` | Selective staging, commits & pushes (+ Multi: rebases, commits & pushes root `plan/...`) | Watches PR/CI; Multi marks Draft root PR ready & adds `Depends on` (GitHub/GitLab) | Yes (`done` / `skipped`, recalculates frontmatter) |
| [idea-continue](#8-idea-continue) | Single, Multi | Optional `<idea-ref>` or `cancel` / `skip` / `abort` | `release_branch`, `git_platform`, `ci_preset`, `sdd_framework` (+ Multi: `versioning`) | Lifecycle actions update `PLAN.md` & `INDEX.md` | Delegates (except confirmed lifecycle actions) | On-demand PR/CI/tag checks (Bitbucket UI note) | Yes on `cancel` / `skip` / `abort`; otherwise delegates |
| [release-cut](#9-release-cut) | Multi only | Release scope / idea / phase / `hotfix` / `rollback` | `release_branch`, `git_platform`, `versioning`, `ci_preset` | `<infra-repo>/manifest.yml`, optional `<tests-repo>/manifest.yml` + tests | Creates `release/<tag>`, optional `test/<tag>`, or `hotfix/*` | Pushes branches, watches E2E/CI gates | Read-only readiness check |

## 2. Skill Handoff Graph

```mermaid
flowchart LR
    Refine["idea-refine"] --> Start["spec-start"]
    Start --> Apply["spec-apply"]
    Apply --> Iterate["spec-iterate (optional)"]
    Iterate --> Iterate
    Iterate --> Finish["spec-finish"]
    Apply --> Finish
    Finish -->|"Next step"| Start
    Finish -->|"All steps done (multi-repo)"| Release["release-cut"]
    Continue["idea-continue"] -.-> Refine
    Continue -.-> Start
    Continue -.-> Apply
    Continue -.-> Finish
    Continue -.-> Release
```

---

## 3. `idea-refine`

**Purpose**: Pre-SDD stage that analyzes the codebase, resolves ambiguities interactively, refines `IDEA.md`, optionally writes `DATA.md`, creates `PLAN.md`, and refreshes `ideas/INDEX.md`.

- **Availability**: [single-repo SKILL.md](../template/workflows/single-repo/.agents/skills/idea-refine/SKILL.md) | [multi-repo SKILL.md](../template/workflows/multi-repo/.agents/skills/idea-refine/SKILL.md)

### Expected Inputs
- Path or identifier under `./ideas/` (e.g., `./ideas/001_user_auth` or `001`).
- If omitted or ambiguous: lists subdirectories in `./ideas/` (ignoring `HOW_TO_USE_IDEAS.md` and `INDEX.md`) and asks the user to pick one.

### Preconditions & Context Read
- `ADD_config.yml`: `release_branch`, `sdd_language`, `sdd_framework`.
- `ideas/<num>_<title>/IDEA.md` plus `DATA.md` and `PLAN.md` if present.
- `AGENTS.md`, `README.md`, and relevant source/config files.
- Multi-repo additionally reads root `manifest.yml` and relevant `<target-repo>/AGENTS.md`, `<target-repo>/README.md`, `<target-repo>/manifest.yml`.

### Execution Logic
1. Load config, idea files, and check current branch. Handle release-branch protection (see comparison table below).
2. Analyze affected layers (data model/migrations, backend/API, UI/UX states, config/env, tests, security, performance; plus shared contracts and infra/E2E in multi-repo).
3. Group open questions by topic, provide options with `(Recommended)` defaults and trade-offs, and **wait for user answers**.
4. Update `IDEA.md` preserving author intent (goals, scenarios, data/contracts, edge cases, constraints/non-goals, acceptance criteria).
5. Create/update `DATA.md` only when substantive research data exists (no empty placeholders).
6. Create/update `PLAN.md` using English structural markers and prose in `sdd_language`; validate consistency per `HOW_TO_USE_IDEAS.md`.
7. Regenerate `ideas/INDEX.md` sorted alphabetically by directory name.
8. Print summary with clarifications, plan overview, `INDEX.md` status, and recommended `/spec-start` command.

### Outputs & Side Effects
- Updated `IDEA.md`, optional `DATA.md`, created/updated `PLAN.md` (`status: ready`), refreshed `ideas/INDEX.md`.
- Does **not** initialize SDD, create SDD artifacts, or commit/push automatically.

### Guardrails & Hard Stops
- Do not make silent assumptions on ambiguous requirements, contracts, UX, or architecture.
- Never overwrite or discard unrelated uncommitted changes.
- In multi-repo, never edit ideas directly on root `release_branch`.

### Single-Repo vs Multi-Repo Differences

| Aspect | Single-Repo | Multi-Repo |
| :--- | :--- | :--- |
| **Branch handling** | Creates `<prefix>/<num>_<title>` directly (`breaking/`, `major/`, `feat/`, `fix/`, `hotfix/`, `chore/`, `refactor/`, `docs/`, `test/`). Uses `git fetch origin` + `--no-track` if clean with remote; local `git checkout -b` otherwise. | Warns and proposes creating `idea/<num>_<title>` (from `origin/<release_branch>` when remote exists, or locally when `git_platform: local` / uncommitted `IDEA.md`). Offers to commit/push on confirmation and reminds to merge root PR. |
| **Repo discovery** | Current repository only. | Dynamic discovery from root `AGENTS.md` (`## Repositories`) and/or `manifest.yml`. |
| **`PLAN.md` step fields** | Omits `Target repo`; `Start command` is `/spec-start <plan-id> <change-name>`. | Requires `Target repo`; `Start command` is `/spec-start <target-repo> <plan-id> <change-name>`. |
| **Rollout order** | Single-step default; multi-step optional. | Dependency rollout order (contracts -> backend/clients -> E2E & infra). |

---

## 4. `spec-start`

**Purpose**: Starts a new SDD iteration by verifying dependencies, ensuring a valid working branch, initializing the SDD tool if missing, generating required SDD artifacts in `sdd_language`, and marking the `PLAN.md` step `in_progress`.

- **Availability**: [single-repo SKILL.md](../template/workflows/single-repo/.agents/skills/spec-start/SKILL.md) | [multi-repo SKILL.md](../template/workflows/multi-repo/.agents/skills/spec-start/SKILL.md)
- **Multi-repo reference**: [repo-bootstrap.md](../template/workflows/multi-repo/.agents/skills/spec-start/references/repo-bootstrap.md)

### Expected Inputs
- Single-repo: `PLAN.md` step reference (e.g., `001.1.a`) + optional kebab-case `<change-name>`, OR ad-hoc task description / `<change-name>`.
- Multi-repo: `<target-repo>` (name or alias from root `AGENTS.md` / `manifest.yml`) + step reference OR task description / `<change-name>`.
- Asks clarifying questions if inputs are missing or ambiguous.

### Preconditions & Context Read
- `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`, `ci_preset`; multi-repo also `ci_reusable_repo`, `versioning`).
- `.agents/add/sdd.md` (Sections 1–4 and 7).
- `AGENTS.md`, `README.md`, and relevant `IDEA.md`, `DATA.md`, `PLAN.md`.
- Single-repo checks existing CI workflow for missing file or `# TODO` placeholders when `ci_preset != none`.
- Multi-repo audits child repo baseline files (`AGENTS.md`, `README.md`, `manifest.yml`, build/check entrypoint, CI workflow).

### Execution Logic
1. Load config, context, and resolve canonical branch prefix (`breaking/`, `major/`, `feat/`, `fix/`, `hotfix/`, `chore/`, `refactor/`, `docs/`, `test/`) and kebab-case `<change-name>`.
2. If linked to `<plan-id>`, verify every `Depends on` ID is `done` or `skipped` (warn and confirm if unfinished).
3. Ensure working branch (`<prefix>/<plan-id>/<change-name>` with plan, `<prefix>/<change-name>` ad-hoc).
4. Follow `.agents/add/sdd.md` Sections 1–3 and 7: initialize SDD if missing (confirming interactive prompts), generate artifacts in dependency order in `sdd_language`, add `Plan: ./ideas/<idea_dir>/PLAN.md` and `Plan-ID: <plan-id>` when linked, include verification/test/`README.md`/CI/bootstrap tasks, and confirm readiness via Section 4.
5. If linked to a plan, set step `Status` to `in_progress` (and frontmatter `ready` -> `in_progress`) and refresh `ideas/INDEX.md`.
6. Report branch, SDD init status, artifacts, CI/bootstrap tasks, plan update status, and next command (`/spec-apply`).

### Outputs & Side Effects
- Working branch (and root `plan/<plan-id>` commit/push in multi-repo).
- SDD change folder with required artifacts in `sdd_language`.
- Updated `PLAN.md` and `ideas/INDEX.md` (when linked to a plan).

### Guardrails & Hard Stops
- Stop if unrelated uncommitted changes exist when branching from `release_branch` (or in child repo / root repo in multi-repo).
- Stop and confirm if `Depends on` steps are incomplete.
- In multi-repo, stop and confirm if remote default branch differs from `release_branch`.
- Never write SDD artifacts in the multi-repo root planning repository.

### Single-Repo vs Multi-Repo Differences

| Aspect | Single-Repo | Multi-Repo |
| :--- | :--- | :--- |
| **Branch reuse** | Reuses current non-release branch if it matches the idea/step (e.g., from `idea-refine`). | Fetches `origin` (or branches locally when no `origin` / `git_platform: local`) and checks out `<branch-name>` inside `<target-repo>`. |
| **Empty repo handling** | Ensures initial branch is `<release_branch>`, commits, pushes if remote exists, then branches. | Creates minimal initial commit (e.g., `.gitignore`), pushes `origin <release_branch>` (if remote exists), then branches. |
| **Missing baseline files / CI** | Checks CI workflow for missing/`# TODO` steps only. | Runs full [repo-bootstrap.md](../template/workflows/multi-repo/.agents/skills/spec-start/references/repo-bootstrap.md) checklist and checks existing CI workflows for `# TODO` / outdated commands. |
| **Plan update & git** | Updates `PLAN.md` and `INDEX.md` in place on the same branch (no commit/push). | Switches to/creates root `plan/<plan-id>` (default) or opt-in `plan/<num>-phase-<N>`, updates `PLAN.md`/`INDEX.md`, commits (Conventional Commit), and pushes immediately if `origin` exists (native CI opens `plan/*` PR/MR as **Draft**). |

---

## 5. `spec-apply`

**Purpose**: Implements unchecked tasks of an active SDD change sequentially, writes tests, runs relevant checks, updates `README.md` when needed, and marks completed tasks `- [x]`. Does **not** archive, commit, or push.

- **Availability**: [single-repo SKILL.md](../template/workflows/single-repo/.agents/skills/spec-apply/SKILL.md) | [multi-repo SKILL.md](../template/workflows/multi-repo/.agents/skills/spec-apply/SKILL.md)

### Expected Inputs
- Single-repo: optional `<change-name>`. Auto-selects if exactly `1` active change exists; prompts if multiple; suggests `spec-start` if `0`.
- Multi-repo: optional `<target-repo>` and `<change-name>`. Searches cloned child repos if only `<change-name>` is given; lists repos with active changes if neither is given.

### Preconditions & Context Read
- `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`) and `.agents/add/sdd.md` (Sections 4 and 5).
- `AGENTS.md`, `README.md`, build/test configs, and all context files referenced by the active SDD change.
- Multi-repo also reads [repo-bootstrap.md](../template/workflows/multi-repo/.agents/skills/spec-start/references/repo-bootstrap.md) / [manifest.md](../template/workflows/multi-repo/.agents/skills/release-cut/references/manifest.md) when bootstrapping.

### Execution Logic
1. Resolve active SDD change via `.agents/add/sdd.md` Section 4.
2. Verify current branch is **not** `release_branch`.
3. Follow `.agents/add/sdd.md` Section 5: handle `blocked` (missing artifacts -> stop & offer to complete) or `all_done` (hand off to `spec-finish`). Print brief status summary.
4. For each unchecked task: announce `Task K/M`, implement minimal focused changes, write/update unit/integration tests and run relevant checks, update `README.md` if public behavior changed, mark task `- [x]`.
5. Print completion summary recommending `/spec-iterate` (if manual testing needs adjustments) or `/spec-finish`.

### Outputs & Side Effects
- Implemented code, tests, updated `README.md` (if applicable), checked-off SDD tasks (`- [x]`).
- Optional concise intermediate `Notes` in `PLAN.md` (multi-repo: only on active root `plan/...` branch after confirming clean tree).

### Guardrails & Hard Stops
- **CRITICAL**: Stop immediately if on `release_branch` — never edit directly on it.
- Do **not** archive/finalize SDD change, run `git commit`, or run `git push`.
- Do **not** modify unrelated files outside task scope.
- Stop and ask on ambiguous/missing requirements, spec contradictions, or unresolvable blockers.
- Multi-repo: strict repository isolation (no `../<sibling-repo>` references) and secret hygiene.

### Single-Repo vs Multi-Repo Differences

| Aspect | Single-Repo | Multi-Repo |
| :--- | :--- | :--- |
| **Change discovery** | Scans current repo only. | Scans all locally cloned child repos from root `AGENTS.md` / `manifest.yml`. |
| **Branch check** | `git rev-parse --abbrev-ref HEAD` | `git -C <target-repo> rev-parse --abbrev-ref HEAD` |
| **`PLAN.md` `Notes`** | Optionally appended directly in working tree. | Exception allowed only on active root `plan/...` branch (commit/push only after confirming root tree is otherwise clean). |

---

## 6. `spec-iterate`

**Purpose**: Handles follow-up fixes, refinements, and requirement changes after `spec-apply` and manual testing, classifying feedback into 3 levels to prevent spec drift while keeping commit/push strictly opt-in.

- **Availability**: [single-repo SKILL.md](../template/workflows/single-repo/.agents/skills/spec-iterate/SKILL.md) | [multi-repo SKILL.md](../template/workflows/multi-repo/.agents/skills/spec-iterate/SKILL.md)

### Expected Inputs
- Description of requested fix, refinement, or feedback from testing/review.
- Optional: `<change-name>` (multi-repo: + `<target-repo>`) and/or explicit request to commit and/or push.
- Asks clarifying questions if feedback is ambiguous.

### Preconditions & Context Read
- `ADD_config.yml` (`release_branch`, `sdd_language`, `sdd_framework`, `ci_preset`) and `.agents/add/sdd.md` (Section 4).
- `AGENTS.md`, `README.md`, active change context files, linked `PLAN.md` / `IDEA.md`.

### Execution Logic
1. Load config, resolve active change (`0` -> suggest `spec-start`, `1` -> auto-select, multiple -> prompt; for in-place SDD tools `spec-kit`/`kiro`/`tessl`, changes with all tasks checked matching current branch or `in_progress` `PLAN.md` step are valid targets), verify branch is not `release_branch`.
2. **Triage feedback** (see [workflows.md](./workflows.md#4-post-apply-iteration-model-spec-iterate)):
   - **Level 1**: Implementation-only (code + tests).
   - **Level 2**: Specification adjustment (active SDD artifacts + appended `- [ ]` tasks + code + tests).
   - **Level 3**: Plan / Idea impact (Level 2 + `PLAN.md`, `IDEA.md`/`DATA.md` if changed, `ideas/INDEX.md`).
3. Apply Level 2/3 updates in `sdd_language` (keeping step `Status` as `in_progress`).
4. Implement minimal focused changes, add/update tests, run verification checks, update `README.md` if needed, mark newly added tasks `- [x]`.
5. **Optional commit & push (strict opt-in)**:
   - If explicitly requested: check `git status --porcelain` for secrets/dumps/temp files, create Conventional Commit (no `Co-Authored-By`, no AI mention), push only if explicitly requested and remote exists. With auto-PR `ci_preset`, warn **not** to approve/merge before `spec-finish`.
   - If not explicitly requested: leave uncommitted and ask in the summary.
6. Report branch, change, triage levels, updated files, checks, `README.md`, git status, and next step (`/spec-iterate` or `/spec-finish`).

### Outputs & Side Effects
- Updated code/tests, updated `README.md` (if needed), updated active SDD specs/tasks (L2/L3), updated `PLAN.md`/`IDEA.md`/`DATA.md`/`INDEX.md` (L3).
- Commits/pushes **only** when explicitly requested or confirmed.

### Guardrails & Hard Stops
- **CRITICAL**: Never edit/commit on `release_branch` (root or child repo).
- Never archive/finalize SDD change or mark `PLAN.md` step `done`.
- Never commit/push without explicit opt-in or approve/merge PRs on the user's behalf.
- Stop and warn if secrets, dumps, or temp files are detected before committing.

### Single-Repo vs Multi-Repo Differences

| Aspect | Single-Repo | Multi-Repo |
| :--- | :--- | :--- |
| **Level 3 target** | Edits `./ideas/<idea_dir>/PLAN.md`, `IDEA.md`/`DATA.md`, `INDEX.md` on current branch. | Verifies root branch is not `release_branch` and has no unrelated dirty files before editing root `plan/<plan-id>`. |
| **Commit / push scope** | Single repo only. | `<target-repo>` (and root `plan/...` if Level 3 touched root files). Warns not to merge either PR before `spec-finish`. |
| **Repo isolation** | N/A | Enforces no `../<sibling-repo>` references. |

---

## 7. `spec-finish`

**Purpose**: Finalizes an SDD iteration after verifying all tasks are checked, all checks pass, `README.md` and hygiene are clean; archives/finalizes the SDD change, updates `PLAN.md` and `ideas/INDEX.md`, commits, pushes, and checks PR/CI.

- **Availability**: [single-repo SKILL.md](../template/workflows/single-repo/.agents/skills/spec-finish/SKILL.md) | [multi-repo SKILL.md](../template/workflows/multi-repo/.agents/skills/spec-finish/SKILL.md)

### Expected Inputs
- Single-repo: optional `<change-name>`.
- Multi-repo: optional `<target-repo>` and `<change-name>`.
- Discovers active changes via `.agents/add/sdd.md` and prompts if multiple exist.

### Preconditions & Context Read
- `ADD_config.yml` (`release_branch`, `git_platform`, `ci_preset`, `sdd_framework`; multi-repo also `versioning`) and `.agents/add/sdd.md` (Sections 4 and 6).
- `AGENTS.md` and project build/test configs.

### Execution Logic
1. Verify branch is not `release_branch` and **zero** unchecked tasks (`- [ ]`) remain.
2. Run full project verification suite (tests, lint, typecheck, build, contract validation, and dependency vulnerability audit unless already enforced by CI/CD).
3. Inspect `git status --porcelain` and `git diff --stat origin/<release_branch>...HEAD` (when remote exists). Verify `README.md`, CI workflow `# TODO` placeholders (single-repo) or `repo-bootstrap` completeness (multi-repo), secret hygiene (no `.env*`, tokens, private keys, dumps, temp files), and multi-repo isolation (`../sibling`).
4. Finalize/archive SDD change per `.agents/add/sdd.md` Section 6; record resulting `Archive` path.
5. Update `PLAN.md` (`Status: done` or `skipped` with `Reason`, `Archive`, `Notes`, recalculate frontmatter `status`) and refresh `ideas/INDEX.md` — see timing difference below.
6. Review `git status --porcelain`, stage only change-related files (`git add <paths...>`; stop on unrelated untracked/modified files), create Conventional Commit (no `Co-Authored-By`, no AI mention), and push (`git push -u origin HEAD` if `origin` exists).
7. Platform-aware PR/CI check:
   - `github` + `gh`: poll for auto-PR (up to ~45s for `github-auto-pr-merge-tag`), watch checks (`gh pr checks --watch`), inspect failed logs (`gh run view --log-failed`), remind user how to approve/merge.
   - `gitlab` + `glab`: check auto-MR/pipeline, remind user about `approve_and_merge` / `/merge` / UI merge.
   - `bitbucket`: remind user about auto-PR and manual `Approve & Merge PR` step (when preset enabled) or manual steps.
   - `local` / `other` or CLI unavailable: print manual next steps.
8. Print summary (branch, commit, checks, `README.md`, archive path, plan/index status, push/PR/CI URLs, merge order reminder in multi-repo).

### Outputs & Side Effects
- Archived/finalized SDD change.
- Updated `PLAN.md` and `ideas/INDEX.md` (when linked).
- Commit and push on working branch (plus root `plan/...` commit/push in multi-repo).
- PR/CI status report (and `Depends on: <target-PR-URL>` edited onto root GitHub PR in multi-repo).

### Guardrails & Hard Stops
- **CRITICAL**: Stop if on `release_branch`.
- **CRITICAL**: Stop if any task `- [ ]` remains unchecked — do not finalize, commit, or push.
- **CRITICAL**: Stop if any verification check fails — do not finalize, commit, or push.
- **CRITICAL**: Stop on secrets, dumps, temp files, unignored fetched deps, or `../sibling` references.
- Multi-repo: stop if root working tree has unrelated dirty changes before Step 7; **never** merge root `plan/...` PR before target repo PR.

### Single-Repo vs Multi-Repo Differences

| Aspect | Single-Repo | Multi-Repo |
| :--- | :--- | :--- |
| **Step order** | Updates `PLAN.md`/`INDEX.md` (Step 5) **before** commit & push (Step 6) on the same branch. | Commits & pushes `<target-repo>` (Step 5), checks PR/CI (Step 6), **then** rebases (if needed), updates/commits/pushes root `plan/...` (Step 7). |
| **`PR` field in `PLAN.md`** | Optional (not invented before push). | Set to target repo PR URL when remote platform is configured and URL is available (else `pending-pr-url` placeholder + reminder). |
| **Local-only repo** | Explicitly skips push if no `origin` remote. | Explicitly skips `fetch`/`push` when no `origin` remote / `git_platform: local`. |
| **CI check in Step 3** | Checks existing CI workflow for missing file, `# TODO` placeholders, and command sync. | Checks both existing `<target-repo>` CI workflows (`# TODO` / command sync) and `repo-bootstrap` completeness. |
| **Root PR linking** | N/A | On GitHub (`gh`): `gh pr ready` + `Depends on: <target-PR-URL>` + watch CI. On GitLab (`glab`): `glab mr update --ready` + `Depends on: <target-PR-URL>`. On Bitbucket/no-CLI: reminds user to remove `[DRAFT]` and add `Depends on`. |

---

## 8. `idea-continue`

**Purpose**: Restores exact idea state across sessions from `PLAN.md`, local git, SDD state, and on-demand remote checks, then safely auto-resumes or presents structured options.

- **Availability**: [single-repo SKILL.md](../template/workflows/single-repo/.agents/skills/idea-continue/SKILL.md) | [multi-repo SKILL.md](../template/workflows/multi-repo/.agents/skills/idea-continue/SKILL.md)

### Expected Inputs
- Optional `<idea-ref>` (numeric prefix like `001`, folder name, path, or title substring).
- If omitted: reads `ideas/INDEX.md` and `./ideas/`; auto-selects if **exactly one** idea is `in_progress`; otherwise asks user to pick among unfinished ideas (`in_progress`, `ready`, `draft`).

### Preconditions & Context Read
- `ADD_config.yml` (`release_branch`, `git_platform`, `ci_preset`, `sdd_framework`; multi-repo also `versioning`) and `.agents/add/sdd.md` (Section 4).
- `ideas/<idea_dir>/` (`IDEA.md`, `DATA.md`, `PLAN.md`).
- Multi-repo also reads root `AGENTS.md` / `manifest.yml` and checks unmerged `idea/*` / `plan/*` branches via `git show`.

### Execution Logic
1. Inspect local plan state (classify steps into `done`/`skipped`, `in_progress`, unblocked `pending`, blocked `pending`).
2. Inspect local git & SDD state (no network). If a step is `in_progress` with no active SDD change, inspect the archive/completed path and `Archive` field.
3. Run remote PR/CI/tag checks **on demand only** when local state cannot decide the next step.
4. Print concise status summary and execute the matching scenario from the 4-scenario matrix (Auto-resume / Ask confirmation or choice / Waiting on user or remote / Completed or cancelled) — see [workflows.md](./workflows.md#5-context-recovery-and-resumption-idea-continue).

### Outputs & Side Effects
- Structured status report; delegates edits/commits to the target skill's `SKILL.md` when auto-resuming.

### Guardrails & Hard Stops
- Never edit or commit directly on `release_branch`.
- Never duplicate another skill's checklist — read and follow that skill's `SKILL.md`.
- Never merge PRs or post `/approve` on behalf of the user.
- If a required remote check fails (auth/SSH/network) and local state is insufficient, stop, print exact error and fix suggestion (e.g., `gh auth status`), and wait.

### Lifecycle Actions (Cancel, Skip, Abort)
Both variants of `idea-continue` implement three explicit lifecycle mutations on a non-release branch:
- **Cancel idea**: confirm `cancel_reason`, set frontmatter `status: cancelled` + `cancel_reason`, refresh `ideas/INDEX.md`.
- **Skip step**: confirm `Reason`, set step `Status: skipped` + `Reason`, recalculate frontmatter `status`, refresh `ideas/INDEX.md`.
- **Abort unfinished `spec-start`**: confirm, revert step `Status` to `pending` (and `in_progress` -> `ready` if no other step started), refresh `ideas/INDEX.md`, remove the unmerged SDD change folder, and guide closing/deleting the aborted branch (and Draft root `plan/<plan-id>` PR in multi-repo).

### Single-Repo vs Multi-Repo Differences

| Aspect | Single-Repo | Multi-Repo |
| :--- | :--- | :--- |
| **Repo audit scope** | Current repository only. | Root + `Target repo` of `in_progress` & unblocked `pending` steps + any cloned child repo with matching branch/`Plan-ID`. |
| **Unmerged plan inspection** | Current branch only. | Also inspects `idea/<num>*` and `plan/<num>*` via `git show` (synthesizes multiple concurrent `plan/*` branches and flags conflicting edits). |
| **Auto-resume Scenario 1** | 3 sub-cases (artifacts, tasks, finalize; handles in-place SDD pending finalization). | Adds 4th sub-case: target PR merged, root `plan/...` update unfinished & root tree clean. |
| **Extra confirmation / waiting** | No `release-cut` or parallel option; Bitbucket UI note for remote checks. | Offers `release-cut` when phase/idea is complete; prints merge order + platform trigger hints (`/approve`, `approve_and_merge`/`/merge`, `Approve & Merge PR`) and offers parallel step while waiting. |
| **Remote tag checks** | Not performed. | Fetches tags when a dependency's merge/tag status is unclear or before `release-cut`. |

---

## 9. `release-cut`

**Purpose**: Coordinates multi-repo releases, version tags, `manifest.yml` compatibility, optional E2E test branches, rollbacks, and hotfixes.

- **Availability**: Multi-repo only — [SKILL.md](../template/workflows/multi-repo/.agents/skills/release-cut/SKILL.md)
- **Reference**: [manifest.md](../template/workflows/multi-repo/.agents/skills/release-cut/references/manifest.md)

### Expected Inputs
- Release scope (affected services/repos, related idea or phase, whether E2E tests need updates), OR a `hotfix` / `rollback` request.

### Preconditions & Context Read
- Root `ADD_config.yml` (`release_branch`, `git_platform`, `versioning`, `ci_preset`), root `AGENTS.md` (`## Repositories`), root `manifest.yml`.
- Upstream tags via `git -C <repo> fetch --tags origin <release_branch>` and `manifest.yml` at chosen refs via `git -C <repo> show <ref>:manifest.yml`.
- Target phase/idea `PLAN.md` on root `release_branch` (when releasing an idea or phase).

### Execution Logic (Standard Release)
1. **Pre-flight checks**: confirm repo roles (`contracts -> services/clients -> infra + optional tests`), verify upstream merges & tags, verify shared contract/library compatibility across `manifest.yml` pins, confirm `PLAN.md` steps are `done`/`skipped` and root `plan/...` PRs merged.
2. **Infra release branch**: determine `<release-tag>` per `<infra-repo>`'s effective `versioning` (`manifest.yml` override -> root `manifest.yml` entry -> root `ADD_config.yml`), create `release/<release-tag>` in `<infra-repo>` (from `origin/<release_branch>` when remote exists, else locally), update `<infra-repo>/manifest.yml` pins (`tag`, or `commit` SHA when `versioning: none`), run local checks, check `<infra-repo>/README.md`, commit (Conventional Commit, no `Co-Authored-By`, no AI mention), and push (`origin` if configured). If E2E updates are needed, immediately execute step 3 before gating CI/E2E on the latest `<infra-repo>` commit SHA.
3. **Optional E2E branch**: create `test/<release-tag>` in `<tests-repo>` right after pushing `release/<release-tag>`, pin `branch: release/<release-tag>` for `<infra-repo>` in `<tests-repo>/manifest.yml`, add/update/run tests, commit, push, verify E2E passes.
4. **E2E failure handling**: fix defect in affected service on `fix/...` -> merge PR -> get new tag/commit -> update pin in `<infra-repo>/manifest.yml` -> re-run E2E on new SHA.
5. **Approval, merge & deploy**: ask user to approve/merge `<tests-repo>` PR first (if opened), then `<infra-repo>` release PR -> tag -> CD deploy.

### Hotfix & Rollback Procedures
- **Rollback**: If `<infra-repo>` uses `versioning: branch`, create a new `release/<next-tag>` branch (so auto-tagging triggers on merge); otherwise create `hotfix/rollback-<release-tag>` (or next release branch). Revert `manifest.yml` pins to previous known-good versions, pass smoke/E2E, merge via PR. Requires backward-compatible DB migrations (expand-and-contract).
- **Hotfix**: Branch `hotfix/<short-name>` in affected service from `release_branch` (or deployed tag if diverged), fix + regression test -> `spec-finish`/merge PR -> new tag/commit -> cut next release in `<infra-repo>`.

### Versioning Policy Summary

Effective `versioning` resolves in order: repo's own `manifest.yml` -> entry in root `manifest.yml` -> root `ADD_config.yml` (root planning repo defaults to `none`).

| `versioning` Value | Tag Behavior |
| :--- | :--- |
| `semver` | `vMAJOR.MINOR.PATCH` tags. |
| `calver` | `vYY.M.N` tags (UTC year, month without leading zero, sequential counter). |
| `branch` | Extracted from `release/<tag>` or `test/<tag>` branch name. |
| `manual` | Prompts user for the exact release version/tag string. |
| `none` | No git tags created; release tracked by `commit` SHA pins in `manifest.yml`. |

### `manifest.yml` Schema Reference

| Field | Required | Description |
| :--- | :--- | :--- |
| `project` | Yes | Project identifier (e.g., `my-project`). |
| `service` | Yes | Short role/service name (`root`, `contracts`, `api`, `web`, `infra`, `tests`). |
| `description` | No | Concise summary of the repository's responsibility. |
| `versioning` | No | Optional per-repository override (`semver` \| `calver` \| `branch` \| `manual` \| `none`). |
| `reqs` | No | List of dependencies: required `repo` (git URL), optional `tag`, `branch`, `commit` (SHA pin), and (in root `manifest.yml` only) per-child `versioning` default override. |

### Guardrails & Hard Stops
- Stop on contract/library version mismatch across dependent services' `manifest.yml`.
- Stop and confirm if target `PLAN.md` phase/idea has unfinished steps or unmerged root `plan/...` PRs.
- Warn about expand-and-contract DB migration compatibility before rollbacks.
- Never approve/merge PRs on behalf of the user.
