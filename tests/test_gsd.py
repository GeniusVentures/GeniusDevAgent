import json
import tempfile
import unittest
from pathlib import Path

import gda


class GsdConfigTests(unittest.TestCase):
    def write(self, config):
        path = self.repo / ".planning" / "config.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(config if isinstance(config, str) else json.dumps(config))
        return path

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)

    def test_fill_missing_and_idempotence(self):
        path = self.write({"parallelization": True,
                           "agent_skills": {"gsd-planner": ["custom", ".claude/skills/architecture-review"],
                                            "gsd-executor": ["global:architecture-memory",
                                                             "global:architecture-review",
                                                             "global:gsd-consistency-review"]},
                           "workflow": {"code_review_command": "old", "code_review_depth": "deep",
                                        "tdd_mode": True, "code_review": False},
                           "review": {"models": {"codex": "custom-model"},
                                      "default_reviewers": ["gemini", "codex"]}})
        self.assertEqual(gda.gsd_configure(self.repo), 0)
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
        self.assertEqual(gda.gsd_configure(self.repo), 0)
        self.assertEqual(gda.gsd_configure(self.repo, True), 0)
        self.assertEqual(path.read_bytes(), before)

    def test_check_reports_difference(self):
        self.write({})
        self.assertEqual(gda.gsd_configure(self.repo, True), 1)
        self.assertEqual(gda.gsd_configure(self.repo), 0)
        self.assertEqual(gda.gsd_configure(self.repo, True), 0)

    def test_invalid_depth_becomes_standard(self):
        path = self.write({"workflow": {"code_review_depth": "thorough"}})
        self.assertEqual(gda.gsd_configure(self.repo), 0)
        self.assertEqual(json.loads(path.read_text())["workflow"]["code_review_depth"], "standard")

    def test_migrate_deep_to_standard_and_lean_executor(self):
        path = self.write({"workflow": {"code_review_depth": "deep"},
                           "agent_skills": {"gsd-executor": ["global:architecture-memory",
                                                             "global:architecture-review",
                                                             ".claude/skills/gsd-consistency-review",
                                                             "custom"]}})
        self.assertEqual(gda.gsd_configure(self.repo), 0)
        result = json.loads(path.read_text())
        self.assertEqual(result["workflow"]["code_review_depth"], "deep")
        executor = result["agent_skills"]["gsd-executor"]
        self.assertIn("global:architecture-review", executor)
        self.assertIn(".claude/skills/gsd-consistency-review", executor)

        self.assertEqual(gda.gsd_configure(self.repo, False, True), 0)
        result = json.loads(path.read_text())
        self.assertEqual(result["workflow"]["code_review_depth"], "standard")
        executor = result["agent_skills"]["gsd-executor"]
        self.assertEqual(executor, ["custom", "global:architecture-memory"])

        before = path.read_bytes()
        self.assertEqual(gda.gsd_configure(self.repo, False, True), 0)
        self.assertEqual(path.read_bytes(), before)

    def test_explicit_review_depth_wins(self):
        path = self.write({"workflow": {"code_review_depth": "standard"}})
        self.assertEqual(gda.gsd_configure(self.repo, False, True, "deep"), 0)
        self.assertEqual(json.loads(path.read_text())["workflow"]["code_review_depth"], "deep")
        self.assertEqual(gda.gsd_configure(self.repo, False, False, "quick"), 0)
        self.assertEqual(json.loads(path.read_text())["workflow"]["code_review_depth"], "quick")
        self.assertEqual(gda.gsd_configure(self.repo, False, False, "thorough"), 1)

    def test_review_depth_cli_is_configure_only(self):
        self.write({})
        with self.assertRaises(SystemExit):
            gda.main(["gsd", "check", str(self.repo), "--review-depth", "deep"])
        with self.assertRaises(SystemExit):
            gda.main(["gsd", "evidence", str(self.repo), "--base", "a", "--head", "b",
                      "--policy", "c", "--review-depth", "deep"])
        self.assertEqual(gda.main(["gsd", "configure", str(self.repo), "--review-depth", "quick"]), 0)
        config = json.loads((self.repo / ".planning" / "config.json").read_text())
        self.assertEqual(config["workflow"]["code_review_depth"], "quick")

    def test_fresh_project_gets_review_defaults(self):
        path = self.write({})
        self.assertEqual(gda.gsd_configure(self.repo), 0)
        result = json.loads(path.read_text())
        self.assertEqual(result["workflow"]["code_review_depth"], "standard")
        self.assertEqual(result["review"]["default_reviewers"], ["codex"])
        self.assertEqual(result["review"]["models"]["codex"], "gpt-6.2-astra")
        self.assertEqual(result["agent_skills"]["gsd-executor"], ["global:architecture-memory"])

    def test_explicit_codex_model_repairs_previous_default(self):
        path = self.write({"review": {"models": {"codex": "gpt-6.3-astra",
                                                 "gemini": "custom"},
                                     "default_reviewers": ["codex"]}})
        self.assertEqual(gda.gsd_configure(self.repo), 0)
        self.assertEqual(json.loads(path.read_text())["review"]["models"]["codex"],
                         "gpt-6.3-astra")
        self.assertEqual(gda.main(["gsd", "configure", str(self.repo),
                                  "--codex-model", "gpt-6.2-astra"]), 0)
        models = json.loads(path.read_text())["review"]["models"]
        self.assertEqual(models, {"codex": "gpt-6.2-astra", "gemini": "custom"})
        self.assertEqual(gda.gsd_configure(self.repo, True), 0)

    def test_invalid_codex_model_does_not_modify_config(self):
        path = self.write({})
        before = path.read_bytes()
        self.assertEqual(gda.gsd_configure(self.repo, codex_model=" "), 1)
        self.assertEqual(path.read_bytes(), before)
        with self.assertRaises(SystemExit):
            gda.main(["gsd", "check", str(self.repo), "--codex-model", "test"])
        with self.assertRaises(SystemExit):
            gda.main(["gsd", "evidence", str(self.repo), "--codex-model", "test",
                      "--base", "a", "--head", "b", "--policy", "c"])
        self.assertEqual(path.read_bytes(), before)

    def test_repo_path_with_another_spelling(self):
        # CI temp folders have a second name (macOS /private/var, Windows 8.3 short names).
        (self.repo / "other").mkdir()
        self.write({})
        self.assertEqual(gda.gsd_configure(self.repo / "other" / ".."), 0)

    def test_invalid_config_unchanged(self):
        for bad in ('{', '{"agent_skills": []}', '{"workflow": false}', '{"review": {}, "review": {}}',
                    '{"agent_skills": {"gsd-executor": "custom"}}'):
            path = self.write(bad)
            self.assertEqual(gda.gsd_configure(self.repo), 1)
            self.assertEqual(gda.gsd_configure(self.repo, False, True), 1)
            self.assertEqual(path.read_text(), bad)
