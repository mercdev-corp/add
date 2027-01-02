# Child Repository Bootstrap Checklist (`repo-bootstrap`)

Used by `spec-start` in multi-repo mode when a target child repository is missing baseline files (`AGENTS.md`, `README.md`, `manifest.yml`, build/check entrypoint, CI workflow, or `.gitignore` rules).

Plan these files in the change's design artifact and add a **Repository Bootstrap** section to the task list so they are created with real stack details instead of empty stubs.

## 1. `AGENTS.md` (Local Repository Rules)

- Do **not** duplicate general rules from the root `AGENTS.md` (branching, PR policy, repo isolation, SDD language).
- Document only repository-specific rules:
  - **Commands**: build, test, lint, codegen, and dependency fetch entrypoints.
  - **Architecture & Layout**: key directories, entrypoints, and data flow.
  - **Code Conventions**: language/runtime version, naming, preferred/disallowed patterns.
  - **Testing**: required test types (unit, contract, integration) and how to run them.
  - **SDD**: reminder that specifications follow `sdd_language` from root `ADD_config.yml`.

## 2. `README.md`

- Concise description of the repository's role in the project.
- Tech stack and external dependencies (linking to `./manifest.yml`).
- Directory layout and runnable commands.
- Current behavior, public interfaces/endpoints, and known limitations.

## 3. `manifest.yml`

- Follow the schema and examples in [manifest.md](../../release-cut/references/manifest.md).
- Include required fields `project` and `service`, plus `description` and real `reqs` only (no speculative dependencies).

## 4. Build / Verification Entrypoint

- Use the ecosystem's standard cross-platform runner (e.g., `package.json` scripts, `pyproject.toml` / `pytest`, `go test`, `cargo`, `Taskfile`, or `Makefile` if the project already uses Make).
- Include only real, working commands — never empty placeholder targets.
- Typical operations to expose: dependency fetch (from `manifest.yml`), codegen, test, lint, build, dependency vulnerability audit, and combined `check`.

## 5. CI Workflow (When Using a CI Preset)

- Check `ci_preset` and `ci_reusable_repo` in root `ADD_config.yml`.
- When `ci_preset` is `github-auto-pr-merge-tag`:
  - Add `.github/workflows/ci.yml` as a thin caller invoking reusable workflows from `<ci_reusable_repo>/.github/workflows/reusable-*.yml@<release_branch>` (where `ci_reusable_repo` is `owner/repo`; see `template/ci/github/README.md` in the ADD repo if available).
  - Pass `base_branch` matching `release_branch` and the effective `versioning` (child repo's `manifest.yml` `versioning` override if set, otherwise root `ADD_config.yml` `versioning`).
  - Ensure `actions/checkout` passes the proper `ref:` expression so `/approve` comments (`issue_comment`) check out the PR head commit.
  - Remind the user to enable Actions access for organization-private reusable workflows if needed.
- When `ci_preset` is `gitlab-auto-mr-merge-tag`:
  - Add `.gitlab-ci.yml` using `include: project: '<ci_reusable_repo>'` (where `ci_reusable_repo` is `group/project`) at `ref: <release_branch>` (see `template/ci/gitlab/README.md`), passing effective `versioning`.
  - Remind the user to configure the masked `GITLAB_TOKEN` CI/CD variable (`api` + `write_repository`).
- When `ci_preset` is `bitbucket-auto-pr-merge-tag`:
  - Add `bitbucket-pipelines.yml` (see `template/ci/bitbucket/README.md`) and remind the user to configure the secured `BITBUCKET_TOKEN` variable (`pullrequest:write` + `repository:write`) and optional `VERSIONING` override.
- Recommend adding a dependency vulnerability audit step in the CI check job (e.g., `npm audit`, `pip-audit`, `govulncheck`, `cargo audit`, or a platform scanner) when applicable for the stack so local pre-commit dependency checks can be skipped.

## 6. `.gitignore`

Verify `.gitignore` excludes:
- Dependencies cloned/fetched from `manifest.yml` (e.g., `.deps/`, `vendor/`, generated contracts).
- Real secrets (`.env`, `.env.*`, while allowing `*.example`).
- Local dumps, backups, build outputs, and temporary logs.
