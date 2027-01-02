# SDD Adapters and Native CI/CD Presets

ADD decouples planning and orchestration from both your **SDD (Specification-Driven Development)** tool and your **CI/CD platform**.

---

## Part 1: Pluggable SDD Adapters

During installation ([APPLY.md](../APPLY.md)), the selected adapter from `template/sdd/<sdd_framework>.md` (or `generic.md` for `custom`) is copied to `.agents/add/sdd.md`. All ADD skills read `.agents/add/sdd.md` at runtime instead of hardcoding any SDD CLI or directory structure.

> **Multi-repo rules**: Every adapter instructs agents to execute SDD commands and store specifications inside `<target-repo>`, never in the root planning repository. In `Plan: ./ideas/<idea_dir>/PLAN.md` metadata inside child repos, the path is relative to the root planning repository.

### 1.1 The 7-Section Adapter Contract

Every adapter implements these seven required headings (enforced by [tests/test_framework.py](../tests/test_framework.py)):

| Heading | Responsibility | Called By |
| :--- | :--- | :--- |
| `## 1. Detection & Layout` | Marker files/dirs and standard directory layout | `spec-start`, [APPLY.md](../APPLY.md) |
| `## 2. Initialize` | CLI command or manual steps to initialize SDD in `<repo>` | `spec-start`, [APPLY.md](../APPLY.md) |
| `## 3. Create / Propose Change` | Create change, required artifacts, `Plan`/`Plan-ID` metadata, test/`README.md` tasks | `spec-start` |
| `## 4. List Active Changes & Status` | Discover changes, artifact readiness, `<completed>/<total>` task count, `Plan-ID` matching | `spec-start`, `spec-apply`, `spec-iterate`, `spec-finish`, `idea-continue` |
| `## 5. Apply Tasks` | Load context files, handle `blocked`/`all_done`, implement and check off `- [x]` | `spec-apply` |
| `## 6. Finalize / Archive Change` | Verify completion, archive or keep in place, return `Archive` path for `PLAN.md` | `spec-finish` |
| `## 7. Language Rule` | Write all SDD prose in `sdd_language` keeping English technical terms unchanged | `spec-start`, `spec-apply`, `spec-iterate` |

### 1.2 Built-In SDD Adapters Comparison

| Adapter | Detection | Standard Artifact Layout | External CLI | Status Mechanism | Finalization / Archive | `Plan` / `Plan-ID` Location |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **[openspec](../template/sdd/openspec.md)** | `<repo>/openspec/` | `openspec/specs/`, `openspec/changes/<change-name>/` (`proposal.md`, `design.md`, `tasks.md`, delta `specs/`), `openspec/changes/archive/` | `openspec` CLI required | `openspec list --json` & `openspec status --change "<name>" --json` | `openspec archive -y "<name>"` -> `openspec/changes/archive/YYYY-MM-DD-<name>/` (manual sync+move fallback) | Near top of `proposal.md` |
| **[spec-kit](../template/sdd/spec-kit.md)** | `<repo>/.specify/` (or `<repo>/specs/`) | `.specify/`, `specs/<feature-dir>/` (`spec.md`, `plan.md`, `tasks.md`) | Optional `specify` CLI / `/speckit.*` commands | Scan `specs/*/tasks.md`, count `- [x]` vs `- [ ]` | Stays in place: record `specs/<feature-dir>` | Near top of `spec.md` |
| **[kiro](../template/sdd/kiro.md)** | `<repo>/.kiro/specs/` (or `<repo>/.kiro/`) | `.kiro/specs/<change-name>/` (`requirements.md` in EARS, `design.md`, `tasks.md`); optional `.kiro/steering/` | None (pure Markdown) | Scan `.kiro/specs/*/tasks.md`, count `- [x]` vs `- [ ]` | Stays in place: record `.kiro/specs/<change-name>` | Near top of `requirements.md` |
| **[tessl](../template/sdd/tessl.md)** | `tessl.json` or `*.spec.md` | Project-configured dir (commonly `specs/` or beside source) + companion `tasks.md` or inline Tasks section | `tessl` CLI (version-dependent) | Inspect `tessl.json`, `*.spec.md`, checklists, and CLI status if supported | Stays in place: record `specs/<change-name>.spec.md` (or dir) | Near top of `*.spec.md` or companion plan/tasks file |
| **[generic](../template/sdd/generic.md)** | Custom (filled at setup) | Custom (filled at setup) | Custom | Custom (`<completed>/<total>`) | Custom (archive or keep in place) | Specified during setup |

### 1.3 Adapter Details & Customization

- **OpenSpec (`openspec`)**: Calls `openspec init`, `openspec new change "<name>"`, `openspec instructions <artifact-id> --change "<name>" --json`, `openspec instructions apply --change "<name>" --json`, and `openspec archive -y "<name>"`. Resolves `contextFiles` dynamically rather than assuming fixed filenames. Includes manual fallback (sync delta specs into `openspec/specs/`, move folder with ISO date prefix) if `openspec archive -y` fails.
- **GitHub Spec Kit (`spec-kit`)**: Supports `specify init .` and `/speckit.specify`, `/speckit.plan`, `/speckit.tasks`, `/speckit.implement`, or direct Markdown authoring against `.specify/` templates. Reads `.specify/memory/constitution.md` during apply if present. Because specs stay in place, a spec with all tasks checked (`M/M`) is still treated as **pending finalization** for `spec-iterate`/`spec-finish` while its `PLAN.md` step is `in_progress` (no `Archive` recorded yet) or matches the current branch.
- **Kiro (`kiro`)**: Zero-CLI adapter using EARS-formatted `requirements.md` (`WHEN ... THE SYSTEM SHALL ...`, `IF ... THEN ...`), `design.md`, and `tasks.md`. Also reads `.kiro/steering/*.md` as extra context. Uses the same **pending finalization** rule as Spec Kit.
- **Tessl (`tessl`)**: Inspects `tessl --help` and project docs rather than guessing CLI flags across Tessl versions. Maintains a task checklist (`- [ ]` / `- [x]`) if Tessl does not generate one automatically, hands off `all_done` directly to `spec-finish`, and uses the same **pending finalization** rule for living specs.
- **Custom / Generic (`sdd_framework: custom`)**: `APPLY.md` copies [template/sdd/generic.md](../template/sdd/generic.md) to `.agents/add/sdd.md` and populates Sections 1–6 using the user's documentation URL or repo conventions while preserving all 7 headings. On future ADD upgrades, local edits to custom adapters are preserved and heading changes are reported as a diff summary.

---

## Part 2: Native CI/CD Presets

ADD provides optional CI/CD presets that automate **PR/MR creation**, **approval-gated merging**, and **idempotent version tagging** entirely inside native CI runners — no external webhook servers or bots required. Scripts use POSIX `sh` inside minimal `alpine:3.20` containers (or `ubuntu-latest` on GitHub Actions). During initialization ([APPLY.md](../APPLY.md)), agents also offer adding a dependency vulnerability audit step (e.g., `npm audit`, `pip-audit`, `govulncheck`, `cargo audit`, or a platform/online scanner) to built-in or existing/custom CI pipelines, allowing the local pre-commit dependency audit in `AGENTS.md` to be skipped.

### 2.1 Platform Comparison Matrix

| Aspect | GitHub Actions (`github-auto-pr-merge-tag`) | GitLab CI (`gitlab-auto-mr-merge-tag`) | Bitbucket Pipelines (`bitbucket-auto-pr-merge-tag`) |
| :--- | :--- | :--- | :--- |
| **Docs & Source** | [template/ci/github/README.md](../template/ci/github/README.md) | [template/ci/gitlab/README.md](../template/ci/gitlab/README.md) | [template/ci/bitbucket/README.md](../template/ci/bitbucket/README.md) |
| **Files** | `.github/workflows/ci.yml`, `reusable-auto-pr.yml`, `reusable-auto-merge.yml`, `reusable-auto-tag.yml` | `.gitlab-ci.yml`, `.gitlab/ci/reusable-auto-mr.yml`, `reusable-auto-merge.yml`, `reusable-auto-tag.yml` | `bitbucket-pipelines.yml` |
| **Single-repo install** | Copy all 4 files into `.github/workflows/` | Copy `.gitlab-ci.yml` and `.gitlab/ci/*.yml` | Copy `bitbucket-pipelines.yml` |
| **Multi-repo install** | All 4 files in host repo (`ci_reusable_repo`); caller `ci.yml` in root & child repos | All 4 files in host repo (`ci_reusable_repo`); caller `.gitlab-ci.yml` using `include: project:` | Free/Standard: copy per repo; Premium: optional `export: true` / `import:` |
| **Auto-PR / MR trigger** | Push to non-base branch (`github.ref_name != base_branch`); `plan/*` opens as **Draft**; assigns push actor as reviewer & assignee (best-effort) | Push to non-base branch without open MR; `plan/*` prefixed with `Draft: `; `ci` job runs once (on MR event & `release_branch` push) | Push to any branch except `BASE_BRANCH` (`branches.'**'`); `plan/*` prefixed with `[DRAFT] `; sets `close_source_branch: true` |
| **Approval / Merge gate** | Checks green (excluding `Auto-Merge on Approval`) AND (`approved`/`automerge` label OR `APPROVED` review OR `/approve` comment by `OWNER`/`MEMBER`/`COLLABORATOR` on or after latest commit) -> `squash`/`merge`/`rebase` + `--delete-branch` | Manual `approve_and_merge` job (`needs: [ci]`, `when: manual`), or `/merge` quick action, or UI Merge | Manual `Approve & Merge PR` step (`trigger: manual`) after `Test & Validate`: checks `OPEN`, `destination.branch.name == BASE_BRANCH`, and not Draft (`draft: true` / `[DRAFT]` prefix) |
| **Auto-Tag trigger** | Runs after auto-merge in `reusable-auto-merge.yml` + fallback on push to `base_branch` in `reusable-auto-tag.yml` | Runs on push to `base_branch` in `reusable-auto-tag.yml` | Runs on push to `main` (configured release branch) in `branches.main` |
| **Required token / settings** | Built-in `GITHUB_TOKEN`; enable **Read and write permissions** and **Allow GitHub Actions to create and approve pull requests** (plus org Actions access for private reusable host) | Masked `GITLAB_TOKEN` CI/CD var (`api` + `write_repository` scopes) | Secured `BITBUCKET_TOKEN` var (`pullrequest:write` + `repository:write`); optional `BASE_BRANCH`, `VERSIONING`, `MERGE_STRATEGY` |

> **Why no `/approve` comments on GitLab / Bitbucket?** Neither GitLab CI nor Bitbucket Pipelines provides a native pipeline trigger for MR/PR comments without an external webhook bot. They use manual CI merge jobs instead.

### 2.2 Automated Delivery Flow

```mermaid
sequenceDiagram
    participant Dev as Developer / spec-finish
    participant Git as Git Platform
    participant CI as Native CI Pipeline

    Dev->>Git: Push working branch (feat/001.1.a/change)
    Git->>CI: Push event
    CI->>Git: Auto-PR / Auto-MR job opens PR/MR
    CI-->>CI: Run Test & Validate checks
    alt GitHub Actions
        Dev->>Git: Comment /approve, add approved/automerge label, or submit APPROVED review
        Git->>CI: Re-evaluate Auto-Merge job
        CI->>Git: Merge PR & delete branch
    else GitLab CI / Bitbucket Pipelines
        Dev->>CI: Trigger manual approve_and_merge / Approve & Merge PR job (or UI Merge)
        CI->>Git: Merge MR/PR & close source branch
    end
    Git->>CI: Push event on release_branch
    CI->>Git: Auto-Tag creates & pushes tag (idempotent)
```

### 2.3 Versioning & Tagging Calculation

All three CI presets implement the same four tagging modes (idempotent — skipped if the target commit already has a `vX.Y.Z` tag):

| Mode | Rule | Example (`latest tag = v1.2.3`) |
| :--- | :--- | :--- |
| `semver` | `breaking`, `breaking/*`, `major`, `major/*` -> major bump (`v1.0.0` initial). `feat*` -> minor bump (`v0.1.0` initial). Everything else -> patch bump (`v0.0.1` initial). | `breaking/api-v2` -> `v2.0.0`; `feat/auth` -> `v1.3.0`; `fix/typo` -> `v1.2.4` |
| `calver` | `vYY.M.N` using UTC year, unpadded month, and sequential monthly counter starting at `1`. | First release in Apr 2026 -> `v26.4.1`; second -> `v26.4.2` |
| `branch` | Extracts `<tag>` matching `v<MAJOR>.<MINOR>.<PATCH>*` from `release/<tag>` or `test/<tag>`. Non-matching branches are skipped. | `release/v1.4.0` -> `v1.4.0`; `feat/foo` -> skipped |
| `none` | Disables automatic tagging (recommended for multi-repo root planning repo). | No tag created |

> **GitHub `issue_comment` checkout & `/approve` rules**: In `ci.yml`, keep the `ref:` expression on `actions/checkout@v4`:
> ```yaml
> ref: ${{ github.event.pull_request.head.sha || (github.event.issue.number && format('refs/pull/{0}/head', github.event.issue.number)) || github.sha }}
> ```
> Without it, `/approve` comment triggers check out the base branch instead of the PR head commit. `ci.yml` filters with `startsWith(github.event.comment.body, '/approve')`, and `reusable-auto-merge.yml` additionally verifies `authorAssociation` (`OWNER`, `MEMBER`, or `COLLABORATOR`) and that the comment timestamp is on or after the latest commit timestamp.

> **Multi-repo reusable host syntax**: `ci_reusable_repo` holds the full path (`owner/repo` on GitHub, `group/project` on GitLab), so callers reference `<ci_reusable_repo>/.github/workflows/reusable-*.yml@<release_branch>` or `project: '<ci_reusable_repo>'` without prepending an extra `<owner>/` or `<group>/`.

> **POSIX `calver` portability**: All three presets compute `calver` using `date -u +%y.%m | sed 's/\.0/./'`, which is portable across GNU coreutils and BusyBox `date` in `alpine:3.20`.
