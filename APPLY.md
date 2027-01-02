# APPLY.md

Instructions for AI agents to install, configure, onboard across agents, and update the **ADD (AI-Driven Development)** framework in a target project.

- **ADD framework repo**: `https://github.com/mercdev-corp/add.git`
- **Release branch**: `main`
- **Template directory**: `./template/`
- **Version file**: `./VERSION`
- **Changelog & upgrade guide**: `./CHANGELOG.md`
- **Project config file**: `ADD_config.yml`

> **Cross-platform rule (Linux / macOS / Windows)**: Avoid assuming bash loops, `make`, or elevated symlink permissions. Use `git -C <path>` when operating on another repo. When exposing skills to an additional agent directory, use symlinks when supported (typically Linux/macOS); on Windows (or if symlink creation fails), copy the skill folders and record those paths in `agent_skill_links` inside `ADD_config.yml`.

> **Git branch rule**: Before modifying files in any section below, if the target git repository is already initialized and non-empty (has existing commits), create and switch to a new branch `add_apply_<version>` and perform all changes on that branch. At the very end, commit the changes on `add_apply_<version>` and ask the user whether to push the branch to the remote or merge it locally into `release_branch`.

---

## 1. Detect Current Project State

Inspect the local project directory (check `ADD_config.yml`, git status/remotes, existing `AGENTS.md`, SDD folders/skills, and agent skill directories) and classify it into one of these states:

1. **Empty folder** — no project files or git history.
2. **Non-empty folder, without ADD**:
   - **2a. Without SDD** (or unclear which SDD tool is used).
   - **2b. With SDD** (existing SDD config, folders, or skills clearly identified).
3. **With ADD (`ADD_config.yml` exists), compatible with current agent** — ADD skills listed in `managed_skills` (or present in `skills_root`) are already discoverable by you.
4. **With ADD (`ADD_config.yml` exists), set up for other agent(s)** — ADD is installed, but its skills are not yet loaded automatically by your environment.

---

## 2. Interactive Setup Questionnaire

Used for states **1**, **2a**, and **2b**. Skip any question whose value is unambiguously detected from the repository (confirm detected defaults briefly instead of re-asking).

1. **SDD language (`sdd_language`)**: Which language should be used for SDD artifacts, `IDEA.md`, `DATA.md`, and `PLAN.md` prose? Confirm you can use it reliably in regular work; otherwise ask for an alternative or default to `english`. *(Skip if clearly detected in existing SDD artifacts; just confirm.)*
2. **SDD framework (`sdd_framework`)**: Choose `openspec`, `spec-kit`, `kiro`, `tessl`, or `custom` (if `custom`, ask for a documentation URL or local convention summary). *(Skip if already initialized in state 2b.)*
3. **Repository structure (`structure`)**: `single-repo` or `multi-repo`?
   - If `multi-repo`, ask for the list of child repositories (name, role, and git URL/alias if available) so you can populate root `AGENTS.md` and `manifest.yml`.
4. **Release / default branch (`release_branch`)**: Default is `main` (or the detected remote HEAD branch).
5. **Remote upstream URL**: Ask **only** if git is not initialized or no `origin` remote is configured.
6. **Git platform (`git_platform`)**: `github`, `gitlab`, `bitbucket`, `local`, or `other`. Ask **only** if git is not initialized or can't be determined by remote upstream config.
7. **Versioning strategy (`versioning`)**: `semver`, `calver`, `branch`, `manual`, or `none`. In `multi-repo` mode, this sets the default for child repositories — the root planning repo defaults to `none`, and individual repos may override `versioning` in their `manifest.yml`.
8. **Optional CI automation (`ci_preset`)**:
   - Based on `git_platform`, offer the matching native CI preset (no external webhook bots required):
     - `github`: `github-auto-pr-merge-tag` from `./template/ci/github/` (**auto-PR on push, auto-merge on `/approve` / review / label, and auto-tag**).
     - `gitlab`: `gitlab-auto-mr-merge-tag` from `./template/ci/gitlab/` (**auto-MR on push, manual `approve_and_merge` job, and auto-tag**).
     - `bitbucket`: `bitbucket-auto-pr-merge-tag` from `./template/ci/bitbucket/` (**auto-PR on push, manual `Approve & Merge PR` step, and auto-tag**).
   - If accepted and `structure` is `multi-repo`:
     - For `github` or `gitlab`, ask which repository will host the reusable workflows (`ci_reusable_repo`, e.g., `<owner>/<project>-infra` or `<group>/<project>-infra`).
     - For `bitbucket`, note that Free/Standard copies `bitbucket-pipelines.yml` per repository (Bitbucket Premium supports `export: true` / `import:` shared pipelines).
   - Otherwise set `ci_preset: none` (or `custom` if the user wants you to adapt existing CI/hooks).
   - **CI dependency vulnerability audit**: Whether installing a built-in `ci_preset` or working with an existing/`custom` CI/CD pipeline, offer to include a dependency vulnerability audit step (e.g., `npm audit`, `pip-audit`, `govulncheck`, `cargo audit`, or a platform/online scanning integration) in the CI pipeline. Note that when this check runs in CI/CD, the local pre-commit dependency audit in `AGENTS.md` may be skipped.
9. **Default agent rules (`./template/AGENTS.md`)**: Present the optional rule sections (`Code Naming Conventions`, `File Naming and Formatting Conventions`, `Approaches and Patterns`, `Testing and Verification`, `Commits`). Ask whether to enable all applicable sections or pick a subset. If `AGENTS.md` already exists, preserve existing project rules and only merge the chosen ADD sections.

---

## 3. Installation Steps (States 1, 2a, 2b)

> For non-empty folders (2a, 2b), **do NOT overwrite or delete existing application files** without explicit user confirmation.

1. **Fetch templates & create working branch**:
   - Fetch templates from `./template/` and read `./VERSION` on the ADD repo's `main` branch (or local checkout if available).
   - If the target git repository is already initialized and non-empty (has existing commits), create and switch to a new branch `add_apply_<version>` (where `<version>` is the value from `./VERSION`) and perform all subsequent changes on this branch.
2. **Create `ADD_config.yml`** in the project root based on `./template/ADD_config.yml` (`snake_case` keys):
   - Populate `add_version` from `./VERSION`.
   - Populate `structure`, `sdd_framework`, `sdd_language`, `release_branch`, `git_platform`, `versioning`, `ci_preset`, `ci_reusable_repo`, `skills_root` (default `.agents/skills`), `agent_skill_links`, and `managed_skills` (list of skill folder names copied from `./template/workflows/<structure>/.agents/skills/`).
3. **Install ideas documentation**:
   - Copy `./template/workflows/<structure>/ideas/HOW_TO_USE_IDEAS.md` to `ideas/HOW_TO_USE_IDEAS.md`.
   - Copy `./template/ideas/INDEX.md` to `ideas/INDEX.md` **only if it does not already exist**.
4. **Install ADD skills**:
   - Copy every skill folder under `./template/workflows/<structure>/.agents/skills/` into `<skills_root>/` (preserving `references/` subdirectories).
   - Do **not** remove or overwrite any unrelated existing skills in `<skills_root>/`.
5. **Install SDD adapter**:
   - Copy `./template/sdd/<sdd_framework>.md` (use `generic.md` for `custom`) to `.agents/add/sdd.md`.
   - If `sdd_framework` is `custom`, fill in sections 1–6 using the user's documentation URL or existing repo conventions.
6. **Expose skills to the current agent (if your agent does not auto-load `<skills_root>`)**:
   - On Unix (Linux/macOS), create symlinks from your agent's skill directory to `<skills_root>/<skill-name>` when possible.
   - On Windows (or if symlinks fail), copy the ADD-managed skill directories to your agent's skill directory.
   - In **both** cases (symlinked and copied), record each extra destination root in `agent_skill_links` inside `ADD_config.yml` so future updates can add newly introduced skills and remove obsolete symlinks or copies.
7. **Install or merge `AGENTS.md`**:
   - Include only the rule sections accepted by the user, plus `## SDD` and `## ADD Workflow`.
   - Remove all `<!-- optional-rule-section -->` HTML comments and the template initialization blockquote (`> During ADD initialization...`) from the target project's `AGENTS.md` so accepted sections are treated as mandatory rules, not optional guidance.
   - For `multi-repo`:
     - Add a `## Repositories` table listing the root and child repositories, roles, and aliases.
     - Create or update root `manifest.yml` by default when child repositories are provided (with `service: root`, `versioning: none`, and child `reqs`).
     - Ensure root `.gitignore` excludes every cloned child repository directory so each stays an independent git repository.
8. **Initialize selected SDD framework** *(skip if already initialized in state 2b, and **skip when `structure` is `multi-repo`** — in multi-repo mode, SDD is initialized inside each `<target-repo>` during `spec-start`, never in the root planning repository)*:
   - Confirm with the user, then follow section 2 ("Initialize") of `.agents/add/sdd.md`.
9. **Install optional CI preset** *(when `ci_preset` is a built-in preset, or when adding CI dependency vulnerability auditing to existing/custom CI)*:
   - **`github-auto-pr-merge-tag`** — follow `./template/ci/github/README.md`:
     - `single-repo`: copy all 4 workflows from `./template/ci/github/.github/workflows/` into `.github/workflows/`, adapt `base_branch` / `main` filters to `release_branch`, set `versioning`, and replace the placeholder check step with the project's real test/lint/build commands (including a dependency vulnerability audit step if accepted in Section 2) (or leave clearly marked TODO if the project is still empty).
     - `multi-repo`: place all 4 files in `ci_reusable_repo` (if cloned/accessible) and place caller `ci.yml` in the root repo (`versioning: none`) pointing to `<ci_reusable_repo>/.github/workflows/reusable-*.yml@<release_branch>` (where `ci_reusable_repo` is `owner/repo`).
     - Remind the user about required GitHub Actions permissions/settings listed in `./template/ci/github/README.md`.
   - **`gitlab-auto-mr-merge-tag`** — follow `./template/ci/gitlab/README.md`:
     - `single-repo`: copy `.gitlab-ci.yml` and `.gitlab/ci/*.yml` from `./template/ci/gitlab/`, adapt `base_branch` / `main` rules to `release_branch`, set `versioning`, and update the `ci` job script (including a dependency vulnerability audit step if accepted in Section 2).
     - `multi-repo`: place `.gitlab-ci.yml` and `.gitlab/ci/*.yml` in `ci_reusable_repo` (if cloned/accessible), and place `.gitlab-ci.yml` using `include: project: '<ci_reusable_repo>'` (where `ci_reusable_repo` is `group/project`) in the root repo (`versioning: none`).
     - Remind the user to configure the masked `GITLAB_TOKEN` CI/CD variable (`api` + `write_repository` scopes).
   - **`bitbucket-auto-pr-merge-tag`** — follow `./template/ci/bitbucket/README.md`:
     - Copy `bitbucket-pipelines.yml` from `./template/ci/bitbucket/` into the repository root, adapt `main` under `branches:` if `release_branch` differs, and update the `Test & Validate` steps (including a dependency vulnerability audit step if accepted in Section 2).
     - Remind the user to configure the secured `BITBUCKET_TOKEN` variable (`pullrequest:write` + `repository:write` scopes) and optional `BASE_BRANCH`, `VERSIONING` (`none` on root repo in multi-repo), and `MERGE_STRATEGY` variables.
   - **Existing / custom CI** *(when `ci_preset` is `custom` or `none` and the user accepted CI dependency vulnerability auditing)*: add the ecosystem's dependency vulnerability audit step (or online/platform scanner config) to the project's existing CI/CD pipeline (or note a TODO if no pipeline exists yet).
10. **Initialize git repository / remote** *(only if missing or user asked)*:
    - Confirm with the user, run `git init -b <release_branch>`, and add remote `origin` with the provided URL (if given).
    - If this is a newly initialized empty repository (State 1, no commits yet), offer to create the initial commit on `<release_branch>` and optionally push it to `origin`.
11. **Onboarding summary**: Show installed `add_version`, `structure`, `sdd_framework`, `sdd_language`, `versioning`, `ci_preset`, installed skills (`managed_skills`), and the first steps to create and refine an idea (`ideas/001_<title>/IDEA.md` -> `/idea-refine` -> `/spec-start` -> `/spec-apply` -> optional `/spec-iterate` -> `/spec-finish`).
12. **Finalize working branch** *(if changes were made on `add_apply_<version>`)*:
    - Commit the changes on `add_apply_<version>`.
    - As the final action, ask the user whether they want you to push the branch to the remote or merge it locally into `release_branch`.

---

## 4. Update Existing ADD Setup (State 3)

1. Compare local `add_version` in `ADD_config.yml` against `./VERSION` on the ADD repo's `main` branch.
2. If identical, report that ADD is already up to date and stop (if you entered this section from Section 5 with changes on `add_apply_<version>`, proceed to Section 5's finalization step).
3. If a newer version exists, review `./CHANGELOG.md` for all entries strictly newer than local `add_version` up to `./VERSION`, notify the user with a brief summary of notable changes, and ask for confirmation before updating.
4. Once confirmed:
   - **Create working branch** *(if the git repository is already initialized and non-empty, i.e., has existing commits, and you are not already on an `add_apply_<version>` branch)*: create and switch to a new branch `add_apply_<version>` (where `<version>` is the target version from `./VERSION`) and perform all update changes on this branch.
   - **Follow `./CHANGELOG.md` sequentially**: Read every `## vX.Y` section strictly newer than local `add_version` up to `./VERSION` in chronological order (oldest to newest) and execute each version's **Agent Upgrade Steps** alongside the standard sync steps below so incremental migrations (such as new rules inside existing `AGENTS.md` sections, new CI checks, or legacy cleanup) are never missed across multi-version jumps.
   - Read `./template/ADD_config.yml` and compare keys with local `ADD_config.yml`. For any **newly introduced keys**, ask the user using Section 2 and add them to local `ADD_config.yml` (do not overwrite existing user values).
   - Identify the old ADD-managed skill set from local `managed_skills` (and fallback: skills whose `SKILL.md` frontmatter contains `managed_by: add`).
   - Compare against `./template/workflows/<structure>/.agents/skills/`:
     - Update existing ADD-managed skills (and their `references/`).
     - Install newly added ADD skills.
     - Remove obsolete skills **ONLY** if they are in the old ADD-managed set (`managed_skills` or `managed_by: add`) and no longer exist in the template. **NEVER** delete user-authored skills or SDD framework skills.
   - Sync updated/added/removed ADD skills into every destination root listed in `agent_skill_links` (for symlinked roots, create symlinks for newly added skills and remove dangling symlinks for obsolete ADD skills; for copied roots, copy updates/additions and delete obsolete ADD skills).
   - Update `ideas/HOW_TO_USE_IDEAS.md` from `./template/workflows/<structure>/ideas/HOW_TO_USE_IDEAS.md`. **NEVER** overwrite `ideas/INDEX.md` or any idea folder.
   - Update `.agents/add/sdd.md` from `./template/sdd/<sdd_framework>.md` (if `sdd_framework: custom`, preserve local edits and show a diff summary if section headings changed).
   - If `ci_preset` is one of the built-in presets, compare installed CI preset workflows against `./template/ci/<platform>/` and offer a guided update/diff (preserving project-specific test/lint commands, `base_branch`, and `versioning`).
   - Compare optional rule section headings (`<!-- optional-rule-section -->`) in `./template/AGENTS.md` against local `AGENTS.md` and notify the user if new rule sections were introduced. When adding accepted sections, strip `<!-- optional-rule-section -->` comments and the template initialization blockquote; also remove any leftover `<!-- optional-rule-section -->` markers or initialization blockquote already present in local `AGENTS.md`.
   - Update `add_version` and `managed_skills` in `ADD_config.yml`.
   - Summarize everything updated, added, or removed.
5. **Finalize working branch** *(if changes were made on `add_apply_<version>`)*:
   - Commit the changes on `add_apply_<version>`.
   - As the final action, ask the user whether they want you to push the branch to the remote or merge it locally into `release_branch`.

---

## 5. Onboard for Another Agent (State 4)

1. Read `add_version`, `structure`, `skills_root`, and `managed_skills` from local `ADD_config.yml`.
2. **Create working branch** *(if the git repository is already initialized and non-empty, i.e., has existing commits)*: before making any file, symlink, or config changes, create and switch to a new branch `add_apply_<version>` (where `<version>` is local `add_version`, or the target `./VERSION` if you will also update in Section 4) and perform all changes on this branch.
3. If `managed_skills` is empty or missing, inspect the git tag matching `add_version` in the ADD framework repo (falling back to checking `metadata.managed_by: add` in local skill frontmatters) to identify ADD skills.
4. Expose every ADD skill from `<skills_root>` (or existing agent directory) to your agent's auto-loaded skill location:
   - Prefer symlinks on Unix (Linux/macOS).
   - On Windows (or if symlink creation fails), copy the ADD skills.
   - In **both** cases (symlinked and copied), record the destination root in `agent_skill_links` inside `ADD_config.yml`.
5. Ensure `.agents/add/sdd.md` exists and is readable.
6. Once all ADD skills are available to your agent, proceed with Section 4 (Update Existing ADD Setup) to check for a newer version (reusing the active `add_apply_<version>` branch if an update is applied).
7. **Finalize working branch** *(if changes were made on `add_apply_<version>` and not already finalized in Section 4)*:
   - Commit the changes on `add_apply_<version>`.
   - As the final action, ask the user whether they want you to push the branch to the remote or merge it locally into `release_branch`.
