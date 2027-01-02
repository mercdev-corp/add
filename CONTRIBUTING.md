# Extending and Contributing to ADD

This guide explains how to extend and modify the **ADD (AI-Driven Development)** framework safely — for both human contributors and AI agents.

## Core Invariants (Never Break These)

- **English only**: Every file in this repository must be written in clear American English. Target projects still generate artifacts in their own `sdd_language`.
- **No project-specific hardcoding**: Never hardcode repository names, domains, custom versioning schemes, or proprietary tool hooks.
- **Zero mandatory runtime dependencies in target projects**: Users should never need `make`, Python, or helper scripts just to use ADD. Skills maintain `ideas/INDEX.md` directly.
- **Cross-platform commands (Linux / macOS / Windows)**: In skills, use `git -C <dir>` instead of shell loops or bash-only subshells (`$(...)`). Expose skills via symlinks on Unix, with copy fallback tracked in `agent_skill_links` for Windows.
- **Target-mirrored template layout**: Files under `template/workflows/<structure>/` and `template/ci/<platform>/` mirror the exact directory paths they occupy in a target repository.
- **Runtime config over placeholders**: Skills read `ADD_config.yml` and `.agents/add/sdd.md` at runtime instead of requiring `APPLY.md` to rewrite skill bodies.
- **Safe ownership marker**: Every ADD skill MUST declare `metadata.managed_by: add` in its YAML frontmatter so updates and pruning in [APPLY.md](./APPLY.md) never touch user-authored or SDD framework skills.

## Repository Map

| Path | Role |
| :--- | :--- |
| [APPLY.md](./APPLY.md) | Agent protocol for install, multi-agent onboarding, and safe updates. |
| [AGENTS.md](./AGENTS.md) | Maintainer workflow rules for this repository. |
| [VERSION](./VERSION) | Current ADD release version (must match `add_version` in config template). |
| [CHANGELOG.md](./CHANGELOG.md) | Version history and sequential `Agent Upgrade Steps` used by [APPLY.md](./APPLY.md). |
| [docs/](./docs/README.md) | Detailed technical documentation, architecture, workflows, skills reference, and how-to guides. |
| [template/ADD_config.yml](./template/ADD_config.yml) | Project configuration template (`snake_case` keys). |
| [template/AGENTS.md](./template/AGENTS.md) | Selectable default agent rules for target projects. |
| [template/ideas/INDEX.md](./template/ideas/INDEX.md) | Empty initial registry template (never overwritten during updates). |
| `template/sdd/` | Pluggable SDD adapters implementing a shared 7-section contract. |
| `template/workflows/single-repo/` | Single-repo layout (`ideas/HOW_TO_USE_IDEAS.md` + 6 `.agents/skills/`). |
| `template/workflows/multi-repo/` | Multi-repo root layout (`ideas/HOW_TO_USE_IDEAS.md` + 7 `.agents/skills/` + refs). |
| `template/ci/` | Optional native CI presets (`github/`, `gitlab/`, `bitbucket/`). |
| [tests/test_framework.py](./tests/test_framework.py) | Stdlib `unittest` integrity checks for the entire repository. |

## Extension Checklists

### 1. Adding a New SDD Adapter

1. Create `template/sdd/<name>.md` implementing all **7 required contract headings** (see [template/sdd/generic.md](./template/sdd/generic.md) and [template/sdd/openspec.md](./template/sdd/openspec.md) as references):
   - `## 1. Detection & Layout`
   - `## 2. Initialize`
   - `## 3. Create / Propose Change`
   - `## 4. List Active Changes & Status`
   - `## 5. Apply Tasks`
   - `## 6. Finalize / Archive Change`
   - `## 7. Language Rule`
2. Update the `sdd_framework` comment in [template/ADD_config.yml](./template/ADD_config.yml).
3. Add `<name>` to the options list in [APPLY.md](./APPLY.md) (Section 2, item 2).
4. Update [README.md](./README.md) (`Key Features` and `Repository Structure`) and [docs/sdd-and-ci.md](./docs/sdd-and-ci.md).
5. Add `<name>.md` to `EXPECTED_SDD_ADAPTERS` in [tests/test_framework.py](./tests/test_framework.py).

### 2. Adding a New CI Preset

1. Create `template/ci/<platform>/` mirroring the exact target repository layout (e.g., `.github/workflows/...`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml`), including a `# TODO` placeholder for project test/lint/build and optional dependency vulnerability audit steps.
2. Add `template/ci/<platform>/README.md` covering:
   - Single-repo vs multi-repo installation (and host/reusable repo setup if supported).
   - Required tokens, scopes, and platform settings.
   - All 4 versioning modes (`semver`, `calver`, `branch`, `none`).
3. Keep automation strictly native to the CI pipeline YAML (no external webhook bots or comment-trigger servers). Prefer POSIX `sh` inside minimal/Alpine containers for portability.
4. Update `ci_preset` (and `ci_reusable_repo` if applicable) comments in [template/ADD_config.yml](./template/ADD_config.yml).
5. Update [APPLY.md](./APPLY.md):
   - Section 2, item 8 (offer the preset when matching `git_platform`).
   - Section 3, item 9 (installation steps and token/settings reminder).
6. Update CI-aware skills and references:
   - `template/workflows/single-repo/.agents/skills/spec-finish/SKILL.md`
   - `template/workflows/single-repo/.agents/skills/idea-continue/SKILL.md`
   - `template/workflows/multi-repo/.agents/skills/spec-finish/SKILL.md`
   - `template/workflows/multi-repo/.agents/skills/spec-start/references/repo-bootstrap.md`
7. Update [README.md](./README.md) (`Key Features` with a link to the new `README.md`, and `Repository Structure`) and [docs/sdd-and-ci.md](./docs/sdd-and-ci.md).
8. Add file-existence and structural tests to [tests/test_framework.py](./tests/test_framework.py), and verify YAML syntax parses cleanly.

### 3. Adding or Modifying a Skill

1. Place the skill at `template/workflows/<structure>/.agents/skills/<skill-name>/SKILL.md` (with optional `references/*.md` inside that folder) for `single-repo`, `multi-repo`, or both.
2. Include valid YAML frontmatter:
   ```yaml
   ---
   name: <skill-name> # Must match the parent folder name
   description: <concise English description>
   license: MIT
   metadata:
     author: add-framework
     managed_by: add
     workflow: single-repo # or multi-repo
     version: "1.0"
   ---
   ```
3. Read config from `ADD_config.yml` and SDD instructions from `.agents/add/sdd.md`.
   - Use **relative markdown links** only for files inside the same workflow subtree (e.g., `../../../ideas/HOW_TO_USE_IDEAS.md`, `./references/...`).
   - Reference target-repo root paths (`ADD_config.yml`, `.agents/add/sdd.md`, `ideas/INDEX.md`) in backticks so links never break when skills are copied or linked into other agent directories.
4. Keep commands cross-platform and ensure the skill never commits directly to `release_branch`.
   - Prefix user-facing next-step skill recommendations in `SKILL.md` (and `PLAN.md` `Start command` templates) with a leading `/` (e.g., `` `/spec-apply <change-name>` ``).
5. Update `HOW_TO_USE_IDEAS.md`, [APPLY.md](./APPLY.md) (onboarding summary if relevant), [README.md](./README.md), and the affected pages in [docs/](./docs/README.md) (especially [docs/skills-reference.md](./docs/skills-reference.md) and [docs/workflows.md](./docs/workflows.md)).
6. Update `EXPECTED_SINGLE_SKILLS` / `EXPECTED_MULTI_SKILLS` in [tests/test_framework.py](./tests/test_framework.py).

### 4. Adding a New `ADD_config.yml` Field

1. Add the key in `snake_case` with a sensible default and concise inline comment in [template/ADD_config.yml](./template/ADD_config.yml).
2. Add the corresponding prompt/default to [APPLY.md](./APPLY.md) Section 2 (Section 4's update flow automatically prompts existing projects for newly introduced keys).
3. Reference the field in every affected skill, SDD adapter, or CI preset, and document it in [docs/architecture.md](./docs/architecture.md).
4. Add the key to `REQUIRED_CONFIG_KEYS` in [tests/test_framework.py](./tests/test_framework.py).

### 5. Adding a New Workflow Structure (e.g., `monorepo`)

1. Create `template/workflows/<structure>/ideas/HOW_TO_USE_IDEAS.md` and `template/workflows/<structure>/.agents/skills/...`.
2. Update the `structure` comment in [template/ADD_config.yml](./template/ADD_config.yml).
3. Update [APPLY.md](./APPLY.md) (Section 2 item 3, Section 3, and Section 4).
4. Update [README.md](./README.md) (`Workflows` and `Repository Structure`) and [docs/](./docs/README.md) (especially [docs/workflows.md](./docs/workflows.md) and [docs/architecture.md](./docs/architecture.md)).
5. Extend [tests/test_framework.py](./tests/test_framework.py) to validate the new structure and skill frontmatters.

### 6. Updating Default Agent Rules (`template/AGENTS.md`)

1. Mark any optional rule section with `<!-- optional-rule-section -->` directly beneath its `##` heading (this template-only marker is stripped by [APPLY.md](./APPLY.md) when installing or updating a target project's `AGENTS.md`).
2. Keep the list of selectable rule sections in [APPLY.md](./APPLY.md) (Section 2, item 9) and [docs/architecture.md](./docs/architecture.md) synchronized with [template/AGENTS.md](./template/AGENTS.md).

## Verification & Release Checklist

Before pushing any change:

1. **Branch**: Fetch the latest remote changes first (`git fetch origin`) and create a separate `feat/` or `fix/` branch from the updated `origin/main` — never push directly to `main`.
2. **Tests**: Run:
   ```text
   python3 -m unittest discover -s tests -v
   ```
   All tests must pass (`OK`).
3. **YAML check**: If you added or edited `.yml` / `.yaml` files, parse them with `yaml.safe_load_all` (if `PyYAML` is installed).
4. **Version bump & changelog**: Increment the minor version in [VERSION](./VERSION) relative to `origin/main` (if unchanged), update `add_version` in [template/ADD_config.yml](./template/ADD_config.yml) to match, and add/update the matching `## <version>` section (`### Changes` and `### Agent Upgrade Steps`) in [CHANGELOG.md](./CHANGELOG.md).
5. **Commit style**: Use [Conventional Commits](https://www.conventionalcommits.org/) with no `Co-Authored-By` trailers and no AI attribution.
6. **Release tag**: After merging to `main`, create a git tag matching [VERSION](./VERSION) so multi-agent onboarding in [APPLY.md](./APPLY.md) can resolve historical versions accurately.
