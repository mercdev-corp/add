# Changelog

All notable changes to the **ADD (AI-Driven Development)** framework are documented here.

> **For AI agents running Section 4 of [APPLY.md](./APPLY.md)**: When updating an existing ADD installation from local `add_version` to `./VERSION`, read every `## vX.Y` section strictly newer than local `add_version` up to `./VERSION` in **chronological order (oldest to newest)** and execute its `### Agent Upgrade Steps` alongside the standard sync steps.

## v0.11

### Changes

- Added a **Dependency vulnerability audit** rule under `## Testing and Verification` in [template/AGENTS.md](./template/AGENTS.md) (local pre-commit checks via ecosystem tooling or online scanning services; skippable locally when enforced in CI/CD).
- Updated [APPLY.md](./APPLY.md) to offer adding a dependency vulnerability audit step to CI/CD pipelines during setup (for both built-in `ci_preset` templates and existing/`custom` CI).
- Updated `# TODO:` placeholder comments in [GitHub](./template/ci/github/.github/workflows/ci.yml), [GitLab](./template/ci/gitlab/.gitlab-ci.yml), and [Bitbucket](./template/ci/bitbucket/bitbucket-pipelines.yml) CI templates to mention optional dependency vulnerability audit steps.
- Updated single-repo and multi-repo `spec-start`, `spec-finish`, and `repo-bootstrap.md` to align verification checks and CI command syncing with dependency vulnerability auditing.
- Added [CHANGELOG.md](./CHANGELOG.md) and instructed Section 4 of [APPLY.md](./APPLY.md) to walk version entries chronologically during upgrades.
- Updated documentation in [docs/](./docs/README.md), [README.md](./README.md), and [CONTRIBUTING.md](./CONTRIBUTING.md), plus maintainer rules in [AGENTS.md](./AGENTS.md).

### Agent Upgrade Steps

1. If local `AGENTS.md` contains `## Testing and Verification`, offer to add the `- **Dependency vulnerability audit**: ...` bullet from `./template/AGENTS.md` (preserving existing project-specific rules).
2. Inspect the project's CI/CD pipeline (`.github/workflows/ci.yml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml`, or custom CI); if no dependency vulnerability audit step is configured, offer to add one (e.g., `npm audit`, `pip-audit`, `govulncheck`, `cargo audit`, or a platform/online scanner) and remind the user that the local pre-commit check in `AGENTS.md` may be skipped once enforced in CI/CD.
3. Run the standard [APPLY.md](./APPLY.md) Section 4 sync to update `spec-start`, `spec-finish`, and `repo-bootstrap.md`.

## v0.10

### Changes

- Prefixed user-facing next-step skill recommendations in skills, SDD adapter handoffs, and `PLAN.md` `Start command` templates with a leading `/` (e.g., `/spec-start`, `/spec-apply`, `/spec-iterate`, `/spec-finish`).
- Documented the remote fetch and `origin/main` branching rule in [AGENTS.md](./AGENTS.md) and [CONTRIBUTING.md](./CONTRIBUTING.md).
- Updated docs ([architecture.md](./docs/architecture.md), [skills-reference.md](./docs/skills-reference.md), [howto-single-repo.md](./docs/howto-single-repo.md)) and added unit test coverage.

### Agent Upgrade Steps

1. Run the standard [APPLY.md](./APPLY.md) Section 4 sync to update ADD skills and built-in `.agents/add/sdd.md`.
2. If `sdd_framework` is `custom`, inspect `.agents/add/sdd.md` and offer to prefix any bare ADD skill command handoffs with `/`.
3. Completed `PLAN.md` files need no changes; optionally prefix bare `Start command` entries in active `PLAN.md` files if requested.

## v0.9

### Changes

- Updated [APPLY.md](./APPLY.md) and [template/AGENTS.md](./template/AGENTS.md) to strip template-only `<!-- optional-rule-section -->` HTML comments and the `> During ADD initialization...` blockquote when installing or updating a target project's `AGENTS.md`.
- Updated [docs/architecture.md](./docs/architecture.md) and [CONTRIBUTING.md](./CONTRIBUTING.md) and added unit test coverage.

### Agent Upgrade Steps

1. Remove any leftover `<!-- optional-rule-section -->` HTML comments and the `> During ADD initialization...` blockquote from the target project's `AGENTS.md`.

## v0.8

### Changes

- Initial release of the ADD framework: single-repo and multi-repo workflows, 5 SDD adapters (`openspec`, `spec-kit`, `kiro`, `tessl`, `generic`), native CI presets (`github`, `gitlab`, `bitbucket`), selectable default rules in [template/AGENTS.md](./template/AGENTS.md), and the [APPLY.md](./APPLY.md) install, update, and multi-agent onboarding protocol.

### Agent Upgrade Steps

1. Baseline release — no prior migration steps.
