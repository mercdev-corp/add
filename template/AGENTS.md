# AGENTS.md

This file provides core guidelines for AI agents working with code in this repository.

> During ADD initialization, the developer may keep all applicable default rule sections below or remove any section marked optional. Strip this note and all `<!-- optional-rule-section -->` markers when installing into a target project.

## Code Naming Conventions
<!-- optional-rule-section -->

Magic values MUST be extracted into named constants — avoid raw literals in code.

- **Domain and algorithmic constants** (thresholds, intervals, day counts) -> module-level constants at the top of the file they belong to.
- **Component and layout constants** (z-index, animation timings, limits) -> module-level constants at the top of the file.
- **Naming pattern**: Names must describe *meaning*, not *value* (e.g., `MASTERY_THRESHOLD = 0.9`, not `POINT_NINE`).
- **Naming style**: Naming for variables, constants, classes, objects, functions, etc. MUST follow the casing convention recommended for the file's programming language (`SCREAMING_SNAKE_CASE`, `snake_case`, `SCREAMING-KEBAB-CASE`, `kebab-case`, `Train-Case`, `UPPERCASE`, `PascalCase`, `camelCase`, `flatcase`, etc.).
- **Renaming**: When refactoring an existing codebase, propose renaming variables, constants, classes, objects, etc. to conform to the conventions of the file's programming language where appropriate.

## File Naming and Formatting Conventions
<!-- optional-rule-section -->

- **Source files**: All new source files MUST follow the naming convention recommended for the file's programming language.
- **Renaming**: When refactoring an existing codebase, propose renaming project files to conform to the naming standards of their respective programming languages where appropriate.
- **Formatting**: Code MUST follow the formatting standards recommended for the file's programming language. For languages or projects that standardly use source code auto-formatting, always run the auto-formatter after finishing work on a file.

## Approaches and Patterns
<!-- optional-rule-section -->

- **Best practices**: For new code, apply appropriate software engineering principles (KISS, DRY, TDD, SOLID, GRASP, etc.) and architectural/design patterns (MVC, MVVM, MVP, etc.). Identify and follow the practices and patterns already established in the project when implementing fixes and new features. Proactively select the most suitable practices and patterns, and propose them when designing new features or refactoring existing code, explaining their engineering benefits and how they align with the project's goals.
- **Security**: ALWAYS audit new and related existing code for security vulnerabilities (unauthenticated access to resources, broken access control, insecure deserialization, hardcoded credentials/secrets, code or command injection, insecure configurations, business logic flaws, vulnerable dependencies, etc.). Fix unambiguous issues automatically; for non-obvious decisions, ask the user by providing a clear description of the issue and viable options to resolve it.
- **Performance and resource usage**: ALWAYS review new and related existing code for performance bottlenecks and resource usage. Aim for high performance with minimal resource consumption; for non-obvious trade-offs, ask the user by presenting options with a clear explanation of the consequences of each.

## Testing and Verification
<!-- optional-rule-section -->

- **Test requirements**: ALWAYS write and maintain both unit tests (for isolated logic, algorithms, utilities, modules, or state stores) and integration tests (for user flows, API/service flows, or cross-component interactions).
- **Running tests**: ALWAYS run the full test suite before completing a task. Fix any failures in new code; if existing tests directly contradict changes made to satisfy new requirements, update those tests accordingly. When the right resolution is ambiguous, ask the user whether to adjust the new implementation to match existing tests or update the existing tests, and explain the impact of each choice on the project and its behavior.
- **Integration scenarios**: Whenever adding or modifying UI, API, or cross-module functionality, update or add corresponding integration tests.
- **Dependency vulnerability audit**: Before committing changes, check project dependencies for known vulnerabilities using ecosystem tooling (e.g., `npm audit`, `pip-audit`, `govulncheck`, `cargo audit`, `composer audit`) or an online vulnerability scanning service (e.g., Dependabot, Snyk, OSV, platform dependency scanning). If the project's CI/CD pipeline already runs an automated dependency vulnerability check, this local pre-commit check may be skipped.

## Commits
<!-- optional-rule-section -->

- Use [conventional commits](https://www.conventionalcommits.org/) for commit messages.
- Combine/merge/squash logically related changes into a single commit; do NOT commit every minor change separately.

## SDD

All specifications, change proposals, design documents, and task lists in the specifications directory MUST be written exclusively in the user-selected language (check the `sdd_language` field in `ADD_config.yml`), using English technical terms and abbreviations to preserve unambiguous meaning.

## ADD Workflow

- Never commit directly to `release_branch` (see `ADD_config.yml`); always work on a dedicated branch.
- Keep `README.md` up to date when public behavior, APIs, structure, or commands change.
- Never commit real secrets (`.env*` with keys, tokens) or local dumps/backups.
- Keep `ideas/INDEX.md` synchronized whenever ideas or `PLAN.md` files change.
