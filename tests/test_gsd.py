"""Tests of the gda.py gsd subcommands: a project's config.json and its standards version."""

import json
import tempfile
import unittest
from pathlib import Path
from typing import Dict, Union
from unittest import mock

import gda


class GsdConfigTests(unittest.TestCase):
    """What gda.py gsd configure and check write to a project's config.json, and refuse."""

    def write(self, config: Union[str, Dict[str, object]]) -> Path:
        """Write the fixture's config.json from a dict or raw text; return its path."""
        path = self.repo / ".planning" / "config.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(config if isinstance(config, str) else json.dumps(config))
        return path

    def setUp(self) -> None:
        """Create an empty temporary project."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)

    def test_fill_missing_and_idempotence(self) -> None:
        """configure keeps a project's own settings and fills the shared skills and defaults.

        A second configure, and a check, change nothing.
        """
        path = self.write(
            {
                "parallelization": True,
                "agent_skills": {
                    "gsd-planner": ["custom", ".claude/skills/architecture-review"],
                    "gsd-executor": [
                        "global:architecture-memory",
                        "global:architecture-review",
                        "global:gsd-consistency-review",
                    ],
                },
                "workflow": {
                    "code_review_command": "old",
                    "code_review_depth": "deep",
                    "tdd_mode": True,
                    "code_review": False,
                },
                "review": {
                    "models": {"codex": "custom-model"},
                    "default_reviewers": ["gemini", "codex"],
                },
            }
        )
        self.assertEqual(gda.configure_gsd(self.repo), 0)
        result = json.loads(path.read_text())
        self.assertTrue(result["parallelization"])
        self.assertTrue(result["workflow"]["tdd_mode"])
        self.assertEqual(result["workflow"]["code_review_depth"], "deep")
        self.assertEqual(result["workflow"]["code_review_command"], "old")
        self.assertFalse(result["workflow"]["code_review"])
        self.assertEqual(result["review"]["models"]["codex"], "custom-model")
        self.assertEqual(result["review"]["default_reviewers"], ["gemini", "codex"])
        self.assertIn("custom", result["agent_skills"]["gsd-planner"])
        for agent, names in gda.GSD_SKILLS.items():
            for name in names:
                self.assertIn("global:" + name, result["agent_skills"][agent])
        # Executor review registrations from the old forced configure stay without --migrate.
        self.assertIn("global:architecture-review", result["agent_skills"]["gsd-executor"])
        before = path.read_bytes()
        self.assertEqual(gda.configure_gsd(self.repo), 0)
        self.assertEqual(gda.configure_gsd(self.repo, True), 0)
        self.assertEqual(path.read_bytes(), before)

    def test_check_reports_difference(self) -> None:
        """gsd check exits 1 on a config that differs, and 0 once configure has written it."""
        self.write({})
        self.assertEqual(gda.configure_gsd(self.repo, True), 1)
        self.assertEqual(gda.configure_gsd(self.repo), 0)
        self.assertEqual(gda.configure_gsd(self.repo, True), 0)

    def test_invalid_depth_becomes_standard(self) -> None:
        """An unknown code_review_depth is replaced by the standard depth."""
        path = self.write({"workflow": {"code_review_depth": "thorough"}})
        self.assertEqual(gda.configure_gsd(self.repo), 0)
        self.assertEqual(json.loads(path.read_text())["workflow"]["code_review_depth"], "standard")

    def test_migrate_deep_to_standard_and_lean_executor(self) -> None:
        """Without migrate configure leaves a deep project alone; with it the depth is standard.

        The executor is reduced to the lean skill list, and a second migrate changes nothing.
        """
        path = self.write(
            {
                "workflow": {"code_review_depth": "deep"},
                "agent_skills": {
                    "gsd-executor": [
                        "global:architecture-memory",
                        "global:architecture-review",
                        ".claude/skills/gsd-consistency-review",
                        "custom",
                    ]
                },
            }
        )
        self.assertEqual(gda.configure_gsd(self.repo), 0)
        result = json.loads(path.read_text())
        self.assertEqual(result["workflow"]["code_review_depth"], "deep")
        executor = result["agent_skills"]["gsd-executor"]
        self.assertIn("global:architecture-review", executor)
        self.assertIn(".claude/skills/gsd-consistency-review", executor)

        self.assertEqual(gda.configure_gsd(self.repo, False, True), 0)
        result = json.loads(path.read_text())
        self.assertEqual(result["workflow"]["code_review_depth"], "standard")
        executor = result["agent_skills"]["gsd-executor"]
        self.assertEqual(
            executor, ["custom", "global:architecture-memory", "global:coding-standards-review"]
        )

        before = path.read_bytes()
        self.assertEqual(gda.configure_gsd(self.repo, False, True), 0)
        self.assertEqual(path.read_bytes(), before)

    def test_explicit_review_depth_wins(self) -> None:
        """An explicit review depth wins over migrate's standard, and an unknown depth exits 1."""
        path = self.write({"workflow": {"code_review_depth": "standard"}})
        self.assertEqual(gda.configure_gsd(self.repo, False, True, "deep"), 0)
        self.assertEqual(json.loads(path.read_text())["workflow"]["code_review_depth"], "deep")
        self.assertEqual(gda.configure_gsd(self.repo, False, False, "quick"), 0)
        self.assertEqual(json.loads(path.read_text())["workflow"]["code_review_depth"], "quick")
        self.assertEqual(gda.configure_gsd(self.repo, False, False, "thorough"), 1)

    def test_review_depth_cli_is_configure_only(self) -> None:
        """Only gda configure accepts a review depth; gsd check and gsd evidence exit on it."""
        self.write({})
        with self.assertRaises(SystemExit):
            gda.main(["gsd", "check", str(self.repo), "--review-depth", "deep"])
        with self.assertRaises(SystemExit):
            gda.main(
                [
                    "gsd",
                    "evidence",
                    str(self.repo),
                    "--base",
                    "a",
                    "--head",
                    "b",
                    "--policy",
                    "c",
                    "--review-depth",
                    "deep",
                ]
            )
        self.assertEqual(
            gda.main(["gsd", "configure", str(self.repo), "--review-depth", "quick"]), 0
        )
        config = json.loads((self.repo / ".planning" / "config.json").read_text())
        self.assertEqual(config["workflow"]["code_review_depth"], "quick")

    def test_fresh_project_gets_review_defaults(self) -> None:
        """A fresh project gets the standard depth and codex as its default reviewer.

        Codex's model is set, and the executor gets only the lean skill list.
        """
        path = self.write({})
        self.assertEqual(gda.configure_gsd(self.repo), 0)
        result = json.loads(path.read_text())
        self.assertEqual(result["workflow"]["code_review_depth"], "standard")
        self.assertEqual(result["review"]["default_reviewers"], ["codex"])
        self.assertEqual(result["review"]["models"]["codex"], "gpt-6.3-astra")
        self.assertEqual(
            result["agent_skills"]["gsd-executor"],
            ["global:architecture-memory", "global:coding-standards-review"],
        )

    def test_standards_reach_every_agent_that_builds_or_verifies(self) -> None:
        """Every GSD agent that plans, builds, verifies or reviews is given the standards skill."""
        self.write({})
        gda.configure_gsd(self.repo)
        skills = json.loads((self.repo / ".planning" / "config.json").read_text())["agent_skills"]
        for agent in (
            "gsd-planner",
            "gsd-plan-checker",
            "gsd-executor",
            "gsd-verifier",
            "gsd-code-reviewer",
        ):
            self.assertIn("global:coding-standards-review", skills[agent], agent)

    def test_approved_standards_version_names_a_missing_package(self) -> None:
        """read_approved_standards_version reads the package's manifest version.

        A missing package, a manifest without a version and invalid JSON are each named.
        """
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(gda, "ROOT", Path(tmp)):
                with self.assertRaisesRegex(ValueError, "standards: package missing"):
                    gda.read_approved_standards_version()
                (Path(tmp) / "standards").mkdir()
                (Path(tmp) / "standards" / "manifest.json").write_text('{"version": "1.2.3"}')
                self.assertEqual(gda.read_approved_standards_version(), "1.2.3")
                (Path(tmp) / "standards" / "manifest.json").write_text('{"sources": []}')
                with self.assertRaisesRegex(ValueError, "manifest.json has no version"):
                    gda.read_approved_standards_version()
                (Path(tmp) / "standards" / "manifest.json").write_text("{")
                with self.assertRaisesRegex(ValueError, "not valid JSON"):
                    gda.read_approved_standards_version()

    def test_rule_ids_come_from_the_package_through_its_tool(self) -> None:
        """read_package_rules returns the tool's index of the real package.

        An unavailable index, or one that is not an index of rules, is named. The rules the
        package accepts by a fix alone are the rules whose exceptions entry is none.
        """
        # The gate's rule IDs are the tool's index of the real package, never a list of its own.
        rule_ids, rule_exceptions = gda.read_package_rules()
        self.assertIn("PY-001", rule_ids)
        self.assertIn("CLEAN-045", rule_ids)
        self.assertNotIn("PY-999", rule_ids)
        self.assertEqual(set(rule_exceptions), rule_ids)
        self.assertEqual(rule_exceptions["REV-005"], ("none",))
        self.assertEqual(rule_exceptions["PY-003"], ("team-lead",))
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(gda, "ROOT", Path(tmp)):
                with self.assertRaisesRegex(ValueError, "standards: rule index unavailable"):
                    gda.read_package_rules()
                (Path(tmp) / "standards_tool.py").write_text('print(\'{"rules": "nope"}\')\n')
                with self.assertRaisesRegex(
                    ValueError, "rule index unavailable: not an index of rules"
                ):
                    gda.read_package_rules()

    def test_repo_path_with_another_spelling(self) -> None:
        """configure accepts a repository path with a redundant .., as CI temp folders are."""
        # CI temp folders have a second name (macOS /private/var, Windows 8.3 short names).
        (self.repo / "other").mkdir()
        self.write({})
        self.assertEqual(gda.configure_gsd(self.repo / "other" / ".."), 0)

    def test_invalid_config_unchanged(self) -> None:
        """An invalid config.json makes configure and migrate exit 1 and changes no bytes."""
        for bad in (
            "{",
            '{"agent_skills": []}',
            '{"workflow": false}',
            '{"review": {}, "review": {}}',
            '{"agent_skills": {"gsd-executor": "custom"}}',
        ):
            path = self.write(bad)
            self.assertEqual(gda.configure_gsd(self.repo), 1)
            self.assertEqual(gda.configure_gsd(self.repo, False, True), 1)
            self.assertEqual(path.read_text(), bad)
