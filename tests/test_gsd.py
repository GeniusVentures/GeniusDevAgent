import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402
from test_check import make_tree, write  # noqa: E402
from test_rules import run  # noqa: E402

FRAGMENT = {
    "agent_skills": {"gsd-code-reviewer": ["global:codex-review"]},
    "review": {"models": {"codex": "m1"}, "default_reviewers": ["codex"]},
    "workflow": {"code_review_command": "codex exec -"},
}


class GsdTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.root = base / "clone"
        self.repo = base / "project"
        make_tree(self.root)
        write(self.root / "gsd" / "config.json", json.dumps(FRAGMENT))
        self.cfg = self.repo / ".planning" / "config.json"

    def seed(self, data, newline="\n"):
        text = json.dumps(data, indent=2) + "\n"
        write(self.cfg, text.replace("\n", newline))

    def apply(self):
        return run(gda.gsd_apply, self.root, self.repo)

    def check(self):
        return run(gda.gsd_check, self.root, self.repo)

    def load(self):
        return json.loads(self.cfg.read_text(encoding="utf-8"))

    def test_apply_merges_and_keeps_unrelated_keys_and_order(self) -> None:
        self.seed({"zeta": 1, "review": {"models": {"other": "x"}, "default_reviewers": "old"}, "alpha": 2})
        code, out = self.apply()
        self.assertEqual(code, 0)
        self.assertIn("gsd apply: wrote", out)
        data = self.load()
        self.assertEqual(list(data), ["zeta", "review", "alpha", "agent_skills", "workflow"])
        self.assertEqual(data["review"]["models"], {"other": "x", "codex": "m1"})
        self.assertEqual(data["review"]["default_reviewers"], ["codex"])
        self.assertEqual(list(data["review"]), ["models", "default_reviewers"])

    def test_apply_replaces_non_dict_where_fragment_has_dict(self) -> None:
        self.seed({"review": "nope"})
        self.assertEqual(self.apply()[0], 0)
        self.assertEqual(self.load()["review"], FRAGMENT["review"])

    def test_apply_is_idempotent(self) -> None:
        self.seed({"a": 1})
        self.apply()
        before = self.cfg.read_bytes()
        code, out = self.apply()
        self.assertEqual(code, 0)
        self.assertIn("already matches", out)
        self.assertEqual(self.cfg.read_bytes(), before)

    def test_apply_preserves_crlf(self) -> None:
        self.seed({"a": 1}, "\r\n")
        self.assertEqual(self.apply()[0], 0)
        raw = self.cfg.read_bytes()
        self.assertIn(b"\r\n", raw)
        self.assertNotIn(b"\r\r", raw)
        self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"))

    def test_missing_config_fails(self) -> None:
        for func in (self.apply, self.check):
            code, out = func()
            self.assertEqual(code, 1)
            self.assertIn("not found", out)

    def test_invalid_json_fails_and_file_untouched(self) -> None:
        write(self.cfg, "{nope")
        for func in (self.apply, self.check):
            self.assertEqual(func()[0], 1)
        self.assertEqual(self.cfg.read_text(encoding="utf-8"), "{nope")

    def test_non_object_fails(self) -> None:
        write(self.cfg, "[1]\n")
        self.assertEqual(self.apply()[0], 1)
        self.assertEqual(self.cfg.read_text(encoding="utf-8"), "[1]\n")

    def test_bad_fragment_fails(self) -> None:
        (self.root / "gsd" / "config.json").unlink()
        self.seed({})
        for func in (self.apply, self.check):
            code, out = func()
            self.assertEqual(code, 1)
            self.assertIn("gsd/config.json", out)

    def test_check_ok_after_apply(self) -> None:
        self.seed({"a": 1})
        self.apply()
        code, out = self.check()
        self.assertEqual(code, 0)
        self.assertIn("gsd check: ok", out)

    def test_check_reports_changed_and_missing(self) -> None:
        self.seed({"review": {"models": {"codex": "other"}}})
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn('gsd check: review.models.codex is "other", expected "m1"', out)
        self.assertIn('gsd check: review.default_reviewers is missing, expected ["codex"]', out)
        self.assertIn("gsd check: workflow.code_review_command is missing", out)

    def test_check_list_differs(self) -> None:
        self.seed(FRAGMENT)
        data = self.load()
        data["agent_skills"]["gsd-code-reviewer"] = ["other"]
        self.cfg.write_text(json.dumps(data), encoding="utf-8")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn('agent_skills.gsd-code-reviewer is ["other"], expected ["global:codex-review"]', out)

    def test_check_command_flags_non_object_fragment(self) -> None:
        write(self.root / "gsd" / "config.json", "[]")
        errors = gda.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("gsd/config.json", errors[0])

    def test_check_flags_agent_skill_not_in_repo(self) -> None:
        errors = gda.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("gsd-code-reviewer", errors[0])
        self.assertIn("codex-review", errors[0])

    def test_check_accepts_agent_skill_in_repo(self) -> None:
        write(self.root / "gsd" / "config.json",
              json.dumps({"agent_skills": {"gsd-verifier": ["global:alpha"]}}))
        self.assertEqual(gda.check(self.root), [])

    def test_cli_refuses_home_folder(self) -> None:
        for sub in ("apply", "check"):
            with mock.patch.object(Path, "home", return_value=self.repo):
                self.repo.mkdir(parents=True, exist_ok=True)
                code, out = run(gda.main, ["gsd", sub, str(self.repo)])
            self.assertEqual(code, 1)
            self.assertIn("refusing", out)


if __name__ == "__main__":
    unittest.main()
