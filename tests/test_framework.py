"""Validation tests for the ADD framework repository and templates."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

try:
    import yaml  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover - optional dev dependency
    yaml = None

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = REPO_ROOT / "template"
DOCS_DIR = REPO_ROOT / "docs"

CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
LINK_RE = re.compile(r"\[[^\]]+\]\((\.\.?/[^)#\s]+)")
FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")

EXPECTED_DOCS = (
    "README.md",
    "architecture.md",
    "workflows.md",
    "skills-reference.md",
    "sdd-and-ci.md",
    "howto-single-repo.md",
    "howto-multi-repo.md",
)

REQUIRED_CONFIG_KEYS = (
    "add_version",
    "structure",
    "sdd_framework",
    "sdd_language",
    "release_branch",
    "git_platform",
    "versioning",
    "ci_preset",
    "ci_reusable_repo",
    "skills_root",
    "agent_skill_links",
    "managed_skills",
)

EXPECTED_SINGLE_SKILLS = (
    "idea-refine",
    "idea-continue",
    "spec-start",
    "spec-apply",
    "spec-iterate",
    "spec-finish",
)

EXPECTED_MULTI_SKILLS = EXPECTED_SINGLE_SKILLS + ("release-cut",)

EXPECTED_SDD_ADAPTERS = (
    "openspec.md",
    "spec-kit.md",
    "kiro.md",
    "tessl.md",
    "generic.md",
)

REQUIRED_SDD_SECTIONS = (
    "## 1. Detection & Layout",
    "## 2. Initialize",
    "## 3. Create / Propose Change",
    "## 4. List Active Changes & Status",
    "## 5. Apply Tasks",
    "## 6. Finalize / Archive Change",
    "## 7. Language Rule",
)


def _parse_frontmatter(text: str) -> dict[str, str]:
    """Parse minimal YAML frontmatter (top-level keys and metadata.* keys)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError("Missing opening YAML frontmatter delimiter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise AssertionError("Missing closing YAML frontmatter delimiter '---'")

    result: dict[str, str] = {}
    in_metadata = False
    for raw in lines[1:end_idx]:
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        if raw.startswith("  ") and in_metadata:
            key, val = raw.strip().split(":", 1)
            result[f"metadata.{key.strip()}"] = val.strip().strip('"').strip("'")
            continue
        in_metadata = False
        key, val = raw.split(":", 1)
        clean_key = key.strip()
        clean_val = val.strip().strip('"').strip("'")
        if clean_key == "metadata" and not clean_val:
            in_metadata = True
        else:
            result[clean_key] = clean_val
    return result


def _parse_config_keys(text: str) -> dict[str, str]:
    """Parse top-level YAML keys from ADD_config.yml without external deps."""
    parsed: dict[str, str] = {}
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        key, val = raw.split(":", 1)
        val = val.split("#", 1)[0].strip().strip('"').strip("'")
        parsed[key.strip()] = val
    return parsed


def _iter_repo_text_files() -> list[Path]:
    """Collect text files across docs, templates, and tests."""
    files = [
        REPO_ROOT / "AGENTS.md",
        REPO_ROOT / "APPLY.md",
        REPO_ROOT / "CHANGELOG.md",
        REPO_ROOT / "CONTRIBUTING.md",
        REPO_ROOT / "README.md",
    ]
    for folder in (TEMPLATE_DIR, DOCS_DIR, REPO_ROOT / "tests"):
        files.extend(p for p in folder.rglob("*") if p.is_file() and p.suffix in {".md", ".yml", ".yaml", ".py"})
    return sorted(files)


class FrameworkIntegrityTests(unittest.TestCase):
    def test_version_matches_template_config(self) -> None:
        version = (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
        config_text = (TEMPLATE_DIR / "ADD_config.yml").read_text(encoding="utf-8")
        config = _parse_config_keys(config_text)

        self.assertEqual(config.get("add_version"), version)
        for key in REQUIRED_CONFIG_KEYS:
            self.assertIn(key, config, f"Missing required config key: {key}")
            self.assertRegex(key, r"^[a-z][a-z0-9_]*$", f"Config key is not snake_case: {key}")

    def test_expected_template_structure_exists(self) -> None:
        self.assertTrue((REPO_ROOT / "CHANGELOG.md").is_file())
        self.assertTrue((REPO_ROOT / "CONTRIBUTING.md").is_file())
        self.assertTrue((TEMPLATE_DIR / "AGENTS.md").is_file())
        self.assertTrue((TEMPLATE_DIR / "ADD_config.yml").is_file())
        self.assertTrue((TEMPLATE_DIR / "ideas" / "INDEX.md").is_file())
        self.assertFalse((TEMPLATE_DIR / "ideas" / "HOW_TO_USE_IDEAS.md").exists())
        self.assertFalse((TEMPLATE_DIR / ".agents").exists())

        single = TEMPLATE_DIR / "workflows" / "single-repo"
        self.assertTrue((single / "ideas" / "HOW_TO_USE_IDEAS.md").is_file())
        for skill in EXPECTED_SINGLE_SKILLS:
            self.assertTrue((single / ".agents" / "skills" / skill / "SKILL.md").is_file())
        self.assertFalse((single / ".agents" / "skills" / "release-cut").exists())

        multi = TEMPLATE_DIR / "workflows" / "multi-repo"
        self.assertTrue((multi / "ideas" / "HOW_TO_USE_IDEAS.md").is_file())
        for skill in EXPECTED_MULTI_SKILLS:
            self.assertTrue((multi / ".agents" / "skills" / skill / "SKILL.md").is_file())
        self.assertTrue(
            (multi / ".agents" / "skills" / "spec-start" / "references" / "repo-bootstrap.md").is_file()
        )
        self.assertTrue(
            (multi / ".agents" / "skills" / "release-cut" / "references" / "manifest.md").is_file()
        )

        for adapter in EXPECTED_SDD_ADAPTERS:
            self.assertTrue((TEMPLATE_DIR / "sdd" / adapter).is_file())

        ci_dir = TEMPLATE_DIR / "ci" / "github"
        self.assertTrue((ci_dir / "README.md").is_file())
        for wf in (
            "ci.yml",
            "reusable-auto-pr.yml",
            "reusable-auto-merge.yml",
            "reusable-auto-tag.yml",
        ):
            self.assertTrue((ci_dir / ".github" / "workflows" / wf).is_file())

        gl_dir = TEMPLATE_DIR / "ci" / "gitlab"
        self.assertTrue((gl_dir / "README.md").is_file())
        self.assertTrue((gl_dir / ".gitlab-ci.yml").is_file())
        for wf in (
            "reusable-auto-mr.yml",
            "reusable-auto-merge.yml",
            "reusable-auto-tag.yml",
        ):
            self.assertTrue((gl_dir / ".gitlab" / "ci" / wf).is_file())

        bb_dir = TEMPLATE_DIR / "ci" / "bitbucket"
        self.assertTrue((bb_dir / "README.md").is_file())
        self.assertTrue((bb_dir / "bitbucket-pipelines.yml").is_file())

    def test_skill_frontmatters(self) -> None:
        for workflow, expected_skills in (
            ("single-repo", EXPECTED_SINGLE_SKILLS),
            ("multi-repo", EXPECTED_MULTI_SKILLS),
        ):
            skills_root = TEMPLATE_DIR / "workflows" / workflow / ".agents" / "skills"
            actual = sorted(p.name for p in skills_root.iterdir() if p.is_dir())
            self.assertEqual(actual, sorted(expected_skills))

            for skill_name in expected_skills:
                skill_file = skills_root / skill_name / "SKILL.md"
                meta = _parse_frontmatter(skill_file.read_text(encoding="utf-8"))
                self.assertEqual(meta.get("name"), skill_name, f"Bad name in {skill_file}")
                self.assertTrue(meta.get("description"), f"Empty description in {skill_file}")
                self.assertEqual(meta.get("metadata.managed_by"), "add", f"Missing managed_by in {skill_file}")
                self.assertEqual(meta.get("metadata.workflow"), workflow, f"Bad workflow in {skill_file}")

    def test_sdd_adapters_follow_contract(self) -> None:
        sdd_dir = TEMPLATE_DIR / "sdd"
        for adapter in EXPECTED_SDD_ADAPTERS:
            content = (sdd_dir / adapter).read_text(encoding="utf-8")
            for heading in REQUIRED_SDD_SECTIONS:
                self.assertIn(heading, content, f"Missing '{heading}' in {adapter}")

    def test_english_only_no_cyrillic(self) -> None:
        for path in _iter_repo_text_files():
            text = path.read_text(encoding="utf-8")
            match = CYRILLIC_RE.search(text)
            self.assertIsNone(match, f"Found Cyrillic character in {path}: {match.group(0) if match else ''}")


    def test_docs_structure_exists(self) -> None:
        self.assertTrue(DOCS_DIR.is_dir(), "Missing docs/ directory")
        for doc_name in EXPECTED_DOCS:
            doc_path = DOCS_DIR / doc_name
            self.assertTrue(doc_path.is_file(), f"Missing docs file: {doc_path}")
            self.assertTrue(doc_path.read_text(encoding="utf-8").strip(), f"Empty docs file: {doc_path}")

    def test_relative_markdown_links_resolve(self) -> None:
        md_files = [
            REPO_ROOT / "AGENTS.md",
            REPO_ROOT / "APPLY.md",
            REPO_ROOT / "CHANGELOG.md",
            REPO_ROOT / "CONTRIBUTING.md",
            REPO_ROOT / "README.md",
        ]
        md_files.extend(p for p in TEMPLATE_DIR.rglob("*.md") if p.is_file())
        md_files.extend(p for p in DOCS_DIR.rglob("*.md") if p.is_file())
        for md_path in md_files:
            raw_text = md_path.read_text(encoding="utf-8")
            text = INLINE_CODE_RE.sub("", FENCED_CODE_RE.sub("", raw_text))
            for match in LINK_RE.finditer(text):
                rel = match.group(1)
                if "<" in rel or ">" in rel:
                    continue
                target = (md_path.parent / rel).resolve()
                self.assertTrue(
                    target.exists(),
                    f"Broken link '{rel}' in {md_path} (resolved to {target})",
                )

    def test_github_workflow_structure(self) -> None:
        wf_dir = TEMPLATE_DIR / "ci" / "github" / ".github" / "workflows"
        for wf_name in (
            "ci.yml",
            "reusable-auto-pr.yml",
            "reusable-auto-merge.yml",
            "reusable-auto-tag.yml",
        ):
            text = (wf_dir / wf_name).read_text(encoding="utf-8")
            self.assertIn("\nname:", "\n" + text, f"Missing name in {wf_name}")
            self.assertIn("\non:", "\n" + text, f"Missing on in {wf_name}")
            self.assertIn("\njobs:", "\n" + text, f"Missing jobs in {wf_name}")
            if wf_name.startswith("reusable-"):
                self.assertIn("base_branch:", text, f"Missing base_branch input in {wf_name}")
            if wf_name in {"reusable-auto-merge.yml", "reusable-auto-tag.yml"}:
                self.assertIn("versioning:", text, f"Missing versioning input in {wf_name}")
                for mode in ("semver", "calver", "branch", "none"):
                    self.assertIn(f"{mode})", text, f"Missing {mode} mode in {wf_name}")

    def test_gitlab_workflow_structure(self) -> None:
        gl_dir = TEMPLATE_DIR / "ci" / "gitlab"
        main_ci = (gl_dir / ".gitlab-ci.yml").read_text(encoding="utf-8")
        self.assertIn("\nstages:", "\n" + main_ci)
        self.assertIn("\ninclude:", "\n" + main_ci)
        self.assertIn("approve_and_merge:", main_ci)

        wf_dir = gl_dir / ".gitlab" / "ci"
        for wf_name in (
            "reusable-auto-mr.yml",
            "reusable-auto-merge.yml",
            "reusable-auto-tag.yml",
        ):
            text = (wf_dir / wf_name).read_text(encoding="utf-8")
            self.assertIn("spec:", text, f"Missing spec header in {wf_name}")
            self.assertIn("inputs:", text, f"Missing inputs in {wf_name}")
            self.assertIn("base_branch:", text, f"Missing base_branch input in {wf_name}")
            if wf_name == "reusable-auto-tag.yml":
                self.assertIn("versioning:", text)
                for mode in ("semver", "calver", "branch", "none"):
                    self.assertIn(f"{mode})", text, f"Missing {mode} mode in {wf_name}")
            if wf_name == "reusable-auto-merge.yml":
                self.assertIn("when: manual", text)

    def test_bitbucket_workflow_structure(self) -> None:
        bb_file = TEMPLATE_DIR / "ci" / "bitbucket" / "bitbucket-pipelines.yml"
        text = bb_file.read_text(encoding="utf-8")
        self.assertIn("\npipelines:", "\n" + text)
        self.assertIn("branches:", text)
        self.assertIn("pull-requests:", text)
        self.assertIn("trigger: manual", text)
        self.assertIn("BITBUCKET_TOKEN", text)
        for mode in ("semver", "calver", "branch", "none"):
            self.assertIn(f"{mode})", text, f"Missing {mode} mode in bitbucket-pipelines.yml")

    def test_apply_md_branch_isolation_instructions(self) -> None:
        text = (REPO_ROOT / "APPLY.md").read_text(encoding="utf-8")
        sections = re.split(r"(?m)^(?=## )", text)
        for prefix in ("## 3.", "## 4.", "## 5."):
            matched = [s for s in sections if s.startswith(prefix)]
            self.assertEqual(len(matched), 1, f"Expected single section starting with '{prefix}' in APPLY.md")
            section = matched[0]
            self.assertIn("add_apply_<version>", section, f"Missing add_apply_<version> in {prefix}")
            self.assertIn("release_branch", section, f"Missing release_branch in {prefix}")
            lower = section.lower()
            self.assertIn("push", lower, f"Missing push prompt in {prefix}")
            self.assertIn("merge", lower, f"Missing merge prompt in {prefix}")
            self.assertIn("final action", lower, f"Missing final action wording in {prefix}")

    def test_yaml_files_parse_cleanly(self) -> None:
        if yaml is None:
            self.skipTest("PyYAML not installed")
        yaml_files = [TEMPLATE_DIR / "ADD_config.yml"]
        yaml_files.extend(
            p for p in (TEMPLATE_DIR / "ci").rglob("*") if p.is_file() and p.suffix in {".yml", ".yaml"}
        )
        for path in sorted(yaml_files):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(REPO_ROOT))):
                list(yaml.safe_load_all(text))

    def test_apply_md_optional_rules_match_template_agents(self) -> None:
        agents_text = (TEMPLATE_DIR / "AGENTS.md").read_text(encoding="utf-8")
        optional_headings = re.findall(
            r"(?m)^## ([^\n]+)\n<!-- optional-rule-section -->",
            agents_text,
        )
        self.assertTrue(optional_headings, "Expected optional rule sections in template/AGENTS.md")
        self.assertIn(
            "Strip this note and all `<!-- optional-rule-section -->` markers when installing into a target project.",
            agents_text,
        )
        apply_text = (REPO_ROOT / "APPLY.md").read_text(encoding="utf-8")
        for heading in optional_headings:
            self.assertIn(heading.strip(), apply_text, f"Optional rule section '{heading}' missing from APPLY.md")

        sec3_text = apply_text.split("## 3. Installation Steps", 1)[1].split("## 4. Update Existing ADD Setup", 1)[0]
        sec4_text = apply_text.split("## 4. Update Existing ADD Setup", 1)[1].split(
            "## 5. Onboard for Another Agent", 1
        )[0]
        self.assertIn("Remove all `<!-- optional-rule-section -->`", sec3_text)
        self.assertIn("> During ADD initialization", sec3_text)
        self.assertIn("strip `<!-- optional-rule-section -->`", sec4_text)
        self.assertIn("leftover `<!-- optional-rule-section -->`", sec4_text)
        self.assertIn("initialization blockquote", sec4_text)

    def test_audit_regressions(self) -> None:
        # 1.2: POSIX/BusyBox-safe calver date format across all CI presets
        for path in (TEMPLATE_DIR / "ci").rglob("*"):
            if path.is_file() and path.suffix in {".yml", ".yaml", ".md"}:
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("date -u +%y.%-m", text, f"Non-POSIX date format found in {path}")

        # 1.5: No double-prefixed <owner>/<ci_reusable_repo> or <group>/<ci_reusable_repo>
        for path in _iter_repo_text_files():
            if path == Path(__file__).resolve():
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("<owner>/<ci_reusable_repo>", text, f"Double owner prefix in {path}")
            self.assertNotIn("<group>/<ci_reusable_repo>", text, f"Double group prefix in {path}")

        # 1.1 & A2: GitHub /approve hardening and plan/* Draft PRs
        gh_dir = TEMPLATE_DIR / "ci" / "github" / ".github" / "workflows"
        gh_ci = (gh_dir / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("startsWith(github.event.comment.body, '/approve')", gh_ci)
        gh_pr = (gh_dir / "reusable-auto-pr.yml").read_text(encoding="utf-8")
        self.assertIn("plan/*", gh_pr)
        self.assertIn("--draft", gh_pr)
        gh_merge = (gh_dir / "reusable-auto-merge.yml").read_text(encoding="utf-8")
        self.assertIn("authorAssociation", gh_merge)
        self.assertIn("committedDate", gh_merge)

        # 3.7 & A2: GitLab single-run ci rules and Draft MRs for plan/*
        gl_ci = (TEMPLATE_DIR / "ci" / "gitlab" / ".gitlab-ci.yml").read_text(encoding="utf-8")
        self.assertIn("merge_request_event", gl_ci.split("\nci:", 1)[1])
        gl_mr = (TEMPLATE_DIR / "ci" / "gitlab" / ".gitlab" / "ci" / "reusable-auto-mr.yml").read_text(encoding="utf-8")
        self.assertIn("plan/*", gl_mr)
        self.assertIn("Draft: ", gl_mr)

        # 2.7, 3.8 & A2: Bitbucket target branch, Draft check, and token scope message
        bb_ci = (TEMPLATE_DIR / "ci" / "bitbucket" / "bitbucket-pipelines.yml").read_text(encoding="utf-8")
        self.assertNotIn("pullrequest:read", bb_ci)
        self.assertIn("destination.branch.name", bb_ci)
        self.assertIn("[DRAFT]", bb_ci)

        # 1.6: breaking/ prefix aligned in skills
        for rel in (
            "workflows/single-repo/.agents/skills/idea-refine/SKILL.md",
            "workflows/single-repo/.agents/skills/spec-start/SKILL.md",
            "workflows/multi-repo/.agents/skills/spec-start/SKILL.md",
        ):
            self.assertIn("breaking/", (TEMPLATE_DIR / rel).read_text(encoding="utf-8"), f"Missing breaking/ in {rel}")

        # 1.4 & 2.2: APPLY.md multi-repo SDD init skip and symlink tracking
        apply_text = (REPO_ROOT / "APPLY.md").read_text(encoding="utf-8")
        self.assertIn("skip when `structure` is `multi-repo`", apply_text)
        self.assertIn("In **both** cases (symlinked and copied)", apply_text)

    def test_skill_next_step_commands_use_leading_slash(self) -> None:
        skill_names_pattern = "|".join(re.escape(name) for name in EXPECTED_MULTI_SKILLS)
        bare_skill_code_re = re.compile(rf"`(?:{skill_names_pattern})(?:\s|`)")
        summary_heading_re = re.compile(r"(?m)^#{2,3}\s+(?:\d+\.\s+)?Summary\b")
        next_h2_re = re.compile(r"(?m)^##\s+")

        for workflow, expected_skills in (
            ("single-repo", EXPECTED_SINGLE_SKILLS),
            ("multi-repo", EXPECTED_MULTI_SKILLS),
        ):
            skills_root = TEMPLATE_DIR / "workflows" / workflow / ".agents" / "skills"
            for skill_name in expected_skills:
                skill_file = skills_root / skill_name / "SKILL.md"
                text = skill_file.read_text(encoding="utf-8")
                summary_match = summary_heading_re.search(text)
                if not summary_match:
                    continue
                after = text[summary_match.end() :]
                next_section = next_h2_re.search(after)
                summary_body = after[: next_section.start()] if next_section else after
                bare_match = bare_skill_code_re.search(summary_body)
                self.assertIsNone(
                    bare_match,
                    f"Found skill command without leading '/' in Summary of {skill_file}: "
                    f"{bare_match.group(0) if bare_match else ''}",
                )

        required_snippets: dict[str, tuple[str, ...]] = {
            "workflows/single-repo/.agents/skills/idea-refine/SKILL.md": (
                "- **Start command**: `/spec-start <plan-id> <change-name>`",
                "run `/spec-start <plan-id> <change-name>`",
            ),
            "workflows/multi-repo/.agents/skills/idea-refine/SKILL.md": (
                "- **Start command**: `/spec-start <target-repo> <plan-id> <change-name>`",
                "Recommended first `/spec-start <target-repo> <plan-id> <change-name>` command",
            ),
            "workflows/single-repo/.agents/skills/spec-start/SKILL.md": (
                "run `/spec-apply <change-name>`",
            ),
            "workflows/multi-repo/.agents/skills/spec-start/SKILL.md": (
                "run `/spec-apply <target-repo> <change-name>`",
            ),
            "workflows/single-repo/.agents/skills/spec-apply/SKILL.md": (
                "`/spec-iterate`",
                "`/spec-finish <change-name>`",
            ),
            "workflows/multi-repo/.agents/skills/spec-apply/SKILL.md": (
                "`/spec-iterate`",
                "`/spec-finish <target-repo> <change-name>`",
            ),
            "workflows/single-repo/.agents/skills/spec-iterate/SKILL.md": (
                "`/spec-iterate`",
                "`/spec-finish <change-name>`",
            ),
            "workflows/multi-repo/.agents/skills/spec-iterate/SKILL.md": (
                "`/spec-iterate`",
                "`/spec-finish <target-repo> <change-name>`",
            ),
            "workflows/single-repo/.agents/skills/idea-continue/SKILL.md": (
                "`/idea-refine`",
                "`/spec-start`",
            ),
            "workflows/multi-repo/.agents/skills/idea-continue/SKILL.md": (
                "`/idea-refine`",
                "`/spec-start`",
                "`/release-cut`",
            ),
        }
        for rel, snippets in required_snippets.items():
            text = (TEMPLATE_DIR / rel).read_text(encoding="utf-8")
            for snippet in snippets:
                self.assertIn(snippet, text, f"Missing '{snippet}' in {rel}")

        for doc_rel in ("docs/architecture.md", "docs/skills-reference.md", "docs/howto-single-repo.md"):
            doc_text = (REPO_ROOT / doc_rel).read_text(encoding="utf-8")
            self.assertNotIn("`spec-start <", doc_text, f"Unslashed '`spec-start <' found in {doc_rel}")
            self.assertNotIn(
                "Start command**: `spec-start",
                doc_text,
                f"Unslashed Start command found in {doc_rel}",
            )

    def test_dependency_vulnerability_audit_guidance(self) -> None:
        agents_text = (TEMPLATE_DIR / "AGENTS.md").read_text(encoding="utf-8")
        testing_section = agents_text.split("## Testing and Verification", 1)[1].split("## ", 1)[0]
        self.assertIn("Dependency vulnerability audit", testing_section)
        self.assertIn("npm audit", testing_section)
        self.assertIn("online vulnerability scanning service", testing_section)
        self.assertIn("may be skipped", testing_section)
        self.assertIn("CI/CD pipeline", testing_section)

        apply_text = (REPO_ROOT / "APPLY.md").read_text(encoding="utf-8")
        sec2_text = apply_text.split("## 2. Interactive Setup Questionnaire", 1)[1].split(
            "## 3. Installation Steps", 1
        )[0]
        sec3_text = apply_text.split("## 3. Installation Steps", 1)[1].split(
            "## 4. Update Existing ADD Setup", 1
        )[0]
        self.assertIn("CI dependency vulnerability audit", sec2_text)
        self.assertIn("may be skipped", sec2_text)
        self.assertIn("Existing / custom CI", sec3_text)
        self.assertIn("dependency vulnerability audit step", sec3_text)

        for ci_rel in (
            "ci/github/.github/workflows/ci.yml",
            "ci/gitlab/.gitlab-ci.yml",
            "ci/bitbucket/bitbucket-pipelines.yml",
        ):
            ci_text = (TEMPLATE_DIR / ci_rel).read_text(encoding="utf-8")
            self.assertIn("dependency vulnerability audit", ci_text, f"Missing audit TODO in {ci_rel}")

        for skill_rel in (
            "workflows/single-repo/.agents/skills/spec-start/SKILL.md",
            "workflows/single-repo/.agents/skills/spec-finish/SKILL.md",
            "workflows/multi-repo/.agents/skills/spec-start/SKILL.md",
            "workflows/multi-repo/.agents/skills/spec-finish/SKILL.md",
            "workflows/multi-repo/.agents/skills/spec-start/references/repo-bootstrap.md",
        ):
            skill_text = (TEMPLATE_DIR / skill_rel).read_text(encoding="utf-8")
            self.assertIn("dependency vulnerability", skill_text, f"Missing audit guidance in {skill_rel}")

    def test_changelog_covers_current_version_and_upgrade_steps(self) -> None:
        current_version = (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
        changelog_text = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

        sections = re.split(r"(?m)^(?=## v\d+\.\d+\s*$)", changelog_text)
        version_sections = [s for s in sections if re.match(r"^## v\d+\.\d+\s*$", s.splitlines()[0])]
        self.assertTrue(version_sections, "Expected at least one '## vX.Y' section in CHANGELOG.md")

        versions: list[str] = []
        parsed_tuples: list[tuple[int, int]] = []
        for section in version_sections:
            heading = section.splitlines()[0].strip()
            version = heading.removeprefix("## ").strip()
            versions.append(version)
            major, minor = version.removeprefix("v").split(".")
            parsed_tuples.append((int(major), int(minor)))

            for subheading in ("### Changes", "### Agent Upgrade Steps"):
                self.assertIn(subheading, section, f"Missing '{subheading}' in CHANGELOG.md for {version}")
                sub_body = section.split(subheading, 1)[1].split("### ", 1)[0].strip()
                self.assertTrue(sub_body, f"Empty '{subheading}' in CHANGELOG.md for {version}")

        self.assertEqual(len(versions), len(set(versions)), "Duplicate version headings in CHANGELOG.md")
        self.assertEqual(
            parsed_tuples,
            sorted(parsed_tuples, reverse=True),
            "CHANGELOG.md versions must be in strictly descending order",
        )
        self.assertEqual(
            versions[0],
            current_version,
            f"Latest CHANGELOG.md version ({versions[0]}) must match VERSION ({current_version})",
        )

        apply_text = (REPO_ROOT / "APPLY.md").read_text(encoding="utf-8")
        sec4_text = apply_text.split("## 4. Update Existing ADD Setup", 1)[1].split(
            "## 5. Onboard for Another Agent", 1
        )[0]
        self.assertIn("CHANGELOG.md", sec4_text)
        self.assertIn("Agent Upgrade Steps", sec4_text)

        self.assertIn("CHANGELOG.md", (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertIn("CHANGELOG.md", (REPO_ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
