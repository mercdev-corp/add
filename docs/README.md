# ADD Technical Documentation

Welcome to the technical documentation for **ADD (AI-Driven Development)** — a programming- and human-language-agnostic planning and orchestration layer built on top of Specification-Driven Development (SDD).

For a high-level introduction, see the root [README.md](../README.md). To install or update ADD in a project, follow [APPLY.md](../APPLY.md).

## Documentation Map

| Guide | Contents |
| :--- | :--- |
| [architecture.md](./architecture.md) | Core principles, design invariants, `ADD_config.yml` reference, `ideas/` & `PLAN.md` data model, status lifecycles, and `APPLY.md` install/update/onboarding flows. |
| [workflows.md](./workflows.md) | Single-repo vs multi-repo comparison, branching models, repository isolation, `manifest.yml` & releases, `spec-iterate` 3-level triage, and `idea-continue` resumption logic. |
| [skills-reference.md](./skills-reference.md) | Master matrix, handoff graph, and complete specification (inputs, reads, execution steps, outputs, guardrails) for all 7 ADD skills. |
| [sdd-and-ci.md](./sdd-and-ci.md) | The 7-section SDD adapter contract, all 5 built-in adapters (`openspec`, `spec-kit`, `kiro`, `tessl`, `generic`), native CI presets (`github`, `gitlab`, `bitbucket`), and versioning modes. |
| [howto-single-repo.md](./howto-single-repo.md) | End-to-end walkthrough of a hypothetical single-repo project (`taskflow-api`): setup, single-step idea, multi-step idea, context recovery, ad-hoc fix, and updates. |
| [howto-multi-repo.md](./howto-multi-repo.md) | End-to-end walkthrough of a hypothetical multi-repo product (`shoppulse`): root setup, cross-repo planning, child bootstrap, parallel steps, `release-cut`, rollback, and hotfix. |

## Related Repository Files

| File | Purpose |
| :--- | :--- |
| [README.md](../README.md) | High-level project overview and quick start. |
| [APPLY.md](../APPLY.md) | Agent protocol for installation, multi-agent onboarding, and safe updates. |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Invariants and checklists for extending SDD adapters, CI presets, skills, config keys, and workflows. |
| [CHANGELOG.md](../CHANGELOG.md) | Version history and sequential `Agent Upgrade Steps` for upgrading existing ADD installations. |
| [AGENTS.md](../AGENTS.md) | Maintainer rules for developing the ADD framework repository itself. |
| [template/ADD_config.yml](../template/ADD_config.yml) | Canonical configuration template (`snake_case` keys). |
| [template/AGENTS.md](../template/AGENTS.md) | Selectable default agent rules installed into target projects. |

## Where to Start

| Role / Goal | Recommended Reading Order |
| :--- | :--- |
| **First-time setup in a project** | [README.md](../README.md) -> [APPLY.md](../APPLY.md) -> [architecture.md](./architecture.md) |
| **Single-repo developer** | [howto-single-repo.md](./howto-single-repo.md) -> [workflows.md](./workflows.md) -> [skills-reference.md](./skills-reference.md) |
| **Multi-repo architect / lead** | [howto-multi-repo.md](./howto-multi-repo.md) -> [workflows.md](./workflows.md) -> [sdd-and-ci.md](./sdd-and-ci.md) |
| **SDD or CI/CD administrator** | [sdd-and-ci.md](./sdd-and-ci.md) -> [architecture.md](./architecture.md) |
| **ADD framework contributor** | [CONTRIBUTING.md](../CONTRIBUTING.md) -> [architecture.md](./architecture.md) -> [skills-reference.md](./skills-reference.md) |

## System Overview

```mermaid
flowchart TD
    Config["ADD_config.yml (Runtime Config)"] --> Skills["ADD Skills (.agents/skills/)"]
    Rules["AGENTS.md (Project & Workflow Rules)"] --> Skills
    SDD["SDD Adapter (.agents/add/sdd.md)"] --> Skills
    Ideas["ideas/ (IDEA.md, DATA.md, PLAN.md, INDEX.md)"] <--> Skills
    Skills --> Specs["SDD Artifacts (in target repo)"]
    Skills --> Git["Git Branches & Commits"]
    Git --> CI["Optional Native CI Preset (Auto-PR / Merge / Auto-Tag)"]
    CI --> Remote["Git Platform (GitHub / GitLab / Bitbucket)"]
```

- **Configuration and rules** (`ADD_config.yml`, `AGENTS.md`) drive runtime behavior without rewriting skill files.
- **Ideas and plans** (`ideas/`) preserve high-level intent (**WHAT** and **WHY**) and step-by-step progress across sessions.
- **Skills** orchestrate transitions between planning, SDD execution, verification, git operations, and releases.
- **The SDD adapter** (`.agents/add/sdd.md`) isolates ADD from tool-specific commands and folder layouts.
- **Optional CI presets** automate PR/MR creation, approval-gated merging, and version tagging natively inside the git platform's CI runner.
