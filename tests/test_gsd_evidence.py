"""Tests of the evidence gate, gda.py gsd evidence: which review records pass, and which fail.

POLICY and build_evidence_with build the fixtures that test_adoption.py imports.
"""

import copy
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
from unittest import mock

import gda
from test_check import isolate_git

POLICY = "a" * 40
STANDARDS_VERSION = "1.0.0"
# A valid evidence block: every required key with its type, and nothing left open.
# Language names are exactly cpp, dart, python and typescript.
VALID_EVIDENCE = {
    "standards_version": STANDARDS_VERSION,
    "outcome": "no_violations",
    "languages": ["python"],
    "files": [],
    "automated_checks": [
        {
            "tool": "python -m unittest discover -s tests",
            "status": "passed",
            "result": "Ran 3 tests, OK",
            "files": ["tests"],
        }
    ],
    "manual_rules": ["PY-001"],
    "cleanup": {"reviewed_in_full": [], "corrected": 0, "remaining": [], "excluded": []},
    "findings": [],
    "missing_verification": [],
    "exceptions": [],
    "disposition": "pass",
}
FIXED_FINDING = {
    "id": "F-1",
    "rule": "PY-003",
    "severity": "warning",
    "path": "gda.py",
    "line": 12,
    "description": "A magic number.",
    "evidence": "gda.py:12 uses 3.",
    "correction": "Named the constant.",
    "disposition": "fixed",
    "exception": None,
    "origin": "introduced",
}
FINAL_CASES = [
    ("quick/test", "REVIEW.md", "ARCHITECTURE-REVIEW.md"),
    ("phases/23.2-pos-capabilities", "23.2-REVIEW.md", "23.2-ARCHITECTURE-REVIEW.md"),
    ("quick/261206-abc-evidence", "261206-abc-REVIEW.md", "261206-abc-CONSISTENCY-REVIEW.md"),
]


def build_evidence_with(**changes: object) -> Dict[str, object]:
    """Return a copy of the valid block with the given top-level keys replaced."""
    evidence = copy.deepcopy(VALID_EVIDENCE)
    evidence.update(changes)
    return evidence


class GsdEvidenceTests(unittest.TestCase):
    """What gda.py gsd evidence accepts and rejects in a final review record.

    The reviewer engine, the base configuration, the coding-standards pass and its evidence block
    are each checked; the helpers build the fixture repository and its records.
    """

    def setUp(self) -> None:
        """Build a fresh fixture repository and pin the approved standards version for each test."""
        isolate_git(self)
        self.make_fresh_repo()
        # The version is pinned so the gate's version check does not depend on the package's.
        # The rule IDs are not pinned: the gate reads the real package through its tool.
        patcher = mock.patch.object(
            gda, "read_approved_standards_version", return_value=STANDARDS_VERSION
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def make_fresh_repo(self) -> None:
        """Create an empty temporary folder as the repository root, removed at cleanup."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)

    def run_git(self, *args: str) -> str:
        """Run Git in the fixture repository; return its output."""
        return (
            subprocess.check_output(["git", *args], cwd=self.repo, stderr=subprocess.STDOUT)
            .decode()
            .strip()
        )

    def commit(self, message: str) -> str:
        """Stage everything, commit it with the message and return the commit's hash."""
        self.run_git("add", ".")
        self.run_git("commit", "-m", message)
        return self.run_git("rev-parse", "HEAD")

    def make_repo(
        self,
        directory: str,
        base_reviewers: object,
        stage_name: str,
        head_reviewers: Optional[List[str]] = None,
        raw: Optional[str] = None,
        base_files: Optional[Dict[str, str]] = None,
        candidate_files: Optional[Dict[str, str]] = None,
    ) -> Tuple[str, str]:
        """Build a repository with a base and a candidate commit around a task folder.

        The base holds the reviewers' config and files; the candidate may hold a head config and
        candidate files. The task folder gets a PLAN.md, a SUMMARY.md and a supporting review
        without final frontmatter. Return both commit hashes.
        """
        self.run_git("init")
        self.run_git("config", "user.name", "Test")
        self.run_git("config", "user.email", "test@example.invalid")
        config = self.repo / ".planning" / "config.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text(
            raw
            if raw is not None
            else json.dumps({"review": {"default_reviewers": base_reviewers}})
        )
        (self.repo / "source.txt").write_text("base\n")
        for rel, text in ({} if base_files is None else base_files).items():
            path = self.repo / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        base = self.commit("base")
        if head_reviewers is not None:
            config.write_text(json.dumps({"review": {"default_reviewers": head_reviewers}}))
        (self.repo / "source.txt").write_text("candidate\n")
        for rel, text in ({} if candidate_files is None else candidate_files).items():
            path = self.repo / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.task = self.repo / ".planning" / directory
        self.task.mkdir(parents=True)
        (self.task / "PLAN.md").write_text("plan\n")
        (self.task / "SUMMARY.md").write_text("summary\n")
        (self.task / stage_name).write_text(
            "Supporting evidence without final review frontmatter.\n"
        )
        return base, self.commit("candidate")

    def write_record(
        self,
        name: str,
        reviewed: str,
        base: str,
        reviewer: str = "codex/test",
        implementer: Optional[str] = "claude/main",
        coding_standards: Optional[str] = "body",
        pass_text: Optional[str] = "Synthetic pass section.\n",
        evidence: Optional[Union[Dict[str, object], str]] = VALID_EVIDENCE,
    ) -> None:
        """Write a final review record whose frontmatter carries every PR-gate field.

        The pass section carries a json evidence block: the dict given, the text given, or none.
        """
        meta = ["reviewer: " + reviewer]
        if implementer is not None:
            meta.append("implementer: " + implementer)
        meta += [
            "gate_verdict: APPROVED",
            "reviewed_revision: " + reviewed,
            "reviewed_base: " + base,
            "policy_revision: " + POLICY,
            "reasoning_effort: medium",
            "architecture_memory: body",
            "architecture_review: body",
            "consistency_review: body",
            "invocation_evidence: body",
        ]
        if coding_standards is not None:
            meta.append("coding_standards: " + coding_standards)
        body = "Synthetic fixture; not actual review evidence.\n"
        if pass_text is not None:
            body += "\n## Coding standards pass\n\n" + pass_text
            if evidence is not None:
                block = evidence if isinstance(evidence, str) else json.dumps(evidence, indent=2)
                body += "\n```json\n" + block + "\n```\n"
        (self.task / name).write_text("---\n" + "\n".join(meta) + "\n---\n" + body)

    def assert_rejected(self, **kwargs: object) -> str:
        """Build a fresh fixture and write a record with the given evidence.

        Returns:
            The rejection.
        """
        self.make_fresh_repo()
        base, reviewed = self.make_repo(
            "quick/test",
            ["codex"],
            "ARCHITECTURE-REVIEW.md",
            base_files=kwargs.pop("base_files", None),
            candidate_files=kwargs.pop("candidate_files", None),
        )
        self.write_record("REVIEW.md", reviewed, base, **kwargs)
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1, err)
        return err

    def assert_accepted(self, **kwargs: object) -> None:
        """Build a fresh fixture, write a record with the given evidence, and require a pass."""
        self.make_fresh_repo()
        base, reviewed = self.make_repo(
            "quick/test",
            ["codex"],
            "ARCHITECTURE-REVIEW.md",
            base_files=kwargs.pop("base_files", None),
            candidate_files=kwargs.pop("candidate_files", None),
        )
        self.write_record("REVIEW.md", reviewed, base, **kwargs)
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 0, err)

    def run_evidence_gate(self, base: str, head: str, policy: str = POLICY) -> Tuple[int, str]:
        """Run the evidence gate on the fixture and return its exit code and stderr."""
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = gda.check_gsd_evidence(self.repo, base, head, policy)
        return code, stderr.getvalue()

    def test_final_record_names_pass(self) -> None:
        """A final record under each accepted name passes, and fails for another policy as stale."""
        for directory, final_name, stage_name in FINAL_CASES:
            with self.subTest(directory=directory):
                base, reviewed = self.make_repo(directory, ["codex"], stage_name)
                self.write_record(final_name, reviewed, base)
                head = self.commit("review")
                self.assertEqual(self.run_evidence_gate(base, head)[0], 0)
                code, err = self.run_evidence_gate(base, head, "b" * 40)
                self.assertEqual(code, 1)
                self.assertIn("stale base or policy", err)

    def test_fallback_engine_listed_in_base_config_passes(self) -> None:
        """A reviewer engine listed in the base config passes even when it is not the primary."""
        base, reviewed = self.make_repo("quick/test", ["codex", "gemini"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="gemini/flash")
        head = self.commit("review")
        self.assertEqual(self.run_evidence_gate(base, head)[0], 0)

    def test_engine_only_listed_in_head_config_fails(self) -> None:
        """A reviewer engine listed only in the head config fails; the gate reads the base list."""
        base, reviewed = self.make_repo(
            "quick/test", ["codex"], "ARCHITECTURE-REVIEW.md", head_reviewers=["codex", "gemini"]
        )
        self.write_record("REVIEW.md", reviewed, base, reviewer="gemini/flash")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("not in base review.default_reviewers", err)

    def test_arbitrary_engine_fails(self) -> None:
        """A reviewer engine nobody listed in the base config fails."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="qwen/2.5")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("not in base review.default_reviewers", err)

    def test_reviewer_equals_implementer_engine_fails(self) -> None:
        """A reviewer from the implementer's engine fails as self-review."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="codex/x", implementer="codex/y")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("equals implementer engine", err)

    def test_missing_implementer_fails(self) -> None:
        """A record without an implementer fails, and the message says so."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, implementer=None)
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("implementer", err)

    def test_missing_coding_standards_evidence_fails(self) -> None:
        """A record without the coding_standards reference is not a passing review."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, coding_standards=None)
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("missing coding_standards evidence reference", err)

    def test_coding_standards_reference_without_pass_section_fails(self) -> None:
        """A coding_standards reference whose body has no pass section does not pass."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, pass_text=None)
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("missing coding standards pass section", err)

    def test_quoted_pass_heading_does_not_pass_the_gate(self) -> None:
        """A pass heading that exists only inside a code fence does not pass the gate."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, pass_text=None)
        with (self.task / "REVIEW.md").open("a", encoding="utf-8") as record:
            record.write("\n```markdown\n## Coding standards pass\nquoted template\n```\n")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("missing coding standards pass section", err)

    def test_malformed_reviewer_field_fails(self) -> None:
        """A reviewer field without an engine and model fails, and the message names the shape."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="codex")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("reviewer must be", err)

    def test_padded_implementer_engine_still_counts_as_self_review(self) -> None:
        """Spaces around the implementer's engine do not hide a self-review."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="codex/x", implementer="codex /y")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("equals implementer engine", err)

    def test_malformed_base_default_reviewers_fails_closed(self) -> None:
        """A base default_reviewers that is no list of texts fails closed, authorizing nothing."""
        # A dict (or null/string) at the base revision is malformed configuration,
        # reported distinctly from an unlisted reviewer, and authorizes nothing.
        base, reviewed = self.make_repo("quick/test", {"gemini": False}, "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="gemini/x")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("malformed base reviewer configuration", err)

    def test_duplicate_base_reviewer_key_fails(self) -> None:
        """A base config with a duplicate default_reviewers key fails as malformed configuration."""
        # Plain json.loads would keep the last duplicate key and authorize it.
        raw = '{"review": {"default_reviewers": ["codex"], "default_reviewers": ["gemini"]}}'
        base, reviewed = self.make_repo("quick/test", None, "ARCHITECTURE-REVIEW.md", raw=raw)
        self.write_record("REVIEW.md", reviewed, base, reviewer="gemini/x")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("malformed base reviewer configuration", err)
        self.assertNotIn("not in base review.default_reviewers", err)

    def test_null_member_in_base_reviewers_fails(self) -> None:
        """A null member in the base reviewers invalidates the whole list; it is not filtered."""
        # A malformed member must invalidate the whole list, not be filtered
        # out while the valid strings still authorize.
        base, reviewed = self.make_repo("quick/test", ["codex", None], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="codex/x")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("malformed base reviewer configuration", err)
        self.assertNotIn("not in base review.default_reviewers", err)

    def test_supporting_doc_edited_after_approval_fails(self) -> None:
        """Editing a supporting review document after approval fails: reviewed content changed."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base)
        head = self.commit("review")
        self.assertEqual(self.run_evidence_gate(base, head)[0], 0)
        (self.task / "ARCHITECTURE-REVIEW.md").write_text("Changed after approval.\n")
        stale = self.commit("edit supporting review")
        code, err = self.run_evidence_gate(base, stale)
        self.assertEqual(code, 1)
        self.assertIn("reviewed content changed after approval", err)

    def test_source_edited_after_review_fails(self) -> None:
        """Editing a source file after the review commit fails the record as stale."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base)
        head = self.commit("review")
        self.assertEqual(self.run_evidence_gate(base, head)[0], 0)
        (self.repo / "source.txt").write_text("changed after review\n")
        stale = self.commit("stale")
        self.assertEqual(self.run_evidence_gate(base, stale)[0], 1)

    def test_record_without_evidence_block_fails(self) -> None:
        """A real pass section with no json block is not a pass."""
        self.assertIn(
            "REVIEW.md: missing coding standards evidence block",
            self.assert_rejected(evidence=None),
        )

    def test_block_outside_the_pass_section_is_not_evidence(self) -> None:
        """A json block under another heading does not serve the pass section."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, evidence=None)
        with (self.task / "REVIEW.md").open("a", encoding="utf-8") as record:
            record.write("\n## Other\n\n```json\n{}\n```\n")
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 1)
        self.assertIn("REVIEW.md: missing coding standards evidence block", err)

    def test_evidence_that_is_not_json_or_not_an_object_fails(self) -> None:
        """Every rejection below is reported after the record's path."""
        cases = [
            ("{not json", "coding standards evidence is not valid JSON"),
            (
                '{"outcome": "findings", "outcome": "no_violations"}',
                "coding standards evidence is not valid JSON",
            ),
            ("[1, 2]", "coding standards evidence is not a JSON object"),
        ]
        for block, message in cases:
            with self.subTest(block=block):
                self.assertIn("REVIEW.md: " + message, self.assert_rejected(evidence=block))

    def test_every_required_key_is_checked_with_its_type(self) -> None:
        """Every required key is rejected when missing or of the wrong type.

        Every list key is rejected when it holds a non-text.
        """
        missing_or_wrong = "is missing or has the wrong type"
        for key in (
            "standards_version",
            "outcome",
            "languages",
            "files",
            "automated_checks",
            "manual_rules",
            "cleanup",
            "findings",
            "missing_verification",
            "exceptions",
            "disposition",
        ):
            with self.subTest(key=key):
                evidence = build_evidence_with()
                del evidence[key]
                self.assertIn(
                    f"REVIEW.md: coding standards evidence: {key} {missing_or_wrong}",
                    self.assert_rejected(evidence=evidence),
                )
        for key, wrong in (
            ("languages", "Python"),
            ("files", "gda.py"),
            ("cleanup", []),
            ("findings", {}),
            ("disposition", None),
            ("exceptions", "EX-1"),
        ):
            with self.subTest(key=key, wrong=wrong):
                self.assertIn(
                    f"REVIEW.md: coding standards evidence: {key} {missing_or_wrong}",
                    self.assert_rejected(evidence=build_evidence_with(**{key: wrong})),
                )
        for key in ("languages", "files", "manual_rules", "exceptions"):
            with self.subTest(key=key, wrong=[1]):
                self.assertIn(
                    f"REVIEW.md: coding standards evidence: {key} must be a list of text",
                    self.assert_rejected(evidence=build_evidence_with(**{key: [1]})),
                )

    def test_standards_version_must_equal_the_approved_package(self) -> None:
        """The evidence block's standards_version must equal the approved package's version."""
        self.assertIn(
            "REVIEW.md: coding standards evidence: "
            "standards version differs from the approved package",
            self.assert_rejected(evidence=build_evidence_with(standards_version="0.9.0")),
        )

    def test_outcome_requirements(self) -> None:
        """not_applicable needs a reason; every other outcome needs languages and manual rules."""
        cases = [
            (
                build_evidence_with(outcome="not_applicable", languages=[]),
                "coding standards evidence: not_applicable needs a reason",
            ),
            (
                build_evidence_with(outcome="no_violations", languages=[]),
                "coding standards evidence: no_violations needs a non-empty languages",
            ),
            (
                build_evidence_with(outcome="findings", findings=[FIXED_FINDING], manual_rules=[]),
                "coding standards evidence: findings needs a non-empty manual_rules",
            ),
            (
                build_evidence_with(outcome="generated_only", languages=["cobol"]),
                "coding standards evidence: unknown language cobol",
            ),
            (
                build_evidence_with(outcome="perhaps"),
                "coding standards evidence: outcome is missing or has the wrong type",
            ),
        ]
        for evidence, message in cases:
            with self.subTest(message=message):
                self.assertIn("REVIEW.md: " + message, self.assert_rejected(evidence=evidence))

    def test_three_legitimate_outcomes_pass(self) -> None:
        """The outcomes no_violations, findings, not_applicable and generated_only each pass."""
        self.assert_accepted(evidence=build_evidence_with(outcome="no_violations"))
        self.assert_accepted(
            evidence=build_evidence_with(outcome="findings", findings=[FIXED_FINDING])
        )
        self.assert_accepted(
            evidence=build_evidence_with(
                outcome="not_applicable",
                languages=[],
                manual_rules=[],
                reason="No covered-language source in the diff.",
            )
        )
        self.assert_accepted(
            evidence=build_evidence_with(outcome="generated_only", manual_rules=["CLEAN-001"])
        )

    def test_automated_checks(self) -> None:
        """Every automated check names a tool, a status, a result and its files.

        A check that ran lists its files; one that passed carries its result. A mixed list passes.
        """
        must_name = (
            "coding standards evidence: automated_checks[0] must name a tool, a status, a result "
            "and its files"
        )
        ran = "a check that ran must list the files it covered"
        for entry, message in (
            ({"status": "passed", "result": "ok"}, must_name),
            ({"tool": "unittest", "status": "green", "result": "ok"}, must_name),
            ({"tool": "unittest", "status": "passed", "result": "ok"}, must_name),
            ({"tool": "unittest", "status": "passed", "result": "ok", "files": "tests"}, must_name),
            (
                {"tool": "unittest", "status": "passed", "result": " ", "files": ["tests"]},
                "a check that passed must carry its result",
            ),
            ({"tool": "unittest", "status": "passed", "result": "ok", "files": []}, ran),
            ({"tool": "unittest", "status": "failed", "result": "one warning", "files": []}, ran),
        ):
            with self.subTest(entry=entry):
                evidence = build_evidence_with(automated_checks=[entry])
                self.assertIn("REVIEW.md: " + message, self.assert_rejected(evidence=evidence))
        self.assert_accepted(
            evidence=build_evidence_with(
                automated_checks=[
                    {"tool": "clang-tidy", "status": "not_run", "result": "", "files": []},
                    {"tool": "clang-format", "status": "failed", "result": "", "files": ["a.cc"]},
                    {
                        "tool": "unittest",
                        "status": "passed",
                        "result": "Ran 3 tests, OK",
                        "files": ["tests"],
                    },
                ]
            )
        )

    def test_cited_rules_must_be_rules_of_the_package(self) -> None:
        """A finding's rule and every manual rule name a rule of the approved package.

        A well-formed ID that is no rule does not pass.
        """
        unknown = dict(FIXED_FINDING, rule="ZZZ-999")
        self.assertIn(
            "REVIEW.md: coding standards evidence: findings[0].rule ZZZ-999 is not a rule of the "
            "approved package",
            self.assert_rejected(
                evidence=build_evidence_with(outcome="findings", findings=[unknown])
            ),
        )
        for rule_id in ("checked everything by hand", "PY-999", "py-001", "CPP-20"):
            with self.subTest(rule=rule_id):
                evidence = build_evidence_with(manual_rules=[rule_id])
                self.assertIn(
                    f"REVIEW.md: coding standards evidence: manual_rules names {rule_id}, which is "
                    "not a rule of the approved package",
                    self.assert_rejected(evidence=evidence),
                )
        # The IDs the fixtures use are rules of the real package.
        self.assertIn(FIXED_FINDING["rule"], gda.list_package_rule_ids())
        self.assertIn("CLEAN-001", gda.list_package_rule_ids())

    def test_findings(self) -> None:
        """Each finding carries every field with its type, a known rule and a valid disposition.

        The outcome must match the findings; a finding the cleanup records as existing passes.
        """

        def without(key: str) -> Dict[str, object]:
            """Return the finding without one field."""
            return {k: v for k, v in FIXED_FINDING.items() if k != key}

        cases = [
            (
                build_evidence_with(outcome="findings", findings=[]),
                "outcome does not match the findings",
            ),
            (
                build_evidence_with(outcome="no_violations", findings=[FIXED_FINDING]),
                "outcome does not match the findings",
            ),
            (
                build_evidence_with(outcome="findings", findings=[without("correction")]),
                "coding standards evidence: findings[0].correction "
                "is missing or has the wrong type",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, rule="PY-1")]
                ),
                "coding standards evidence: findings[0].rule is not a rule identifier",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, disposition="open")]
                ),
                "unaccepted coding standards finding F-1",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, severity="info")]
                ),
                "coding standards evidence: findings[0].severity must be warning or critical",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, disposition="wontfix")]
                ),
                "coding standards evidence: findings[0].disposition "
                "must be fixed, accepted or open",
            ),
            (
                build_evidence_with(outcome="findings", findings=[dict(FIXED_FINDING, line="12")]),
                "coding standards evidence: findings[0].line is missing or has the wrong type",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, exception=3)]
                ),
                "coding standards evidence: findings[0].exception is missing or has the wrong type",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, origin="inherited")]
                ),
                "coding standards evidence: findings[0].origin is missing or has the wrong type",
            ),
            (
                build_evidence_with(outcome="findings", findings=[without("origin")]),
                "coding standards evidence: findings[0].origin is missing or has the wrong type",
            ),
        ]
        for evidence, message in cases:
            with self.subTest(message=message):
                self.assertIn("REVIEW.md: " + message, self.assert_rejected(evidence=evidence))
        # A violation that the full-file cleanup found in a modified file is recorded as existing.
        self.assert_accepted(
            evidence=build_evidence_with(
                outcome="findings",
                findings=[dict(FIXED_FINDING, origin="existing")],
                cleanup={
                    "reviewed_in_full": ["gda.py"],
                    "corrected": 1,
                    "remaining": [],
                    "excluded": [],
                },
            )
        )

    def test_missing_verification_entries_need_check_impact_and_exception(self) -> None:
        """A missing-verification entry names a check, an impact and an exception, possibly null."""
        must_have = (
            "coding standards evidence: missing_verification[0] "
            "must have check, impact and exception"
        )
        for entry in (
            {"check": "clang-tidy"},
            {"check": "clang-tidy", "impact": "unknown", "exception": 4},
            "not an object",
        ):
            with self.subTest(entry=entry):
                evidence = build_evidence_with(missing_verification=[entry])
                self.assertIn("REVIEW.md: " + must_have, self.assert_rejected(evidence=evidence))
        self.assert_accepted(
            evidence=build_evidence_with(
                missing_verification=[
                    {"check": "clang-tidy", "impact": "unknown", "exception": None}
                ]
            )
        )

    def test_cleanup_cross_check_against_changed_source_files(self) -> None:
        """Every changed source file is reviewed in full or excluded with a reason, tests too.

        Files outside the covered suffixes, under .planning or deleted are not demanded, and the
        cleanup counts must agree.
        """
        code = {
            "tool.py": "x = 1\n",
            "lib/component.dart": "void main() {}\n",
            "web/app.tsx": "export {}\n",
            "src/unit.cc": "int main() { return 0; }\n",
        }
        names = sorted(code)
        not_listed = f"REVIEW.md: {names[0]} was changed but is not in the reviewed files"
        not_reviewed = f"REVIEW.md: {names[0]} was changed but is not reviewed in full or excluded"
        # A changed file that is missing from the files list is named for that omission, even
        # when it is listed as reviewed in full.
        self.assertIn(not_listed, self.assert_rejected(candidate_files=code))
        self.assertIn(
            not_listed,
            self.assert_rejected(
                candidate_files=code,
                evidence=build_evidence_with(
                    files=[],
                    cleanup={
                        "reviewed_in_full": names,
                        "corrected": len(names),
                        "remaining": [],
                        "excluded": [],
                    },
                ),
            ),
        )
        self.assertIn(
            not_reviewed,
            self.assert_rejected(candidate_files=code, evidence=build_evidence_with(files=names)),
        )
        reviewed = build_evidence_with(
            files=names,
            cleanup={
                "reviewed_in_full": names,
                "corrected": len(names),
                "remaining": [],
                "excluded": [],
            },
        )
        self.assert_accepted(candidate_files=code, evidence=reviewed)
        excluded = build_evidence_with(
            files=names,
            cleanup={
                "reviewed_in_full": names[:-1],
                "corrected": 0,
                "remaining": [],
                "excluded": [{"path": names[-1], "reason": "generated"}],
            },
        )
        self.assert_accepted(candidate_files=code, evidence=excluded)
        for bad in (
            {"reviewed_in_full": names, "corrected": "3", "remaining": [], "excluded": []},
            {"reviewed_in_full": names, "corrected": 0, "excluded": []},
            {"reviewed_in_full": names, "corrected": 0, "remaining": [1], "excluded": []},
            {
                "reviewed_in_full": names,
                "corrected": 0,
                "remaining": [],
                "excluded": [{"path": names[-1]}],
            },
        ):
            with self.subTest(cleanup=bad):
                evidence = build_evidence_with(files=names, cleanup=bad)
                self.assertIn(
                    "REVIEW.md: coding standards evidence: cleanup",
                    self.assert_rejected(candidate_files=code, evidence=evidence),
                )
        # Files outside the covered suffixes and under .planning/ are not cross-checked.
        self.assert_accepted(
            candidate_files={
                "notes.txt": "text\n",
                ".planning/helper.py": "x = 1\n",
                "tool.py": "x = 1\n",
            },
            evidence=build_evidence_with(
                files=["tool.py"],
                cleanup={
                    "reviewed_in_full": ["tool.py"],
                    "corrected": 1,
                    "remaining": [],
                    "excluded": [],
                },
            ),
        )
        # A file deleted in the pull request no longer exists at the head and is not required.
        self.make_fresh_repo()
        base, _ = self.make_repo(
            "quick/test", ["codex"], "ARCHITECTURE-REVIEW.md", base_files={"gone.c": "int x;\n"}
        )
        (self.repo / "gone.c").unlink()
        reviewed = self.commit("delete gone.c")
        self.write_record("REVIEW.md", reviewed, base)
        head = self.commit("review")
        code, err = self.run_evidence_gate(base, head)
        self.assertEqual(code, 0, err)
        # A test module is source like any other: test files are not exempt.
        tests = {"tests/test_unit.py": "x = 1\n"}
        self.assertIn(
            "REVIEW.md: tests/test_unit.py was changed but is not in the reviewed files",
            self.assert_rejected(candidate_files=tests),
        )
        self.assert_accepted(
            candidate_files=tests,
            evidence=build_evidence_with(
                files=["tests/test_unit.py"],
                languages=["python"],
                cleanup={
                    "reviewed_in_full": ["tests/test_unit.py"],
                    "corrected": 1,
                    "remaining": [],
                    "excluded": [],
                },
            ),
        )

    def test_exceptions_must_be_approved_at_the_base_revision(self) -> None:
        """An exception must be approved at the base revision.

        On a finding it must also cover that finding's rule.
        """
        approved = {
            "standards-exceptions.json": json.dumps(
                {"repository": "x", "exceptions": [{"id": "EX-1", "rule": "PY-003"}]}
            )
        }
        finding = dict(FIXED_FINDING, disposition="accepted", exception="EX-1")
        not_at_base = "is not approved at the base revision"
        self.assertIn(
            f"REVIEW.md: exception EX-1 {not_at_base}",
            self.assert_rejected(
                evidence=build_evidence_with(outcome="findings", findings=[finding])
            ),
        )
        self.assertIn(
            f"REVIEW.md: exception EX-9 {not_at_base}",
            self.assert_rejected(
                base_files=approved,
                evidence=build_evidence_with(
                    outcome="findings", findings=[dict(finding, exception="EX-9")]
                ),
            ),
        )
        self.assertIn(
            f"REVIEW.md: exception EX-1 {not_at_base}",
            self.assert_rejected(evidence=build_evidence_with(exceptions=["EX-1"])),
        )
        self.assertIn(
            f"REVIEW.md: exception EX-9 {not_at_base}",
            self.assert_rejected(
                base_files=approved, evidence=build_evidence_with(exceptions=["EX-9"])
            ),
        )
        self.assert_accepted(base_files=approved, evidence=build_evidence_with(exceptions=["EX-1"]))
        self.assert_accepted(
            base_files=approved,
            evidence=build_evidence_with(outcome="findings", findings=[finding]),
        )
        self.assert_accepted(
            base_files=approved,
            evidence=build_evidence_with(
                missing_verification=[
                    {"check": "clang-tidy", "impact": "unknown", "exception": "EX-1"}
                ]
            ),
        )
        # An exception the change itself adds approves nothing: the file exists only at the head,
        # so a gate that read the head instead of the base would accept it.
        added_by_change = {"standards-exceptions.json": approved["standards-exceptions.json"]}
        self.assertIn(
            f"REVIEW.md: exception EX-1 {not_at_base}",
            self.assert_rejected(
                candidate_files=added_by_change, evidence=build_evidence_with(exceptions=["EX-1"])
            ),
        )
        # An exception covers the one rule it names: on a finding about another rule it excuses
        # nothing, and an entry that names no rule approves nothing.
        self.assertIn(
            "REVIEW.md: exception EX-1 does not cover rule PY-004",
            self.assert_rejected(
                base_files=approved,
                evidence=build_evidence_with(
                    outcome="findings", findings=[dict(finding, rule="PY-004")]
                ),
            ),
        )
        ruleless = {
            "standards-exceptions.json": json.dumps(
                {"repository": "x", "exceptions": [{"id": "EX-1"}]}
            )
        }
        self.assertIn(
            f"REVIEW.md: exception EX-1 {not_at_base}",
            self.assert_rejected(
                base_files=ruleless, evidence=build_evidence_with(exceptions=["EX-1"])
            ),
        )


class MarkdownSectionTests(unittest.TestCase):
    """The gate's heading check must accept a real section and reject look-alikes.

    HEADING is looked for; each body in REAL_SECTIONS holds one, none in LOOK_ALIKES does.
    """

    HEADING = gda.CODING_STANDARDS_PASS_HEADING
    # Each body holds one real pass section; all of them must be accepted.
    REAL_SECTIONS = (
        "## Coding standards pass\n\nNo violations in the two Python files.\n",
        "## Coding standards pass (round 2)\r\n\r\nFindings below.\r\n",
        "##  Coding standards pass\t\n\n```text\nengine result\n```\n",
        "## Coding standards pass\n\n### Python\n\nNo violations.\n",
        "## Coding standards pass\n\n#### CS-01: Magic number\n**File:** `a.py:12`\n",
        "## Coding standards pass\n\n#123 fixed the issue.\n",
        "- ```python\n  x = 1\n  ```\n\n## Coding standards pass\n\ncontent\n",
        "- ```python\n\n## Coding standards pass\n\ncontent\n",
        "## Coding standards pass\n\n<!-- validated -->\n\n| Check | Result |\n| --- | --- |\n",
        "## Coding standards pass\n\n---\n\n## Coding standards pass\n\ncontent\n",
        "````markdown\n```markdown\n## Coding standards pass\nquoted\n```\n````\n\n"
        "## Coding standards pass\n\nReal content.\n",
        "## Summary\n\nThe `<!--` in base.html:40 is never closed.\n\n"
        "## Coding standards pass\n\nNo violations.\n",
        "## Summary\n\nStray `<!--` in index.html.\n\n"
        "## Coding standards pass\n\nNo violations.\n\n"
        "## Evidence\n\n<!-- placeholder -->\n",
        "## Summary\n\nThe <!-- marker is stray.\n\n## Coding standards pass\n\nNo violations.\n",
        "``` `code`\n## Coding standards pass\n\ncontent\n",
    )
    # No body holds a real pass section; all of them must be rejected.
    LOOK_ALIKES = (
        "```markdown\n## Coding standards pass\nquoted template\n```\n## Evidence\nrun\n",
        "~~~markdown\n## Coding standards pass\nquoted template\n~~~\n## Evidence\nrun\n",
        "```\nThe template:\n```markdown\n## Coding standards pass\n\nResult: none\n```\n```\n",
        "~~~markdown\nQuoted template:\n```\n## coding standards pass\n| Check | Result |\n"
        "```\n~~~\n",
        "  ## Coding standards pass\n  indented heading\n",
        "> ## Coding standards pass\n> quoted heading\n",
        "## Coding standards passed to owner\ncontent\n",
        "## Coding standards pass\n\n## Invocation evidence\ncontent\n",
        "## Coding standards pass\n\n   ## Invocation evidence\ncontent\n",
        "## coding standards pass\n---\n",
        "# Review\n\n## Coding standards pass\n\n---\n\n## Architecture memory\n\nNothing.\n",
        "## coding standards pass\n<!-- TODO -->\n",
        "# Review\n\n## Coding standards pass\n\n<!-- no pass was run -->\n\n## Evidence\nrun\n",
        "<!--\n## coding standards pass\nplaceholder\n-->\n\n## Summary\n",
        "## Evidence\n\n- ```bash\n  $ gda.py check\n  gsd: 0 errors\n```\n\n"
        "## Coding standards pass\n\nNo violations.\n",
        "## Coding standards pass\n\n[codex]: https://github.com/openai/codex\n",
        "````\n- ```\n## coding standards pass\n\ncontent\n```\n",
        "## Coding standards pass\n",
        "",
    )

    def test_has_markdown_section_accepts_a_real_section(self) -> None:
        """A heading at column 0 with content passes, however the section is laid out."""
        for body in self.REAL_SECTIONS:
            with self.subTest(body=body):
                self.assertTrue(gda.has_markdown_section(body, self.HEADING))

    def test_has_markdown_section_rejects_look_alikes(self) -> None:
        """A quoted, indented, longer or empty heading is not a recorded pass."""
        for body in self.LOOK_ALIKES:
            with self.subTest(body=body):
                self.assertFalse(gda.has_markdown_section(body, self.HEADING))
