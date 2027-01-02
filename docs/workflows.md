# Workflows, Branching, and Lifecycle Mechanics

ADD supports two repository topologies — **single-repo** and **multi-repo** — plus a shared post-apply iteration loop (`spec-iterate`) and context recovery workflow (`idea-continue`).

See [skills-reference.md](./skills-reference.md) for the exact step-by-step specification of each skill, and [sdd-and-ci.md](./sdd-and-ci.md) for SDD adapters and CI automation.

## 1. Single-Repo vs Multi-Repo Comparison

| Aspect | Single-Repo | Multi-Repo |
| :--- | :--- | :--- |
| **Topology** | One repository contains code, `ideas/`, `ADD_config.yml`, and `.agents/` | Dedicated root planning repo (`ideas/`, `ADD_config.yml`, `.agents/`, `manifest.yml`) + gitignored child repo clones |
| **Skills installed** | 6 (`idea-refine`, `idea-continue`, `spec-start`, `spec-apply`, `spec-iterate`, `spec-finish`) | 7 (same 6 + `release-cut`) |
| **Planning branch** | Working branch `<prefix>/<num>_<title>` (no `idea/*` or `plan/*` branches) | Root branch `idea/<num>_<title>` |
| **Implementation branch** | Reuses `idea-refine` branch (single/first step) or `<prefix>/<plan-id>/<change-name>` | Child repo branch `<prefix>/[<plan-id>/]<change-name>` |
| **Ad-hoc branch (no plan)** | `<prefix>/<change-name>` | `<prefix>/<change-name>` inside `<target-repo>` |
| **Plan progress branch** | Same branch as the step implementation | Dedicated root branch `plan/<plan-id>` (or `plan/<num>-phase-<N>`) |
| **`PLAN.md` `done` timing** | Updated before commit/push in `spec-finish` (same PR as code) | Updated on root `plan/...` branch **after** child repo commit/push & PR creation |
| **`PR` field in `PLAN.md`** | Optional | Required when `Status` is `done` and a remote platform is configured |
| **PR merge order** | Single PR per step | **Target repo PR first**, root `plan/...` PR **after** |
| **Child repo isolation** | N/A | Strict: zero `../sibling` paths; dependencies declared in `manifest.yml` |
| **Release coordination** | Per-repo tagging on merge (via CI preset or manual) | Dedicated `release-cut` skill coordinating tags, `manifest.yml`, `infra`, and E2E `tests` |

Canonical branch prefixes used by `idea-refine` and `spec-start`: `breaking/`, `major/`, `feat/`, `fix/`, `hotfix/`, `chore/`, `refactor/`, `docs/`, `test/` (use `breaking/` or `major/` for breaking changes so `semver` auto-tagging bumps major).

---

## 2. Single-Repo Workflow

```mermaid
flowchart TD
    Create["Create ideas/&lt;num&gt;_&lt;title&gt;/IDEA.md"] --> Refine["/idea-refine"]
    Refine --> Start["/spec-start"]
    Start --> Apply["/spec-apply"]
    Apply --> Check{"Manual testing or review feedback?"}
    Check -- Yes --> Iterate["/spec-iterate (Levels 1-3)"]
    Iterate --> Check
    Check -- No --> Finish["/spec-finish"]
    Finish --> More{"More steps in PLAN.md?"}
    More -- Yes --> Start
    More -- No --> Done["Idea status: done"]
    Continue["/idea-continue"] -.->|"Inspect & resume"| Refine
    Continue -.-> Start
    Continue -.-> Apply
    Continue -.-> Finish
```

### 2.1 Single-Step vs Multi-Step Ideas

- **Single-step (default)**: One working branch handles the entire lifecycle. `idea-refine` creates `<prefix>/<num>_<title>` (if currently on `release_branch`) and writes a minimal 1-step `PLAN.md` referencing `IDEA.md` so `ideas/INDEX.md` stays uniform. `spec-start` reuses that branch.
- **Multi-step (larger ideas)**: `idea-refine` splits work into phases and steps. There are **no** `idea/*` or `plan/*` branches. The first step runs on the branch created by `idea-refine` (or its own step branch). Each subsequent step starts from `release_branch` on a new `<prefix>/<plan-id>/<change-name>` branch and updates `PLAN.md` and `ideas/INDEX.md` directly inside that same PR.

### 2.2 Stage-by-Stage State Transitions

| Stage | Git Branch Mutation | Files Written | SDD State | `PLAN.md` / `INDEX.md` | Remote / PR |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Create `IDEA.md` | Stay on current branch | `ideas/<num>_<title>/IDEA.md` | None | `draft` (no `PLAN.md`) | None |
| `idea-refine` | If on `release_branch`, create `<prefix>/<num>_<title>` | Updated `IDEA.md`, optional `DATA.md`, new `PLAN.md`, `INDEX.md` | None | `ready`, steps `pending` | None |
| `spec-start` | Stay on matching branch, or create `<prefix>/<plan-id>/<change-name>` from `release_branch` | SDD artifacts, `PLAN.md`, `INDEX.md` | Active, artifacts `done`, tasks `- [ ]` | `in_progress`, step `in_progress` | None (except initial push on empty repo) |
| `spec-apply` | Verify not on `release_branch` | Source code, tests, `README.md`, task checkboxes, optional `Notes` | Tasks `- [ ]` -> `- [x]` | Unchanged (optional `Notes`) | None (no commit/push) |
| `spec-iterate` | Verify not on `release_branch` | Code, tests, `README.md`; specs (L2/L3); `PLAN.md`/`IDEA.md`/`INDEX.md` (L3) | Updated & new tasks `- [x]` (L2/L3) | Updated only on L3 (keeps `in_progress`) | Commit/push only if explicitly requested |
| `spec-finish` | Commit on current branch | Finalized/archived spec, `PLAN.md`, `INDEX.md` | Archived / finalized | Step `done` + `Archive`; idea `done` or `in_progress` | Push; watch PR/CI per `git_platform` / `ci_preset` |

---

## 3. Multi-Repo Workflow

Designed for multi-service or multi-client systems (for example, shared contracts, backend API, worker, web client, mobile app, infra, and E2E tests) that evolve together as separate git repositories.

### 3.1 Workspace Topology and Repository Isolation

```text
my-product/                           # Root planning repository (git)
├── ADD_config.yml                    # Framework config shared across all skills
├── AGENTS.md                         # Shared rules + ## Repositories table
├── manifest.yml                      # Lists all child repository git URLs
├── .gitignore                        # MUST exclude every cloned child repo dir
├── .agents/                          # Shared ADD skills + .agents/add/sdd.md
├── ideas/                            # Cross-repo IDEA.md, DATA.md, PLAN.md, INDEX.md
├── my-product-contracts/             # (gitignored) Independent git repo
├── my-product-api/                   # (gitignored) Independent git repo
├── my-product-web/                   # (gitignored) Independent git repo
├── my-product-infra/                 # (gitignored) Independent git repo
└── my-product-tests/                 # (gitignored) Independent git repo
```

> **Repository Isolation Rule**: Child repositories are cloned inside the root directory strictly for local convenience and unified AI context. Every child directory must be listed in the root `.gitignore`. Each repository stays completely independent — source code, scripts, and CI workflows must **never** reference sibling directories via `../<sibling-repo>`. Dependencies are declared in `manifest.yml` and fetched from their git remotes into a gitignored folder (such as `.deps/` or `vendor/`).

### 3.2 Three-Stream Branching Model

| Stream | Repository | Branch Pattern | Purpose |
| :--- | :--- | :--- | :--- |
| **Idea planning** | Root planning repo | `idea/<num>_<title>` | Refine `IDEA.md`, `DATA.md`, cross-repo `PLAN.md`, and `INDEX.md`. Merged into root `release_branch`. |
| **Implementation** | `<target-repo>` | `<prefix>/[<plan-id>/]<change-name>` | SDD artifacts, code, tests, and local `README.md` for one step. |
| **Plan progress** | Root planning repo | `plan/<plan-id>` (default) or opt-in `plan/<num>-phase-<N>` | Records step `in_progress` (at `spec-start`; pushed immediately with Draft PR/MR), optional L3 changes (`spec-iterate`), and `done` + `PR` + `Archive` (at `spec-finish`, marked ready for merge). |

### 3.3 Full Multi-Repo Iteration Sequence

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant Root as Root Planning Repo
    participant Child as Target Child Repo
    participant CI as Platform PR / CI

    Dev->>Root: Create idea/<num>_<title> & IDEA.md
    Dev->>Root: /idea-refine (creates PLAN.md & updates INDEX.md)
    Dev->>CI: Push & merge root idea/<num>_<title> PR

    Dev->>Child: /spec-start <target-repo> <plan-id> <change>
    Child-->>Child: Fetch origin, create <prefix>/<plan-id>/<change>, init & generate SDD
    Root-->>Root: Create plan/<plan-id>, set step in_progress, commit & push
    Root->>CI: Open root PR as Draft (blocked from premature merge)

    Dev->>Child: /spec-apply (implement tasks, tests, README)
    opt Manual testing / review feedback
        Dev->>Child: /spec-iterate (L1-L3 triage, keep uncommitted unless requested)
    end

    Dev->>Child: /spec-finish (verify, archive SDD, commit & push)
    Child->>CI: Open PR & run CI checks
    Root-->>Root: Rebase if needed, update PLAN.md (done, PR URL, Archive) & INDEX.md, commit & push plan/<plan-id>
    Root->>CI: Mark root PR ready & add Depends on: target PR URL

    Note over Dev,CI: Mandatory Merge Order
    Dev->>CI: 1. Approve & merge Target Child Repo PR (auto-tags if configured)
    Dev->>CI: 2. Approve & merge Root plan/<plan-id> PR
```

### 3.4 Child Repository Bootstrapping (`repo-bootstrap.md`)

When `spec-start` runs in multi-repo mode, it inspects `<target-repo>` for baseline files. Any missing file is planned inside the change's design artifact and added as a **Repository Bootstrap** task block following [repo-bootstrap.md](../template/workflows/multi-repo/.agents/skills/spec-start/references/repo-bootstrap.md):

1. **`AGENTS.md`**: Local-only rules (commands, architecture/layout, code conventions, testing, SDD language reminder) — no duplication of root rules.
2. **`README.md`**: Role, stack, external deps (linking `./manifest.yml`), layout, runnable commands, current behavior.
3. **`manifest.yml`**: Identity (`project`, `service`), `description`, and real `reqs` per [manifest.md](../template/workflows/multi-repo/.agents/skills/release-cut/references/manifest.md).
4. **Build / verification entrypoint**: Standard ecosystem runner (`package.json`, `pyproject.toml`, `go test`, `cargo`, `Taskfile`, or `Makefile`) with real working commands.
5. **CI workflow** *(when `ci_preset != none`)*: Thin caller workflow referencing `ci_reusable_repo` (GitHub/GitLab) or `bitbucket-pipelines.yml` (Bitbucket), recommending a dependency vulnerability audit step where applicable.
6. **`.gitignore`**: Excludes fetched `manifest.yml` deps (`.deps/`, `vendor/`), real secrets (`.env*` while keeping `*.example`), dumps, backups, and build outputs.

### 3.5 `manifest.yml` Dependency Model by Role

Every repository in a multi-repo system keeps a root `manifest.yml` (schema in [manifest.md](../template/workflows/multi-repo/.agents/skills/release-cut/references/manifest.md)):

| Repository Role | Typical `service` Value | What `reqs` Contains |
| :--- | :--- | :--- |
| **Root planning repo** | `root` | All child repositories (defaults to `versioning: none`; may declare per-child `versioning` overrides). |
| **Shared contracts / libs** | `contracts` | Usually empty (or upstream contract repos). |
| **Backend service** | `api`, `mailer`, etc. | Shared contract/library repos pinned by `tag` (or `commit` SHA when `versioning: none`). |
| **Client app** | `web`, `mobile` | Shared contracts only — not directly on backend services. |
| **Infra / release repo** | `infra` | Exact compatible `tag` of every service/client included in the release. |
| **E2E tests repo** *(optional)* | `tests` | Infra repo pinned by `branch: release/<tag>` while validating release-specific tests. |

### 3.6 Release, Hotfix, and Rollback Lifecycle (`release-cut`)

Changes roll out in dependency order:

```mermaid
flowchart LR
    Contracts["1. Contracts / Shared Libs (tag)"] --> Services["2. Services (tag)"]
    Contracts --> Clients["2. Clients (tag)"]
    Services --> Infra["3. Infra release/&lt;tag&gt; (manifest.yml pins)"]
    Clients --> Infra
    Tests["3. Optional E2E test/&lt;tag&gt;"] <--> Infra
    Infra --> Gate["4. Green CI & E2E Gates"]
    Gate --> Merge["5. Merge E2E PR -> Merge Infra PR -> Tag -> CD Deploy"]
```

- **Standard release**: Pre-flight checks (upstream tags, cross-service `manifest.yml` compatibility, `PLAN.md` readiness) -> create & push `release/<tag>` in `<infra-repo>` -> if E2E updates are needed, immediately create & push `test/<tag>` in `<tests-repo>` pointing at `branch: release/<tag>`, then gate CI/E2E on the latest `<infra-repo>` SHA -> fix any E2E defects on service `fix/...` branches and bump pins -> merge E2E PR first, then infra release PR.
- **Rollback**: If `<infra-repo>` uses `versioning: branch`, create a new `release/<next-tag>` branch (so auto-tagging triggers on merge; `branch` mode only matches `release/*` and `test/*`). Otherwise open `hotfix/rollback-<release-tag>` (or next release branch). Revert `manifest.yml` to the previous known-good pinned versions, pass smoke/E2E checks, and merge via PR.
  > **Database caveat**: Code rollback is safe only when migrations are backward-compatible (**expand-and-contract**: never drop active columns or tables in the same release that removes their usage).
- **Hotfix**: Branch `hotfix/<short-name>` in the affected service from `release_branch` (or the deployed tag if diverged), fix with a regression test, finish/merge to obtain a new tag, then cut the next release in `<infra-repo>`.

---

## 4. Post-Apply Iteration Model (`spec-iterate`)

After `spec-apply` completes and the developer performs manual testing or code review, `spec-iterate` prevents **spec drift** by classifying feedback into three levels before editing code:

```mermaid
flowchart TD
    Feedback["Manual testing / review feedback"] --> Triage{"Classify impact"}
    Triage --> L1["Level 1: Implementation-only"]
    Triage --> L2["Level 2: Spec adjustment"]
    Triage --> L3["Level 3: Plan / Idea impact"]

    L1 --> Impl["Update code + tests (+ README if needed)"]
    L2 --> UpdateSpec["Update active SDD artifacts & add tasks"] --> Impl
    L3 --> UpdatePlan["Update PLAN.md, IDEA.md/DATA.md, INDEX.md (root plan/... in multi-repo)"] --> UpdateSpec
    Impl --> OptCommit{"Explicitly asked to commit/push?"}
    OptCommit -- Yes --> Commit["Check secrets -> Conventional Commit -> optional push"]
    OptCommit -- No --> KeepLocal["Leave uncommitted & ask user"]
```

| Level | Trigger | What Gets Updated |
| :--- | :--- | :--- |
| **Level 1 — Implementation-only** | Bugfix, cleanup, refactor, or polish strictly within existing spec requirements | Code and tests (plus `README.md` if public behavior changes) |
| **Level 2 — Specification adjustment** | Behavior, API contract, UX flow, edge case, or acceptance criteria changed | Active SDD artifacts (in `sdd_language`) + appended `- [ ]` tasks marked `- [x]` + code & tests |
| **Level 3 — Plan / Idea impact** | Architectural discovery, changed cross-repo assumption, deferred scope, or altered idea acceptance criteria | Level 2 updates + `PLAN.md` (keeping step `in_progress`), `IDEA.md`/`DATA.md` if changed, and `ideas/INDEX.md` (on root `plan/...` in multi-repo) |

**Strict opt-in commit/push policy**: `spec-iterate` leaves changes uncommitted unless the user explicitly requested committing/pushing in the invocation prompt or confirms afterward. It never archives SDD changes or marks `PLAN.md` steps `done`.

---

## 5. Context Recovery and Resumption (`idea-continue`)

`idea-continue` reconstructs exact idea state across chat sessions using a **local-first, remote-on-demand** strategy:

1. **Local inspection (no network)**: Reads `ADD_config.yml`, `.agents/add/sdd.md`, `PLAN.md` (including unmerged `idea/*` / `plan/*` branches via `git show` in multi-repo), local git branches/status, and SDD active/archived changes.
2. **On-demand remote checks**: Calls platform CLIs (`gh`, `glab`) or `git fetch --tags` only when local state cannot determine the next action (for example, finalized/pushed step, unclear upstream merge/tag status, or all steps done awaiting `release-cut`).
3. **Decision matrix**:

| Scenario | Condition | Action |
| :--- | :--- | :--- |
| **1. Auto-resume** | Safe, unambiguous in-progress state (incomplete SDD artifacts, unchecked tasks on non-release branch, all tasks checked & unfinalized, or in multi-repo: target PR merged while root `plan/...` update is unfinished & clean) | Automatically hand off to the corresponding skill (`spec-start`, `spec-apply`, `spec-finish`). |
| **2. Ask confirmation / choice** | `draft` idea, ready to start a new step (or multiple unblocked steps), ready for `release-cut` (multi-repo), open PR with failing CI, dirty tree on `release_branch`, branch mismatch, or `PLAN.md`/git/SDD drift | Present state and ask the user how to proceed. |
| **3. Waiting on user / remote** | Green PR(s) awaiting approval/merge, or CI still running | Report URL/status and exact merge order (multi-repo: target PR first, root `plan/...` PR after). In multi-repo, offer parallel execution of another independent unblocked `pending` step if available. |
| **4. Completed / cancelled** | Idea status is `done` or `cancelled` | Print final summary (with `cancel_reason` if cancelled) and stop. |

### Lifecycle Actions via `idea-continue`

`idea-continue` also handles three explicit lifecycle mutations (updating `PLAN.md` and `ideas/INDEX.md` on a non-release branch):
- **Cancel idea**: confirm `cancel_reason`, set frontmatter `status: cancelled` + `cancel_reason`.
- **Skip step**: confirm `Reason`, set step `Status: skipped` + `Reason`, recalculate frontmatter `status`.
- **Abort unfinished `spec-start`**: confirm, revert step `Status` to `pending` (and frontmatter `in_progress` -> `ready` if no other step started), remove the unmerged SDD change folder, and guide closing/deleting the aborted branch (and Draft `plan/<plan-id>` PR in multi-repo).
