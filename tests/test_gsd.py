import json
import tempfile
import unittest
from pathlib import Path

import gda


class GsdConfigTests(unittest.TestCase):
    def test_merge_and_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            path = repo / ".planning" / "config.json"
            path.parent.mkdir()
            path.write_text(json.dumps({"parallelization": True,
                "agent_skills": {"gsd-planner": ["custom", ".claude/skills/architecture-review"]},
                "workflow": {"code_review_command": "old", "code_review_depth": "thorough",
                             "tdd_mode": True, "research": False, "auto_advance": True},
                "review": {"models": {"codex": "custom-model"}, "default_reviewers": ["gemini"]}}))
            self.assertEqual(gda.gsd_configure(repo, True), 1)
            self.assertEqual(gda.gsd_configure(repo), 0)
            result = json.loads(path.read_text())
            self.assertTrue(result["parallelization"])
            self.assertTrue(result["workflow"]["tdd_mode"])
            self.assertEqual(result["workflow"]["code_review_command"], "old")
            self.assertEqual(result["workflow"]["code_review_depth"], "standard")
            self.assertFalse(result["workflow"]["research"])
            self.assertTrue(result["workflow"]["auto_advance"])
            self.assertEqual(result["review"]["default_reviewers"], ["gemini"])
            for gate in ("plan_check", "verifier", "code_review"):
                self.assertIs(result["workflow"][gate], True)
            self.assertEqual(result["review"]["models"]["codex"], "custom-model")
            self.assertIn("custom", result["agent_skills"]["gsd-planner"])
            for agent, names in gda.GSD_SKILLS.items():
                for name in names:
                    self.assertIn("global:" + name, result["agent_skills"][agent])
            before = path.read_bytes()
            self.assertEqual(gda.gsd_configure(repo), 0)
            self.assertEqual(gda.gsd_configure(repo, True), 0)
            self.assertEqual(path.read_bytes(), before)

    def test_default_and_explicit_depth_migration(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            path = repo / ".planning" / "config.json"
            path.parent.mkdir()
            path.write_text(json.dumps({"review": {"default_reviewers": None,
                                                   "models": {"codex": None}}}))
            self.assertEqual(gda.gsd_configure(repo), 0)
            result = json.loads(path.read_text())
            self.assertEqual(result["workflow"]["code_review_depth"], "standard")
            self.assertEqual(result["review"]["default_reviewers"], ["codex"])
            self.assertEqual(result["review"]["models"]["codex"], "gpt-6.2-astra")
            self.assertNotIn("auto_advance", result["workflow"])
            for depth in ("quick", "standard", "deep"):
                result["workflow"]["code_review_depth"] = depth
                path.write_text(json.dumps(result))
                self.assertEqual(gda.gsd_configure(repo), 0)
                self.assertEqual(json.loads(path.read_text())["workflow"]["code_review_depth"], depth)
            # A legacy forced deep value is indistinguishable from an intentional one.
            self.assertEqual(gda.main(["gsd", "configure", str(repo), "--review-depth", "standard"]), 0)
            self.assertEqual(json.loads(path.read_text())["workflow"]["code_review_depth"], "standard")
            self.assertEqual(gda.gsd_configure(repo, True), 0)

    def test_required_gate_conflicts_and_unknown_depth_fail_without_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            path = repo / ".planning" / "config.json"
            path.parent.mkdir()
            for key, value in (("plan_check", False), ("verifier", False),
                               ("code_review", False), ("code_review_depth", "typo")):
                original = json.dumps({"workflow": {key: value}})
                path.write_text(original)
                self.assertEqual(gda.gsd_configure(repo), 1)
                self.assertEqual(path.read_text(), original)

    def test_repo_path_with_another_spelling(self):
        # CI temp folders have a second name (macOS /private/var, Windows 8.3 short names).
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "other").mkdir()
            path = Path(tmp) / ".planning" / "config.json"
            path.parent.mkdir()
            path.write_text("{}")
            self.assertEqual(gda.gsd_configure(Path(tmp) / "other" / ".."), 0)

    def test_invalid_config_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            path = repo / ".planning" / "config.json"
            path.parent.mkdir()
            for bad in ('{', '{"agent_skills": []}', '{"workflow": false}', '{"review": {}, "review": {}}'):
                path.write_text(bad)
                self.assertEqual(gda.gsd_configure(repo), 1)
                self.assertEqual(path.read_text(), bad)
