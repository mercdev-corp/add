# AGENTS.md

This file provides guidelines for AI agents working with this repository.

## Workflow

- ALWAYS use English in the repo's files (correct typos and obvious errors when you find them).
- Whenever adding or modifying framework behavior (skills, workflows, SDD adapters, CI presets, config fields, `APPLY.md`, or default agent rules), ALWAYS keep [docs/](./docs/README.md), [README.md](./README.md), and [CONTRIBUTING.md](./CONTRIBUTING.md) up to date.
- Before starting work on changes or creating a new branch, ALWAYS fetch the latest changes from the remote repository (`git fetch origin`), and ALWAYS create new branches from the updated `origin/main` (e.g., `git checkout --no-track -b <feat|fix>/<name> origin/main`).
- NEVER push changes directly to the `main` branch. Always ask the user to move changes to a separate `feat/` or `fix/` branch.
- Before pushing, ALWAYS verify that the version in `./VERSION` has been bumped relative to `origin/main`. If it is the same as in `origin/main`, increment the minor version by `1`.
- Before pushing, ALWAYS verify that the `add_version` field in `./template/ADD_config.yml` matches `./VERSION`. If it differs, update `./template/ADD_config.yml` to match.
- Before pushing, ALWAYS add or update the matching `## <version>` entry in [CHANGELOG.md](./CHANGELOG.md) (with `### Changes` and `### Agent Upgrade Steps`) for the current `./VERSION`.
- At the end of writing all changes and/or before pushing, ALWAYS run `python3 -m unittest discover -s tests -v` to verify framework integrity.
