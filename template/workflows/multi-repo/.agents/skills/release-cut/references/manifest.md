# `manifest.yml` Specification

`manifest.yml` lives at the root of each repository in a multi-repo project and declares repository identity and cross-repository dependencies.

## Fields

- `project` *(required)* — project identifier (e.g., `my-project`).
- `service` *(required)* — short role/service name (e.g., `root`, `contracts`, `api`, `web`, `infra`, `tests`).
- `description` *(optional)* — concise summary of the repository's responsibility.
- `versioning` *(optional)* — per-repository versioning override (`semver` | `calver` | `branch` | `manual` | `none`). Overrides root `ADD_config.yml` `versioning` (`root` repo defaults to `none`).
- `reqs` *(optional)* — list of repository dependencies:
  - `repo` *(required)* — Git URL (SSH or HTTPS) of the dependency repository.
  - `tag` *(optional)* — pinned release tag (e.g., `v1.4.0`).
  - `branch` *(optional)* — target branch name (e.g., `release/v1.4.0`).
  - `commit` *(optional)* — pinned commit SHA (used when `versioning: none` or pinning an untagged commit).
  - `versioning` *(optional, root `manifest.yml` only)* — default versioning strategy override for that child repository when its own `manifest.yml` is not yet cloned or lacks `versioning`.
  - If neither `tag`, `branch`, nor `commit` is specified, the default release branch is used.
- Additional repository-specific fields are allowed when needed.

## Repository Isolation Rule

Never reference sibling local directories (`../<sibling-repo>`) in source code, scripts, or CI workflows. Fetch dependencies declared in `manifest.yml` from their git remotes into an ignored directory (such as `.deps/` or `vendor/`).

## Examples

### Root repository
```yaml
project: my-project
service: root
versioning: none
description: Planning repository holding ideas, plans, ADD config, and shared skills.
reqs:
  - repo: git@github.com:org/my-project-contracts.git
    versioning: semver
  - repo: git@github.com:org/my-project-api.git
    versioning: semver
  - repo: git@github.com:org/my-project-web.git
    versioning: semver
  - repo: git@github.com:org/my-project-infra.git
    versioning: branch
  - repo: git@github.com:org/my-project-tests.git
    versioning: none
```

### Service repository (`api`)
```yaml
project: my-project
service: api
reqs:
  - repo: git@github.com:org/my-project-contracts.git
    tag: v1.2.0
```

### Client repository (`web`)
Depends only on shared contracts, not directly on `api`:
```yaml
project: my-project
service: web
reqs:
  - repo: git@github.com:org/my-project-contracts.git
    tag: v1.2.0
```

### Infrastructure / Release repository (`infra`)
```yaml
project: my-project
service: infra
reqs:
  - repo: git@github.com:org/my-project-contracts.git
    tag: v1.2.0
  - repo: git@github.com:org/my-project-api.git
    tag: v2.3.1
  - repo: git@github.com:org/my-project-web.git
    tag: v1.8.0
```

### E2E tests repository (`tests`, during a release)
```yaml
project: my-project
service: tests
reqs:
  - repo: git@github.com:org/my-project-infra.git
    branch: release/v2.3.0
```
