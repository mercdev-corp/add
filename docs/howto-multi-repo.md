# How-To: Multi-Repo Product (`shoppulse`)

This walkthrough demonstrates ADD in a hypothetical multi-repo e-commerce system: **`shoppulse`**, consisting of a root planning repository plus six child repositories on GitHub, using **OpenSpec**, **`semver`**, and **`github-auto-pr-merge-tag`** with reusable workflows.

For architectural rules and diagrams, see [workflows.md](./workflows.md), [skills-reference.md](./skills-reference.md), and [sdd-and-ci.md](./sdd-and-ci.md).

---

## Scenario 0: Setting Up the Root Planning Repo

### 1. Workspace Layout

```text
shoppulse/                            # Root planning repo (git)
├── ADD_config.yml
├── AGENTS.md                         # Shared rules + ## Repositories table
├── manifest.yml                      # Lists all 6 child repos
├── .gitignore                        # Ignores all cloned child dirs below
├── .github/workflows/ci.yml          # Caller workflow (versioning: none)
├── .agents/
│   ├── add/sdd.md                    # OpenSpec adapter (executed inside child repos)
│   └── skills/                       # 7 multi-repo ADD skills + references/
├── ideas/
│   ├── HOW_TO_USE_IDEAS.md
│   └── INDEX.md
├── shoppulse-contracts/              # (gitignored) Shared event & API schemas
├── shoppulse-api/                    # (gitignored) Order backend service
├── shoppulse-mailer/                 # (gitignored) Email notification worker
├── shoppulse-web/                    # (gitignored) React web frontend
├── shoppulse-infra/                  # (gitignored) Release manifest & reusable CI host
└── shoppulse-tests/                  # (gitignored) E2E Playwright test suite
```

### 2. Run `APPLY.md` in `shoppulse/`
Prompt your AI agent with the `APPLY.md` URL and answer:
- `structure`: `multi-repo`
- Child repositories: `shoppulse-contracts`, `shoppulse-api`, `shoppulse-mailer`, `shoppulse-web`, `shoppulse-infra`, `shoppulse-tests`
- `sdd_framework`: `openspec`
- `sdd_language`: `english`
- `release_branch`: `main`
- `git_platform`: `github`
- `versioning`: `semver`
- `ci_preset`: `github-auto-pr-merge-tag`
- `ci_reusable_repo`: `acme/shoppulse-infra` (full `owner/repo` path)

Ensure root `.gitignore` excludes every cloned child folder:

```gitignore
/shoppulse-contracts/
/shoppulse-api/
/shoppulse-mailer/
/shoppulse-web/
/shoppulse-infra/
/shoppulse-tests/
```

Root `manifest.yml`:

```yaml
project: shoppulse
service: root
versioning: none
description: Planning repository holding ideas, plans, ADD config, and shared skills.
reqs:
  - repo: git@github.com:acme/shoppulse-contracts.git
    versioning: semver
  - repo: git@github.com:acme/shoppulse-api.git
    versioning: semver
  - repo: git@github.com:acme/shoppulse-mailer.git
    versioning: semver
  - repo: git@github.com:acme/shoppulse-web.git
    versioning: semver
  - repo: git@github.com:acme/shoppulse-infra.git
    versioning: branch
  - repo: git@github.com:acme/shoppulse-tests.git
    versioning: none
```

Host all 4 workflow files in `shoppulse-infra/.github/workflows/` and enable **Accessible from repositories in the organization** in its GitHub Actions settings. Configure caller `.github/workflows/ci.yml` in `shoppulse` with `versioning: none`.

---

## Scenario 1: Cross-Repo Idea Refinement

1. In `shoppulse` (root), create branch `idea/001_order_notifications` from `origin/main`.
2. Author `ideas/001_order_notifications/IDEA.md` describing order confirmation emails and in-app notification status.
3. Run `/idea-refine 001`:
   - Reads root `AGENTS.md`, `manifest.yml`, and existing child repo docs.
   - Clarifies delivery guarantees (at-least-once with idempotency key), event schema fields, and retry policy.
   - Writes `ideas/001_order_notifications/DATA.md` with the draft JSON schema and sample event payload.
   - Writes 3-phase cross-repo `ideas/001_order_notifications/PLAN.md`:

| Phase | Step ID | Target repo | Depends on | Change Name |
| :--- | :--- | :--- | :--- | :--- |
| Phase 1: Contracts | `001.1.a` | `shoppulse-contracts` | `—` | `order-event-schema` |
| Phase 2: Backend | `001.2.a` | `shoppulse-api` | `001.1.a` | `emit-order-events` |
| Phase 2: Backend | `001.2.b` | `shoppulse-mailer` | `001.1.a` | `send-order-email` |
| Phase 3: Client | `001.3.a` | `shoppulse-web` | `001.2.a` | `notification-banner` |

   - Updates `ideas/INDEX.md` (`status: ready`).
4. Commit and push `idea/001_order_notifications` in `shoppulse`, wait for checks, and merge the root PR into `main`.

---

## Scenario 2: Child Repo Bootstrap & First Step

`shoppulse-contracts` is a brand-new repository missing `AGENTS.md`, `README.md`, `manifest.yml`, and `ci.yml`.

### 1. Start Spec
```text
/spec-start shoppulse-contracts 001.1.a order-event-schema
```

What the agent does:
1. Resolves `shoppulse-contracts` from root `AGENTS.md` / `manifest.yml`.
2. Audits baseline files -> detects missing `AGENTS.md`, `README.md`, `manifest.yml`, and `.github/workflows/ci.yml` -> loads `repo-bootstrap.md`.
3. Checks `git -C shoppulse-contracts status --porcelain`, fetches `origin`, creates `feat/001.1.a/order-event-schema` from `origin/main`.
4. Initializes OpenSpec **inside `shoppulse-contracts/`** and generates `proposal.md`, `design.md`, and `tasks.md` (including a **Repository Bootstrap** task block).
5. In root `shoppulse`, creates `plan/001.1.a` from `origin/main`, sets `001.1.a` to `in_progress` (and frontmatter `status: in_progress`), refreshes `ideas/INDEX.md`, commits (`chore(plan): start 001.1.a order-event-schema`), and pushes `origin plan/001.1.a`. GitHub auto-PR opens `plan/001.1.a` as a **Draft** PR so it cannot be merged prematurely.

### 2. Implement & Finish
1. `/spec-apply shoppulse-contracts order-event-schema` — creates event schema, validation tests, `AGENTS.md`, `README.md`, `manifest.yml`, `.gitignore`, and caller `ci.yml` (referencing `shoppulse-infra` reusable workflows with `versioning: semver`).
2. `/spec-finish shoppulse-contracts order-event-schema`:
   - Verifies all tasks checked, tests pass, no TODO stubs, no secrets, no `../sibling` paths.
   - Archives OpenSpec change inside `shoppulse-contracts`.
   - Commits, pushes `feat/001.1.a/order-event-schema`, polls auto-PR URL (e.g., `https://github.com/acme/shoppulse-contracts/pull/1`), watches CI.
   - Switches root `shoppulse` to `plan/001.1.a`, updates `PLAN.md` (`Status: done`, `PR: .../pull/1`, `Archive: openspec/changes/archive/...`), refreshes `ideas/INDEX.md`, commits & pushes.
   - Marks the Draft root PR ready (`gh pr ready`) and edits its body (`gh pr edit`) to include `Depends on: https://github.com/acme/shoppulse-contracts/pull/1`.

### 3. Mandatory Merge Order
1. Approve & merge **`shoppulse-contracts` PR #1** -> auto-tags **`v0.1.0`**.
2. Approve & merge **root `shoppulse` `plan/001.1.a` PR**.

---

## Scenario 3: Parallel Steps, Level 3 Iteration & `/idea-continue`

Once `001.1.a` is merged and tagged `v0.1.0`, **both** `001.2.a` (`shoppulse-api`) and `001.2.b` (`shoppulse-mailer`) are unblocked.

1. Start `001.2.a` in `shoppulse-api`:
   - `shoppulse-api/manifest.yml` pins the contract from git remote (never `../shoppulse-contracts`):
     ```yaml
     project: shoppulse
     service: api
     reqs:
       - repo: git@github.com:acme/shoppulse-contracts.git
         tag: v0.1.0
     ```
   - `spec-apply` fetches contracts into gitignored `.deps/` and implements event emission.
2. During manual testing, you realize `shoppulse-mailer` also needs an `unsubscribe_url` field not included in `PLAN.md`. Run:
   ```text
   /spec-iterate shoppulse-api Add unsubscribe_url field expectation and note deferred preference API in PLAN.md
   ```
   - Agent classifies this as **Level 3 — Plan / Idea impact**.
   - Updates active OpenSpec artifacts inside `shoppulse-api`, updates root `PLAN.md` (`Notes` + follow-up context) on `plan/001.2.a`, keeps changes uncommitted until confirmed.
3. Run `/idea-continue 001` in a new session:
   - Audits root `shoppulse` plus `shoppulse-api` and `shoppulse-mailer`.
   - Reports exact branch, SDD progress, and PR status for each repo.
   - While waiting on `shoppulse-api` CI/approval, offers to start independent step `001.2.b` (`shoppulse-mailer`) in parallel.

After `001.2.a`, `001.2.b`, and `001.3.a` complete and merge (with root `plan/...` PRs merged after each target PR), all service tags are ready:
- `shoppulse-contracts`: `v0.1.0`
- `shoppulse-api`: `v0.1.0`
- `shoppulse-mailer`: `v0.1.0`
- `shoppulse-web`: `v0.1.0`

---

## Scenario 4: Coordinated Release (`/release-cut`)

Prompt: `/release-cut Release idea 001 (order notifications) as v1.0.0 with E2E tests`

1. **Pre-flight checks**:
   - Fetches tags across `contracts`, `api`, `mailer`, `web`.
   - Runs `git -C <repo> show <tag>:manifest.yml` to verify every service pins `contracts` at `v0.1.0`.
   - Reads root `ideas/001_order_notifications/PLAN.md` on `main` -> confirms all steps are `done` and root `plan/...` PRs are merged.
2. **Release branch in `shoppulse-infra`**:
   - Creates `release/v1.0.0` from `origin/main`.
   - Updates `shoppulse-infra/manifest.yml`:
     ```yaml
     project: shoppulse
     service: infra
     reqs:
       - repo: git@github.com:acme/shoppulse-contracts.git
         tag: v0.1.0
       - repo: git@github.com:acme/shoppulse-api.git
         tag: v0.1.0
       - repo: git@github.com:acme/shoppulse-mailer.git
         tag: v0.1.0
       - repo: git@github.com:acme/shoppulse-web.git
         tag: v0.1.0
     ```
   - Runs validation checks, commits, and pushes `release/v1.0.0` (so the branch exists remotely before creating `test/v1.0.0`).
3. **E2E branch in `shoppulse-tests`** (immediately after pushing `release/v1.0.0`):
   - Creates `test/v1.0.0`, pins `branch: release/v1.0.0` for `shoppulse-infra` in `shoppulse-tests/manifest.yml`.
   - Adds Playwright order-confirmation email test, runs locally, commits, and pushes.
4. **Handling an E2E failure**:
   - E2E catches missing HTML escaping in `shoppulse-mailer`.
   - Fix on `fix/escape-order-name` in `shoppulse-mailer` -> merge PR -> auto-tag **`v0.1.1`**.
   - Update `shoppulse-mailer` pin in `shoppulse-infra/manifest.yml` to `v0.1.1` on `release/v1.0.0`, push, re-run E2E on new commit SHA -> green.
5. **Merge order**:
   1. Approve & merge `shoppulse-tests` `test/v1.0.0` PR.
   2. Approve & merge `shoppulse-infra` `release/v1.0.0` PR -> tags release -> triggers CD deployment.

---

## Scenario 5: Rollback & Hotfix

### Fast Rollback
A regression appears after deploying `v1.0.0`:
1. In `shoppulse-infra`, create `release/v1.0.1` (because `shoppulse-infra` uses `versioning: branch`, which auto-tags only `release/*` and `test/*` branches; for non-`branch` versioning modes, `hotfix/rollback-v1.0.0` may be used).
2. Revert `manifest.yml` tags to the previous known-good release versions.
3. Verify DB migrations are backward-compatible (**expand-and-contract**: no active columns dropped in `v1.0.0`).
4. Pass smoke/E2E checks and merge via PR.

### Targeted Service Hotfix
1. In `shoppulse-mailer`, branch `hotfix/retry-backoff` from `main` (or tag `v0.1.1` if `main` diverged).
2. Add exponential backoff fix + regression test via `spec-start` / `spec-apply` / `spec-finish`.
3. Merge PR -> auto-tags `v0.1.2`.
4. Run `/release-cut` to bump `shoppulse-mailer` to `v0.1.2` in `shoppulse-infra/manifest.yml` and deploy.
