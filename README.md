# ADD — AI-Driven Development

A programming- and human-language-agnostic framework for structured, maintainable software development with AI agents — targeted at solo developers and small teams who want specification-driven engineering rather than chaotic "vibe coding".

1. **[You]** Describe what you want.
2. **[AI]** Compose and save implementation plan.
3. **[AI]** Compose and save detailed technical specification and concrete tasks for implementation per each plan step.
4. **[AI]** Implement each specification task by task, tracking progress and following best practices.
5. **[AI]** Check resulted changes for issues.

ADD has **[SDD](https://specdriven.ai/) (Specification-Driven Development)** at its core and adds a lightweight planning and orchestration layer above it.

## Table of Contents

- [Why ADD?](#why-add)
  - [Vibe Coding vs ADD](#vibe-coding-vs-add)
  - [How It Works](#how-it-works)
- [Key Features](#key-features)
- [Documentation](#documentation)
- [Installation & Updates](#installation--updates)
- [Workflows](#workflows)
  - [Single-Repo](#single-repo)
  - [Multi-Repo](#multi-repo)
- [Repository Structure](#repository-structure)
- [Extending & Contributing](#extending--contributing)
- [License](#license)

## Why ADD?

SDD tools (OpenSpec, GitHub Spec Kit, Kiro, Tessl, etc.) focus on individual feature specifications. ADD sits one layer higher and connects:

- **Ideas** (`ideas/<num>_<title>/IDEA.md` + optional `DATA.md`)
- **Plans** (`PLAN.md` with statuses, phases, and dependencies)
- **Registry** (`ideas/INDEX.md`, maintained directly by ADD skills — zero runtime dependencies in your project)
- **Execution** (pluggable SDD adapters + cross-platform git/PR workflows for single-repo and multi-repo projects)
- **Continuity** (`idea-continue` restores exact state from plans, git, SDD artifacts, and remote PR/CI when needed)

At the end of implementation, your repository holds a traceable history of **WHAT** was built and **WHY**, helping both humans and AI agents keep future changes aligned with previous decisions.

### Vibe Coding vs ADD

| Aspect | Vibe Coding | ADD |
| :--- | :--- | :--- |
| **Starting point** | One big vague prompt | Your `IDEA.md` refined into concrete steps with your feedback |
| **Ambiguities** | Agent silently guesses | Agent surfaces edge cases and asks before writing code |
| **Execution** | Large chaotic diffs and endless fix loops | Small, spec-driven iterations with tests and checks at every step |
| **Context recovery** | Lost between chat sessions | Restored anytime via `PLAN.md`, specs, git, and `idea-continue` |
| **Long-term history** | Only code diffs remain | Full record of **WHAT** was built and **WHY** for future changes |

### How It Works

```mermaid
flowchart TD
    Idea["Rough Idea (IDEA.md)"] --> Refine["idea-refine: Clarify gaps"]
    Refine --> Plan["Concrete Steps (PLAN.md)"]
    Refine <-->|Quick Q&A| You(["You"])
    Plan --> Step["Per Step: spec-start -> spec-apply -> spec-finish"]
    Step --> Result["Predictable Code + Tests & History"]
```

## Key Features

- **SDD-agnostic adapters**: built-in adapters for **[OpenSpec](https://openspec.dev/)**, **[GitHub Spec Kit](https://github.com/github/spec-kit)**, **[Kiro](https://kiro.dev/)**, **[Tessl](https://tessl.io/)**, and a **generic** template for custom SDD setups (see [SDD Adapters & CI Presets](./docs/sdd-and-ci.md)).
- **Single-repo and multi-repo workflows**: tailored templates mirroring target repository layouts (`ideas/` + `.agents/skills/`).
- **Human-language agnostic**: structural markers stay in English while prose (`IDEA.md`, `DATA.md`, `PLAN.md`, and SDD specs) follows `sdd_language` in `ADD_config.yml`.
- **Configurable agent rules**: during setup, accept all default rules from [template/AGENTS.md](./template/AGENTS.md) or pick specific sections.
- **Platform- and versioning-independent**: configure `git_platform` (`github`, `gitlab`, `bitbucket`, `local`, `other`) and `versioning` (`semver`, `calver`, `branch`, `manual`, `none`) in [template/ADD_config.yml](./template/ADD_config.yml).
- **Optional native CI presets**: opt-in auto-PR/MR, merge gate, and auto-tag workflows for [GitHub Actions](./template/ci/github/README.md), [GitLab CI](./template/ci/gitlab/README.md), and [Bitbucket Pipelines](./template/ci/bitbucket/README.md) (no external webhook servers required; compared in [SDD Adapters & CI Presets](./docs/sdd-and-ci.md)).
- **Cross-platform & zero target dependencies**: works on Linux, macOS, and Windows (no mandatory `Makefile` or Python scripts in user projects; copy fallback recorded when symlinks are unavailable).
- **Safe updates & multi-agent onboarding**: skills are marked with `managed_by: add` and tracked in `ADD_config.yml`, so updates never touch user-authored or SDD skills.

## Documentation

Full technical documentation lives in [docs/](./docs/README.md):

| Guide | What It Covers |
| :--- | :--- |
| [Architecture & Config](./docs/architecture.md) | Core principles, `ADD_config.yml` reference, `ideas/` & `PLAN.md` schemas, status lifecycles, and `APPLY.md` flows |
| [Workflows](./docs/workflows.md) | Single-repo vs multi-repo models, branching, isolation, `manifest.yml`, `spec-iterate`, and `idea-continue` |
| [Skills Reference](./docs/skills-reference.md) | Master matrix, handoff graph, and inputs/outputs/logic/guardrails for all 7 ADD skills |
| [SDD Adapters & CI Presets](./docs/sdd-and-ci.md) | 7-section SDD contract, all 5 adapters, native CI presets, and versioning modes |
| [How-To: Single-Repo](./docs/howto-single-repo.md) | Step-by-step walkthrough for a hypothetical single-repo service (`taskflow-api`) |
| [How-To: Multi-Repo](./docs/howto-multi-repo.md) | Step-by-step walkthrough for a hypothetical multi-repo product (`shoppulse`) |

## Installation & Updates

Open your AI agent in your project folder and prompt it:

```text
Read https://raw.githubusercontent.com/mercdev-corp/add/refs/heads/main/APPLY.md and follow instructions to apply ADD framework in this project.
```

[APPLY.md](./APPLY.md) guides the agent to detect your project state, ask only the relevant setup questions, install or safely update ADD files, and optionally configure SDD, CI automation, and CI dependency vulnerability checks.

## Workflows

The ADD workflow operates at two levels of abstraction — **Idea** and **Specification** — connected by a step-by-step plan (`1 Idea -> 1 Plan -> N Steps -> 1 Specification per step`). For full mechanics and branching rules, see [Workflows](./docs/workflows.md) and the [Skills Reference](./docs/skills-reference.md).

- **Idea (`idea-*` skills)**: the high-level goal, feature, or change you want to build (`IDEA.md`). To deliver it predictably with an AI agent, the work is first clarified and broken down into a concrete multi-step plan (`PLAN.md`). The `idea-*` skills (`/idea-refine`, `/idea-continue`) operate at this level, driving requirements refinement, planning, and overall progress across the entire idea.
- **Specification (`spec-*` skills)**: the detailed, low-level technical description and concrete task list for implementing a single step of `PLAN.md` (managed through your chosen SDD tool). The `spec-*` skills (`/spec-start`, `/spec-apply`, `/spec-iterate`, `/spec-finish`) handle the full implementation lifecycle of one step at a time. A single plan can contain many steps — sequential or parallel — and in complex projects, those steps can span multiple repositories.

### Single-Repo

See the complete walkthrough in [How-To: Single-Repo](./docs/howto-single-repo.md).

1. **Create idea**: describe your idea in `ideas/<num>_<title>/IDEA.md` (e.g., `ideas/001_user_auth/IDEA.md`). More detailed description is better.
2. **Refine (skill `/idea-refine`)**: if currently on `release_branch`, automatically creates a working branch (`feat/<num>_<title>`, `fix/...`, etc.); clarifies requirements during interactive session; updates `IDEA.md`, optionally creates `DATA.md` with collected research data, `PLAN.md`, and `ideas/INDEX.md`.
3. **Start spec (skill `/spec-start`)**: creates SDD artifacts in `sdd_language` and marks the step `in_progress` in `PLAN.md` and `ideas/INDEX.md` (creates a step branch if starting a later step from `release_branch`).
4. **Implement (skill `/spec-apply`)**: executes tasks, writes tests, runs checks, and updates `README.md` when public behavior changes.
  - **Optional development iterations (skill `/spec-iterate`)**: after manual testing or review, applies fixes or refinements while keeping active SDD specs, `PLAN.md`, and `IDEA.md` aligned; commits/pushes only when explicitly requested or confirmed.
5. **Finish (skill `/spec-finish`)**: verifies tasks, checks, `README.md`, and secret hygiene; finalizes/archives the SDD change; marks the step `done` in `PLAN.md` and updates `ideas/INDEX.md` **on the same branch**; commits, pushes, and checks PR/CI if configured.
6. **Resume & next step (skill `/idea-continue`)**: inspects `PLAN.md`, git, SDD state, and remote PR/CI on demand; resumes unfinished work or shows next actions.

### Multi-Repo

See the complete walkthrough in [How-To: Multi-Repo](./docs/howto-multi-repo.md).

Designed for multi-service, microservice, or multi-client systems (such as a backend server, a notification/mailer worker, a web client, and a mobile app) where separate repositories form one product and must evolve in sync. A dedicated **root planning repository** holds only ideas, plans, config, and shared agent skills, letting you coordinate the entire system from one place:

```text
my-product/                           # Root planning repo (ideas, plans, config & shared skills only)
├── ADD_config.yml
├── AGENTS.md                         # Shared rules + Repositories table
├── manifest.yml                      # Project identity & list of child repository URLs
├── .gitignore                        # Excludes all cloned child repo directories below
├── .agents/                          # Shared ADD skills & SDD adapter
├── ideas/                            # Chronological ideas, plans, and INDEX.md
│   └── 001_user_notifications/
│       ├── IDEA.md
│       └── PLAN.md
├── my-product-contracts/             # (gitignored) Shared API schemas & contracts
├── my-product-api/                   # (gitignored) Backend server
├── my-product-mailer/                # (gitignored) Notification / email worker
├── my-product-web/                   # (gitignored) Web client
├── my-product-mobile/                # (gitignored) Mobile app
└── my-product-infra/                 # (gitignored) Deployment & release manifests
```

> **Local workspace & `.gitignore`**: Child repositories are cloned inside the root folder purely for convenience and unified AI context across the whole system. Exclude all child repo directories in the root `.gitignore` — each stays an independent git repository and must not reference sibling folders (`../...`) in code, scripts, or CI.

Workflow steps:

1. **Create idea**: describe your idea for whole project in root repo in `ideas/<num>_<title>/IDEA.md` (e.g., `ideas/007_order_cancellation/IDEA.md`). More detailed description is better.
2. **Refine (skill `/idea-refine`)**:  analyzes affected child repos, creates cross-repo `PLAN.md` (with `Target repo`), and updates `ideas/INDEX.md`.
3. **Start spec (skill `/spec-start`)**: creates a prefixed branch and SDD artifacts inside `<target-repo>`, bootstraps missing base files if needed, and records `in_progress` in root `plan/<plan-id>`.
4. **Implement (skill `/spec-apply`)**: implements tasks inside `<target-repo>` following local rules and repository isolation.
  - **Optional development iterations (skill `/spec-iterate`)**: after manual testing or review, applies fixes or refinements inside `<target-repo>` while keeping active SDD specs and root `PLAN.md`/`IDEA.md` aligned; commits/pushes only when explicitly requested or confirmed.
5. **Finish (skill `/spec-finish`)**: verifies and finalizes `<target-repo>`, pushes, watches PR/CI, and updates root `PLAN.md` and `ideas/INDEX.md` on `plan/<plan-id>` (merge target repo PR **first**, root `plan/...` PR **after**).
6. **Release (skill `/release-cut`)**: verifies tags/dependency compatibility in `manifest.yml` and `PLAN.md` readiness, prepares release/E2E branches, and handles hotfix/rollback procedures.
7. **Resume & next step (skill `/idea-continue`)**: audits root and relevant child repos, checks remote PR/CI/tags only when needed, resumes work or reports merge order and parallel options.

#### Dependencies (`manifest.yml`), Versioning & Releases

- **Manifest-driven dependencies (including root)**: Every repository — including the root planning repo — keeps a `manifest.yml` describing its `project`, `service` role, and remote `reqs` (git URL + optional `tag` or `branch`):
  - **Root repo**: lists all child repositories that make up the system.
  - **Service & client repos**: pin shared contract or library dependencies by `tag` and fetch them from git remotes into a gitignored folder (no `../...` sibling paths).
  - **Infra / release repo**: pins the exact compatible `tag` of every service for a release.
  - **E2E tests repo** *(optional)*: targets the infra `release/<tag>` branch when validating release-specific test changes.
  - See [manifest.md](./template/workflows/multi-repo/.agents/skills/release-cut/references/manifest.md) for the full schema and examples.
- **Versioning**: Git tags are the single source of truth, controlled by `versioning` in `ADD_config.yml` (`semver`, `calver`, `branch`, `manual`, or `none`) as the default — individual repositories in multi-repo mode can override `versioning` in `manifest.yml`, and the root planning repo defaults to `none`. With a built-in CI preset enabled, service repos are auto-tagged on merge into `release_branch`.
- **Release process (`release-cut`)**: Changes roll out in dependency order (`contracts` -> `services` / `clients` -> `infra` + optional `tests`). `release-cut` verifies upstream tags, checks dependency compatibility across each service's `manifest.yml`, confirms the target phase/idea is complete in root `PLAN.md`, opens `release/<tag>` in the infra repo with updated pinned tags (plus optional `test/<tag>` in the E2E repo), gates merge on green CI/E2E checks, and supports fast rollbacks (reverting pinned tags in `manifest.yml`) as well as hotfixes.

## Repository Structure

```text
.
├── APPLY.md                          # Agent instructions for install, onboarding, and updates
├── AGENTS.md                         # Guidelines for developing this repository
├── CONTRIBUTING.md                   # Guide for extending SDD adapters, CI presets, and skills
├── CHANGELOG.md                      # Version history and sequential agent upgrade guide
├── VERSION                           # Current ADD framework version
├── docs/                             # Technical documentation, references, and how-to guides
├── tests/                            # Validation tests for template and docs integrity
└── template/
    ├── ADD_config.yml                # Project config template (snake_case)
    ├── AGENTS.md                     # Selectable default agent rules
    ├── ideas/
    │   └── INDEX.md                  # Empty initial registry template
    ├── workflows/
    │   ├── single-repo/              # Mirrors target repo: ideas/ + .agents/skills/ (6 skills)
    │   └── multi-repo/               # Mirrors root repo: ideas/ + .agents/skills/ (7 skills + refs)
    ├── sdd/                          # Pluggable SDD adapters (openspec, spec-kit, kiro, tessl, generic)
    └── ci/
        ├── github/                   # Optional GitHub Actions auto-PR / auto-merge / auto-tag preset
        ├── gitlab/                   # Optional GitLab CI auto-MR / manual merge / auto-tag preset
        └── bitbucket/                # Optional Bitbucket Pipelines auto-PR / manual merge / auto-tag preset
```

## Extending & Contributing

Want to add a new SDD adapter, CI preset, skill, config field, or workflow structure? Follow [CONTRIBUTING.md](./CONTRIBUTING.md), which lists every invariant, repository path, and checklist so nothing is missed.

If you are using an AI agent inside this repository, prompt it with:

```text
Read ./CONTRIBUTING.md and follow its guidelines to <describe your change, e.g., add a new SDD adapter / add a CI preset for Azure Pipelines / add a new skill>.
```

(When working outside a local clone, point the agent to `https://raw.githubusercontent.com/mercdev-corp/add/refs/heads/main/CONTRIBUTING.md`.)

Before opening a PR, run the validation test suite:

```text
python3 -m unittest discover -s tests -v
```

## License

See [LICENSE](./LICENSE).
