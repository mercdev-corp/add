# Architecture, Principles, and Configuration

This document describes the core architectural principles of **ADD (AI-Driven Development)**, its runtime configuration schema (`ADD_config.yml`), the `ideas/` and `PLAN.md` data model, status lifecycles, and the installation/update/onboarding protocol in [APPLY.md](../APPLY.md).

## 1. Design Philosophy and Core Invariants

ADD sits one layer above Specification-Driven Development (SDD) tools. Instead of replacing OpenSpec, Spec Kit, Kiro, or Tessl, it adds planning, cross-session continuity, repository orchestration, and git/CI conventions.

| Principle | How ADD Enforces It |
| :--- | :--- |
| **Two-level abstraction** | Work follows `1 Idea -> 1 Plan -> N Steps -> 1 SDD Specification per step`. `idea-*` skills manage intent and sequencing; `spec-*` skills manage one implementation step at a time. |
| **Zero target runtime dependencies** | Target projects never require `make`, Python, Node scripts, or external bots to use ADD. Skills read and update `ideas/INDEX.md` and `PLAN.md` directly. |
| **Runtime config over placeholders** | Skill files are static templates copied verbatim. They read `ADD_config.yml` and `.agents/add/sdd.md` at runtime instead of embedding project-specific placeholders. |
| **No project-specific hardcoding** | Repository names, domains, release branches, versioning schemes, and tool hooks are discovered dynamically from `ADD_config.yml`, `AGENTS.md`, and `manifest.yml`. |
| **Cross-platform discipline** | Skills work across Linux, macOS, and Windows: they use `git -C <dir>` rather than shell loops or bash-only subshells (`$(...)`), and expose skills via symlinks on Unix with copy fallback tracked in `agent_skill_links` on Windows. |
| **Safe ownership boundaries** | Every ADD skill declares `metadata.managed_by: add` in YAML frontmatter and is recorded in `managed_skills`. Updates and pruning never delete user-authored or SDD framework skills. |
| **Human-language agnosticism** | Structural markers (`## Phase`, `### Step`, field names, status enums, `INDEX.md` headers) remain in English. Prose in `IDEA.md`, `DATA.md`, `PLAN.md`, and SDD specs uses `sdd_language`, preserving English technical terms and identifiers. |

### Layered Architecture

```mermaid
flowchart TD
    subgraph L1["Layer 1: Intent & Planning"]
        Idea["ideas/&lt;num&gt;_&lt;title&gt;/IDEA.md + DATA.md"]
        Plan["ideas/&lt;num&gt;_&lt;title&gt;/PLAN.md"]
        Index["ideas/INDEX.md"]
    end

    subgraph L2["Layer 2: ADD Orchestration"]
        Cfg["ADD_config.yml"]
        Agents["AGENTS.md"]
        Skills["ADD Skills (idea-*, spec-*, release-cut)"]
    end

    subgraph L3["Layer 3: Pluggable SDD Execution"]
        Adapter[".agents/add/sdd.md (7-section contract)"]
        Tool["SDD Tool (OpenSpec / Spec Kit / Kiro / Tessl / Custom)"]
    end

    subgraph L4["Layer 4: Git & CI Delivery"]
        Git["Branches, Tags, manifest.yml"]
        CI["Native CI Preset (GitHub / GitLab / Bitbucket)"]
    end

    Idea --> Plan
    Plan --> Index
    Cfg --> Skills
    Agents --> Skills
    Skills <--> L1
    Skills --> Adapter
    Adapter --> Tool
    Skills --> Git
    Git --> CI
```

---

## 2. Configuration Reference (`ADD_config.yml`)

The canonical template lives at [template/ADD_config.yml](../template/ADD_config.yml). All keys use `snake_case`.

| Key | Type | Allowed Values | Default | Used By |
| :--- | :--- | :--- | :--- | :--- |
| `add_version` | string | Framework version tag (e.g., `v0.8`) | `v0.8` | [APPLY.md](../APPLY.md) (update & onboarding version checks) |
| `structure` | enum | `single-repo` \| `multi-repo` | `single-repo` | [APPLY.md](../APPLY.md) (selects workflow template directory) |
| `sdd_framework` | enum | `openspec` \| `spec-kit` \| `kiro` \| `tessl` \| `custom` | `openspec` | [APPLY.md](../APPLY.md) (adapter copy & update); read by `idea-refine`, `idea-continue`, `spec-start`, `spec-apply`, `spec-iterate`, `spec-finish` |
| `sdd_language` | string | Free-form language name (e.g., `english`, `russian`, `ukrainian`) | `english` | `idea-refine`, `spec-start`, `spec-apply`, `spec-iterate`, SDD adapters, `AGENTS.md` |
| `release_branch` | string | Git branch name (e.g., `main`, `master`) | `main` | All skills (forbidden direct-edit guard, base branch for branching/fetching), [APPLY.md](../APPLY.md) (CI setup & finalization) |
| `git_platform` | enum | `github` \| `gitlab` \| `bitbucket` \| `local` \| `other` | `github` | `spec-finish`, `idea-continue`, `release-cut` (selects CLI & PR/MR behavior), [APPLY.md](../APPLY.md) (CI preset offer) |
| `versioning` | enum | `semver` \| `calver` \| `branch` \| `manual` \| `none` | `semver` | Default strategy; in `multi-repo`, root defaults to `none` and child repos may override in `manifest.yml`. Read by `release-cut`, `spec-start`/`spec-finish`/`idea-continue` (multi-repo), [APPLY.md](../APPLY.md) |
| `ci_preset` | enum | `none` \| `github-auto-pr-merge-tag` \| `gitlab-auto-mr-merge-tag` \| `bitbucket-auto-pr-merge-tag` \| `custom` | `none` | `spec-start`, `spec-iterate`, `spec-finish`, `idea-continue`, `release-cut` (multi-repo), [APPLY.md](../APPLY.md) |
| `ci_reusable_repo` | string | Full repo path hosting reusable CI workflows (GitHub `owner/repo` or GitLab `group/project`; multi-repo only) | `""` | `spec-start` (multi-repo + `repo-bootstrap.md`), [APPLY.md](../APPLY.md) |
| `skills_root` | path | Relative path where canonical ADD skills live | `.agents/skills` | [APPLY.md](../APPLY.md) (install, update, multi-agent onboarding) |
| `agent_skill_links` | list\<path\> | Extra agent skill destination roots (both Unix symlinks and Windows copied fallback dirs) | `[]` | [APPLY.md](../APPLY.md) (sync on update & onboarding) |
| `managed_skills` | list\<string\> | Skill folder names managed by ADD | `[]` | [APPLY.md](../APPLY.md) (safe update, pruning, and onboarding) |

> **Note**: In `multi-repo` mode, `ADD_config.yml` lives in the root planning repository only. Skills running against child repositories read configuration from the root `ADD_config.yml`; individual repositories may override `versioning` in their `manifest.yml` (or via entry-level `versioning` in root `manifest.yml`).

---

## 3. Ideas & Plans Data Model

### 3.1 Directory Layout

Both workflow structures share the same `ideas/` directory layout (defined in [single-repo HOW_TO_USE_IDEAS.md](../template/workflows/single-repo/ideas/HOW_TO_USE_IDEAS.md) and [multi-repo HOW_TO_USE_IDEAS.md](../template/workflows/multi-repo/ideas/HOW_TO_USE_IDEAS.md)):

```text
ideas/
├── HOW_TO_USE_IDEAS.md          # Guide installed from workflow template (updated on ADD upgrade)
├── INDEX.md                     # Registry of all ideas (seeded once; NEVER overwritten on upgrade)
└── <number_prefix>_<idea_title>/
    ├── IDEA.md                  # Problem statement & refined requirements (alone = status `draft`)
    ├── DATA.md                  # (Optional) Research notes, schemas, benchmarks, sample payloads
    └── PLAN.md                  # YAML frontmatter + ordered SDD steps (created by idea-refine)
```

Numeric prefixes (e.g., `001_user_auth`, `002_jwt_refresh`) preserve chronological creation order. Older ideas may become outdated or contradict current code — that is expected historical context.

**Collision guard**: Before assigning the next `<number_prefix>`, inspect `ideas/` on `origin/<release_branch>` (if remote exists) and open idea/feature branches. If parallel work claims the same prefix before merge, renumber the unmerged folder, `PLAN.md` `idea`/step IDs, and `ideas/INDEX.md`.

### 3.2 `PLAN.md` Schema

`PLAN.md` uses a stable filename containing YAML frontmatter and Markdown step sections.

#### Frontmatter Fields

| Field | Required | Allowed Values / Rule |
| :--- | :--- | :--- |
| `idea` | Yes | Must match `<number_prefix>_<idea_title>` (the parent directory name). |
| `status` | Yes | `ready` \| `in_progress` \| `done` \| `cancelled` |
| `cancel_reason` | Conditional | Required when `status` is `cancelled`. |

#### Step Heading & Fields

Steps use heading `### Step <plan-id>: <title>` and may optionally be grouped under `## Phase <N>: <title>`.

| Field | Requirement | Single-Repo | Multi-Repo | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `ID` | Required | `<plan-id>` (e.g., `001.1.a`) | `<plan-id>` (e.g., `004.1.a`) | Unique within the plan; matches heading. |
| `Target repo` | Multi-repo only | Not used | Required | Must match a repository listed in root `AGENTS.md` (`## Repositories`) or `manifest.yml`. |
| `Depends on` | Required | IDs or `—` | IDs or `—` | Comma-separated step IDs; must exist without self-references. |
| `Status` | Required | `pending` \| `in_progress` \| `done` \| `skipped` | `pending` \| `in_progress` \| `done` \| `skipped` | Lifecycle state of the step. |
| `Goal` | Created by `idea-refine` | Prose in `sdd_language` | Prose in `sdd_language` | Concise objective. |
| `Scope` | Created by `idea-refine` | Prose (may reference `IDEA.md`) | Prose (may reference `IDEA.md`) | Concrete scope boundary. |
| `Acceptance criteria` | Created by `idea-refine` | Prose in `sdd_language` | Prose in `sdd_language` | Verifiable outcome. |
| `Start command` | Created by `idea-refine` | `/spec-start <plan-id> <change-name>` | `/spec-start <target-repo> <plan-id> <change-name>` | Ready-to-run invocation hint. |
| `Archive` | Lifecycle | Optional | Lifecycle | Relative path to completed/archived SDD spec (inside `<target-repo>` for multi-repo). |
| `PR` | Lifecycle | Optional | Required when `Status` is `done` (with remote git platform) | Target repository PR/MR URL. |
| `Reason` | Conditional | Required when `Status` is `skipped` | Required when `Status` is `skipped` | Explanation for skipping the step. |
| `Notes` | Optional | Concise notes | Concise notes | Implementation trade-offs, discoveries, follow-ups. |

### 3.3 `ideas/INDEX.md` Registry Format

Seeded from [template/ideas/INDEX.md](../template/ideas/INDEX.md):

```markdown
# Ideas and Plans Registry

> Maintained automatically by ADD skills (`idea-refine`, `spec-start`, `spec-iterate`, `spec-finish`, `idea-continue`).

| Idea | Title | Status | Completed Phases | Docs |
| :--- | :--- | :--- | :--- | :--- |
```

Skills regenerate the rows directly by scanning all `<num>_<title>` directories in `./ideas/`, sorted alphabetically by directory name:

| Column | Derivation Rule |
| :--- | :--- |
| `Idea` | Directory name in backticks (e.g., `` `001_user_auth` ``). |
| `Title` | First `# ` heading from `IDEA.md` (`\|` escaped as `\|`), falling back to directory name. |
| `Status` | `` `draft` `` when `PLAN.md` is absent; otherwise frontmatter `status`. |
| `Completed Phases` | `—` (`draft` or no phases), `— (of N)`, `1, 2 (of N)`, or `all (N/N)`. A phase is completed when every step is `done` or `skipped` with at least one `done` (all-`skipped` phases are not counted). Defined in both `HOW_TO_USE_IDEAS.md` and `idea-refine`. |
| `Docs` | Relative Markdown links to existing `IDEA.md`, `DATA.md`, and `PLAN.md` files (e.g., `[IDEA.md](./001_user_auth/IDEA.md)`). |

#### Plan Consistency Invariants

Before updating `ideas/INDEX.md`, skills verify:
1. Every `<num>_<title>` folder contains `IDEA.md`.
2. Missing `PLAN.md` maps to status `draft` and completed phases `—`.
3. When `PLAN.md` exists:
   - Frontmatter `idea` matches the folder name.
   - Step `ID` values are unique.
   - All `Depends on` references exist and contain no self-references.
   - In multi-repo, `Target repo` matches a known repository.
   - Every `skipped` step has a `Reason`.
   - In multi-repo, every `done` step has a `PR` URL when a remote platform is configured.
   - Frontmatter `status` matches aggregated step statuses:
     - `ready`: all steps are `pending`.
     - `done`: all steps are `done` or `skipped`, with at least one `done`.
     - `cancelled`: explicitly cancelled or all steps are `skipped` (requires `cancel_reason`).
     - `in_progress`: any other combination.

### 3.4 Status Lifecycles

#### Idea Status (`PLAN.md` frontmatter / `ideas/INDEX.md`)

```mermaid
stateDiagram-v2
    [*] --> draft: Create IDEA.md
    draft --> ready: idea-refine creates PLAN.md (all pending)
    ready --> in_progress: spec-start marks first step in_progress
    in_progress --> done: All steps done/skipped (at least 1 done)
    in_progress --> cancelled: User cancels or all steps skipped (cancel_reason required)
    ready --> cancelled: Cancelled before start (cancel_reason required)
    done --> [*]
    cancelled --> [*]
```

#### Step Status (`PLAN.md` step `Status` field)

```mermaid
stateDiagram-v2
    [*] --> pending: Created by idea-refine
    pending --> in_progress: spec-start
    in_progress --> in_progress: spec-apply / spec-iterate
    in_progress --> done: spec-finish (verified & finalized)
    pending --> skipped: Intentionally skipped (Reason required)
    in_progress --> skipped: Intentionally skipped (Reason required)
    done --> [*]
    skipped --> [*]
```

---

## 4. Installation, Updates, and Multi-Agent Onboarding (`APPLY.md`)

[APPLY.md](../APPLY.md) is the agent-executed lifecycle protocol for installing ADD, upgrading existing installations, and exposing ADD skills to additional AI agents.

### 4.1 Project State Detection Flow

```mermaid
flowchart TD
    Start["Inspect Project Directory"] --> CheckCfg{"ADD_config.yml exists?"}
    CheckCfg -- No --> CheckEmpty{"Empty folder?"}
    CheckEmpty -- Yes --> S1["State 1: Empty folder -> Sec 2 + Sec 3"]
    CheckEmpty -- No --> CheckSDD{"Existing SDD detected?"}
    CheckSDD -- No --> S2a["State 2a: Non-empty, no SDD -> Sec 2 + Sec 3"]
    CheckSDD -- Yes --> S2b["State 2b: Non-empty, with SDD -> Sec 2 + Sec 3 (skip SDD init)"]
    CheckCfg -- Yes --> CheckAgent{"ADD skills discoverable by current agent?"}
    CheckAgent -- Yes --> S3["State 3: Update check -> Sec 4"]
    CheckAgent -- No --> S4["State 4: Onboard agent -> Sec 5 then Sec 4"]
```

### 4.2 Working Branch Isolation (`add_apply_<version>`)

Whenever the target git repository is already initialized and non-empty (has existing commits), Sections 3, 4, and 5 of [APPLY.md](../APPLY.md) enforce:
1. Create and switch to branch `add_apply_<version>` before modifying any file, symlink, or config.
2. Perform all install, update, or onboarding edits exclusively on that branch.
3. Commit all changes on `add_apply_<version>` as the final modification.
4. As the **final action**, ask the user whether to push `add_apply_<version>` to the remote or merge it locally into `release_branch`.

### 4.3 Safe Update and Pruning Protocol (Section 4)

1. Compare local `add_version` against `./VERSION` on the ADD repository's `main` branch. Stop if identical.
2. Ask for user confirmation before upgrading (summarizing notable entries from [CHANGELOG.md](../CHANGELOG.md)).
3. Walk [CHANGELOG.md](../CHANGELOG.md) chronologically (oldest to newest) for every version strictly newer than local `add_version` up to `./VERSION` and execute each version's `Agent Upgrade Steps` alongside the sync steps below.
4. Compare keys in [template/ADD_config.yml](../template/ADD_config.yml) against local `ADD_config.yml`; prompt only for newly introduced keys and never overwrite existing values.
5. Compute the old ADD-managed skill set from `managed_skills` (fallback: local `SKILL.md` frontmatters with `metadata.managed_by: add`).
6. Against `template/workflows/<structure>/.agents/skills/`:
   - **Update** existing ADD-managed skills (including `references/`).
   - **Install** newly added ADD skills.
   - **Remove** obsolete skills **only** if present in the old ADD-managed set. Never delete user-authored or SDD framework skills.
7. Sync changes into every destination root listed in `agent_skill_links` (both Unix symlinks and Windows copied directories: add newly introduced skills and remove obsolete/dangling ADD skills).
8. Overwrite `ideas/HOW_TO_USE_IDEAS.md`; **never** overwrite `ideas/INDEX.md` or any idea folder.
9. Update `.agents/add/sdd.md` from `template/sdd/<sdd_framework>.md` (for `custom`, preserve local edits and show a diff summary if headings changed).
10. If `ci_preset` is a built-in preset, compare installed workflows against `template/ci/<platform>/` and offer a guided update/diff (preserving project test/lint commands, `base_branch`, and `versioning`).
11. Notify the user if `template/AGENTS.md` introduced new optional rule sections; when adding accepted sections, strip template-only `<!-- optional-rule-section -->` markers and the initialization blockquote, and clean any leftover markers in local `AGENTS.md`.
12. Update `add_version` and `managed_skills` in `ADD_config.yml`.

> **Multi-repo install notes (`APPLY.md` Section 3)**: SDD initialization (Step 8) is **skipped** in `multi-repo` mode because SDD lives inside each `<target-repo>` (initialized on first `spec-start`), never in the root planning repository. Root `manifest.yml` (`versioning: none`) and root `.gitignore` entries for cloned child repos are configured by default during setup. For empty repositories (State 1), Step 10 offers an initial commit on `<release_branch>` after `git init`.

### 4.4 Default Agent Rules (`template/AGENTS.md`)

[template/AGENTS.md](../template/AGENTS.md) separates selectable rule sections (marked with `<!-- optional-rule-section -->` directly beneath the `##` heading) from mandatory workflow sections. Both the `<!-- optional-rule-section -->` markers and the initialization blockquote are template-only metadata and are stripped by [APPLY.md](../APPLY.md) when installing or updating a target project's `AGENTS.md`.

| Section | Type | Purpose |
| :--- | :--- | :--- |
| `Code Naming Conventions` | Optional | Extract magic values to named constants; follow language casing conventions. |
| `File Naming and Formatting Conventions` | Optional | Language-standard file naming and mandatory auto-formatting. |
| `Approaches and Patterns` | Optional | Engineering principles (KISS, DRY, TDD, SOLID, GRASP), security audit, performance review. |
| `Testing and Verification` | Optional | Domain-agnostic unit and integration test expectations (modules, services, APIs, UI, or cross-component flows), full suite execution, and pre-commit dependency vulnerability auditing (skippable locally when enforced in CI/CD). |
| `Commits` | Optional | Conventional Commits and logical grouping/squashing. |
| `SDD` | Mandatory | Enforces `sdd_language` from `ADD_config.yml` for all specification artifacts. |
| `ADD Workflow` | Mandatory | No commits to `release_branch`, keep `README.md` current, secret hygiene, `ideas/INDEX.md` sync. |
| `Repositories` | Multi-repo only | Added by [APPLY.md](../APPLY.md) listing root and child repositories, roles, and aliases. |
