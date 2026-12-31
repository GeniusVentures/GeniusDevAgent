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
import standards_tool as tool
from test_check import isolate_git

POLICY = "a" * 40
STANDARDS_VERSION = "1.0.0"
# A valid evidence block: every required key with its type, and nothing left open.
# Language names are exactly cpp, dart, python and typescript.
# An automated check that ran, carrying what REV-005 asks of a tool run.
PASSED_CHECK = {
    "tool": "python -m unittest discover -s tests",
    "version": "Python 3.13.0",
    "command": "python -m unittest discover -s tests",
    "status": "passed",
    "exit_status": 0,
    "result": "Ran 3 tests, OK",
    "files": ["tests"],
}
# A check that did not run: what a run would carry is null, and the result says why.
NOT_RUN_CHECK = {
    "tool": "clang-tidy",
    "version": None,
    "command": None,
    "status": "not_run",
    "exit_status": None,
    "result": "clang-tidy is not installed on this machine",
    "files": [],
}
# A valid evidence block: every required key with its type, and nothing left open.
# Language names are exactly cpp, dart, python and typescript. Its one file is the file the
# finding fixture cites: a finding must cite a file the record lists.
VALID_EVIDENCE = {
    "standards_version": STANDARDS_VERSION,
    "outcome": "no_violations",
    "languages": ["python"],
    "files": ["gda.py"],
    "automated_checks": [PASSED_CHECK],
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
    "approval": None,
    "origin": "introduced",
}
# An approval: the kind the exceptions entry of PY-003 names, and the record of who gave it.
TEAM_LEAD = {"kind": "team-lead", "reference": "Team lead, 2026-12-30"}
# A finding left standing, and the cleanup of a record that leaves it.
ACCEPTED_FINDING = dict(FIXED_FINDING, disposition="accepted", approval=TEAM_LEAD)
ACCEPTING_CLEANUP = {
    "reviewed_in_full": ["gda.py"],
    "corrected": 0,
    "remaining": ["F-1"],
    "excluded": [],
}
# What a missing check is recorded with: its impact, and the rule an exception on it covers.
MISSING = {"check": "clang-tidy", "impact": "unknown", "rule": None, "exception": None}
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


def without(entry: Dict[str, object], key: str) -> Dict[str, object]:
    """Return a copy of a dict without one key."""
    return {name: value for name, value in entry.items() if name != key}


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

        One that ran also carries its version, its command and its exit status, and lists the files
        it covered. One that did not run carries null where a run reports those, and its result
        says why it did not run.
        """
        at = "REVIEW.md: coding standards evidence: automated_checks[0]"
        must_name = at + " must name a tool, a status, a result and its files"
        cases = [
            ({"status": "passed", "result": "ok"}, must_name),
            ({"tool": "unittest", "status": "green", "result": "ok"}, must_name),
            ({"tool": "unittest", "status": "passed", "result": "ok"}, must_name),
            ({"tool": "unittest", "status": "passed", "result": "ok", "files": "tests"}, must_name),
            (
                {"tool": "unittest", "status": ["passed"], "result": "ok", "files": ["tests"]},
                must_name,
            ),
            (
                {"tool": "unittest", "status": "passed", "result": " ", "files": ["tests"]},
                "REVIEW.md: a check must carry its result",
            ),
            (
                dict(PASSED_CHECK, files=[]),
                "REVIEW.md: a check that ran must list the files it covered",
            ),
            (
                dict(PASSED_CHECK, status="failed", result="one warning", files=[]),
                "REVIEW.md: a check that ran must list the files it covered",
            ),
            (without(PASSED_CHECK, "version"), at + ".version is missing or has the wrong type"),
            (without(PASSED_CHECK, "command"), at + ".command is missing or has the wrong type"),
            (
                without(PASSED_CHECK, "exit_status"),
                at + ".exit_status is missing or has the wrong type",
            ),
            (
                dict(PASSED_CHECK, exit_status=True),
                at + ".exit_status is missing or has the wrong type",
            ),
            (
                dict(PASSED_CHECK, exit_status="0"),
                at + ".exit_status is missing or has the wrong type",
            ),
            (
                dict(PASSED_CHECK, exit_status=1),
                "REVIEW.md: a check that passed exited with a status other than 0",
            ),
            (dict(NOT_RUN_CHECK, result=""), "REVIEW.md: a check must carry its result"),
        ]
        for key in ("version", "command", "exit_status"):
            cases.append(
                (
                    dict(NOT_RUN_CHECK, **{key: "0"}),
                    at + f".{key} is not null for a check that did not run",
                )
            )
        for entry, message in cases:
            with self.subTest(entry=entry):
                evidence = build_evidence_with(automated_checks=[entry])
                self.assertIn(message, self.assert_rejected(evidence=evidence))
        # A passed check beside a missing one: the missing one is recorded with its impact.
        self.assert_accepted(
            evidence=build_evidence_with(
                automated_checks=[PASSED_CHECK, NOT_RUN_CHECK], missing_verification=[MISSING]
            )
        )

    def test_a_failed_check_needs_findings_and_a_missing_check_its_entry(self) -> None:
        """A failed check has its violations as findings; a check that did not run is recorded."""
        failed = dict(
            PASSED_CHECK, status="failed", exit_status=1, result="gda.py:12: magic number"
        )
        self.assertIn(
            "REVIEW.md: a failed check must have its violations recorded as findings",
            self.assert_rejected(evidence=build_evidence_with(automated_checks=[failed])),
        )
        self.assert_accepted(
            evidence=build_evidence_with(
                outcome="findings", findings=[FIXED_FINDING], automated_checks=[failed]
            )
        )
        for status in ("not_run", "unavailable"):
            with self.subTest(status=status):
                self.assertIn(
                    "REVIEW.md: clang-tidy did not run and has no missing_verification entry",
                    self.assert_rejected(
                        evidence=build_evidence_with(
                            automated_checks=[dict(NOT_RUN_CHECK, status=status)]
                        )
                    ),
                )

    def test_a_record_names_its_checks_or_its_missing_ones(self) -> None:
        """Silence is no evidence: a record that ran no check says which one is missing."""
        for outcome in ("no_violations", "generated_only"):
            with self.subTest(outcome=outcome):
                self.assertIn(
                    f"REVIEW.md: coding standards evidence: {outcome} needs an automated check "
                    "or a missing verification",
                    self.assert_rejected(
                        evidence=build_evidence_with(outcome=outcome, automated_checks=[])
                    ),
                )
        # A check that could not be run stands in missing_verification, with its impact.
        self.assert_accepted(
            evidence=build_evidence_with(automated_checks=[], missing_verification=[MISSING])
        )
        # A change with no covered-language source has nothing to run a tool on.
        self.assert_accepted(
            evidence=build_evidence_with(
                outcome="not_applicable",
                languages=[],
                manual_rules=[],
                reason="No covered-language source in the diff.",
                automated_checks=[],
            )
        )

    def test_a_finding_cites_a_listed_file(self) -> None:
        """A finding cites a file the record lists.

        A violation the cleanup found cites a file the cleanup reviewed in full.
        """
        at = "REVIEW.md: coding standards evidence"
        elsewhere = dict(FIXED_FINDING, path="other.py")
        self.assertIn(
            f"{at}: findings[0] cites other.py, which is not in the reviewed files",
            self.assert_rejected(
                evidence=build_evidence_with(outcome="findings", findings=[elsewhere])
            ),
        )
        self.assert_accepted(
            evidence=build_evidence_with(
                outcome="findings", findings=[elsewhere], files=["other.py"]
            )
        )
        self.assertIn(
            f"{at}: findings[0] is existing and cites gda.py, which is not reviewed in full",
            self.assert_rejected(
                evidence=build_evidence_with(
                    outcome="findings",
                    findings=[dict(FIXED_FINDING, origin="existing")],
                    cleanup={
                        "reviewed_in_full": [],
                        "corrected": 1,
                        "remaining": [],
                        "excluded": [],
                    },
                )
            ),
        )

    def test_disposition_must_be_a_pass(self) -> None:
        """Only a record whose overall disposition is a pass passes the gate."""
        for disposition in ("", "   ", "fail", "FAIL", "passed"):
            with self.subTest(disposition=disposition):
                self.assertIn(
                    "REVIEW.md: coding standards evidence: disposition is not a pass",
                    self.assert_rejected(evidence=build_evidence_with(disposition=disposition)),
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
        rule_ids, _ = gda.read_package_rules()
        self.assertIn(FIXED_FINDING["rule"], rule_ids)
        self.assertIn("CLEAN-001", rule_ids)

    def test_languages_are_the_package_languages(self) -> None:
        """The languages the gate accepts are the package's, and each has a file suffix.

        The gate names them in its own vocabulary and the tool in its own. A language added to the
        package and not to the gate would be refused in every review record that names it. A
        language the gate accepts and no file suffix maps to would never be required in a record.
        """
        self.assertEqual(set(gda.EVIDENCE_LANGUAGES), {language for language, _ in tool.LANGUAGES})
        self.assertEqual(set(gda.SOURCE_LANGUAGES.values()), set(gda.EVIDENCE_LANGUAGES))

    def test_findings(self) -> None:
        """Each finding carries every field with its type, a known rule and a valid disposition.

        The outcome must match the findings; a finding the cleanup records as existing passes;
        no two findings share an id.
        """
        at = "REVIEW.md: coding standards evidence: findings[0]"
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
                build_evidence_with(
                    outcome="findings", findings=[without(FIXED_FINDING, "correction")]
                ),
                at + ".correction is missing or has the wrong type",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, rule="PY-1")]
                ),
                at + ".rule is not a rule identifier",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, disposition="open")]
                ),
                "REVIEW.md: unaccepted coding standards finding F-1",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, severity="info")]
                ),
                at + ".severity must be warning or critical",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, disposition="wontfix")]
                ),
                at + ".disposition must be fixed, accepted or open",
            ),
            (
                build_evidence_with(outcome="findings", findings=[dict(FIXED_FINDING, line="12")]),
                at + ".line is missing or has the wrong type",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, exception=3)]
                ),
                at + ".exception is missing or has the wrong type",
            ),
            (
                build_evidence_with(outcome="findings", findings=[dict(FIXED_FINDING, approval=3)]),
                at + ".approval is missing or has the wrong type",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, origin="inherited")]
                ),
                at + ".origin is missing or has the wrong type",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[without(FIXED_FINDING, "origin")]
                ),
                at + ".origin is missing or has the wrong type",
            ),
            (
                build_evidence_with(
                    outcome="findings", findings=[FIXED_FINDING, dict(FIXED_FINDING, id="F-1")]
                ),
                "REVIEW.md: two findings share an id",
            ),
        ]
        for evidence, message in cases:
            with self.subTest(message=message):
                self.assertIn(message, self.assert_rejected(evidence=evidence))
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

    def test_an_accepted_finding_names_an_exception_or_an_approval(self) -> None:
        """A finding left standing is accepted by an approved exception or by an approval.

        The approval is of a kind the rule's exceptions entry names, and no finding is accepted
        on a rule whose entry is none: that rule takes a fix alone.
        """

        def standing(finding: Dict[str, object]) -> Dict[str, object]:
            """Return the evidence of a record that leaves the given finding standing."""
            return build_evidence_with(
                outcome="findings", findings=[finding], cleanup=ACCEPTING_CLEANUP
            )

        neither = (
            "REVIEW.md: accepted coding standards finding F-1 names neither an approved exception "
            "nor an approval"
        )
        self.assertIn(
            neither, self.assert_rejected(evidence=standing(dict(ACCEPTED_FINDING, approval=None)))
        )
        # With the approval the record passes. An approval is an object, not a sentence.
        self.assert_accepted(evidence=standing(ACCEPTED_FINDING))
        self.assertIn(
            "REVIEW.md: coding standards evidence: findings[0].approval "
            "is missing or has the wrong type",
            self.assert_rejected(evidence=standing(dict(ACCEPTED_FINDING, approval="approved"))),
        )
        # PY-003 names the team lead only.
        self.assertIn(
            "REVIEW.md: accepted coding standards finding F-1 is approved as compelling-reason, "
            "which rule PY-003 does not name",
            self.assert_rejected(
                evidence=standing(
                    dict(
                        ACCEPTED_FINDING, approval={"kind": "compelling-reason", "reference": "why"}
                    )
                )
            ),
        )
        # A project exception is an approved ID: it stands in exception, not in the approval.
        self.assertIn(
            "REVIEW.md: accepted coding standards finding F-1 is approved as a project exception "
            "and names no exception ID",
            self.assert_rejected(
                evidence=standing(
                    dict(
                        ACCEPTED_FINDING,
                        approval={"kind": "project-exception", "reference": "EX-1"},
                    )
                )
            ),
        )
        on_a_fix_only_rule = dict(ACCEPTED_FINDING, rule="REV-005")
        self.assertIn(
            "REVIEW.md: coding standards finding F-1 is accepted on rule REV-005, "
            "which is accepted by a fix alone",
            self.assert_rejected(evidence=standing(on_a_fix_only_rule)),
        )

    def test_missing_verification_entries_need_check_impact_and_exception(self) -> None:
        """A missing-verification entry names a check, an impact and an exception, possibly null."""
        must_have = (
            "REVIEW.md: coding standards evidence: missing_verification[0] must have check, impact "
            "and exception"
        )
        for entry in (
            {"check": "clang-tidy"},
            {"check": "clang-tidy", "impact": "unknown", "exception": 4},
            {"check": "clang-tidy", "impact": "unknown", "exception": None, "rule": 5},
            "not an object",
        ):
            with self.subTest(entry=entry):
                evidence = build_evidence_with(missing_verification=[entry])
                self.assertIn(must_have, self.assert_rejected(evidence=evidence))
        self.assert_accepted(evidence=build_evidence_with(missing_verification=[MISSING]))
        # An exception on a missing check names the rule it covers.
        self.assertIn(
            "REVIEW.md: coding standards evidence: missing_verification[0] "
            "names an exception and no rule",
            self.assert_rejected(
                evidence=build_evidence_with(missing_verification=[dict(MISSING, exception="EX-1")])
            ),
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
        every_language = ["cpp", "dart", "python", "typescript"]
        # A changed file that is missing from the files list is named for that omission, even
        # when it is listed as reviewed in full.
        self.assertIn(not_listed, self.assert_rejected(candidate_files=code))
        self.assertIn(
            not_listed,
            self.assert_rejected(
                candidate_files=code,
                evidence=build_evidence_with(
                    files=[],
                    languages=every_language,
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
            self.assert_rejected(
                candidate_files=code,
                evidence=build_evidence_with(files=names, languages=every_language),
            ),
        )
        reviewed = build_evidence_with(
            files=names,
            languages=every_language,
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
            languages=every_language,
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
                evidence = build_evidence_with(files=names, languages=every_language, cleanup=bad)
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

    def test_build_files_are_source_too(self) -> None:
        """A CMake file is a C++ build file: the gate demands it like any source file."""
        for path in ("CMakeLists.txt", "cmake/platform.cmake"):
            with self.subTest(path=path):
                self.assertIn(
                    f"REVIEW.md: {path} was changed but is not in the reviewed files",
                    self.assert_rejected(candidate_files={path: "set(NAME value)\n"}),
                )
                self.assert_accepted(
                    candidate_files={path: "set(NAME value)\n"},
                    evidence=build_evidence_with(
                        files=[path],
                        languages=["cpp"],
                        manual_rules=["CPP-058"],
                        cleanup={
                            "reviewed_in_full": [path],
                            "corrected": 0,
                            "remaining": [],
                            "excluded": [],
                        },
                    ),
                )
        self.assertFalse(gda._is_source_path("notes.txt"))
        self.assertFalse(gda._is_source_path(".planning/tool.py"))

    def test_the_cleanup_is_bound_to_the_findings(self) -> None:
        """The count corrected is at least the violations recorded as fixed.

        What remains is exactly what the findings record as accepted.
        """
        at = "REVIEW.md: coding standards evidence: cleanup"
        cleanup = {"reviewed_in_full": ["gda.py"], "corrected": 0, "remaining": [], "excluded": []}
        existing = dict(FIXED_FINDING, origin="existing")
        fewer = (
            "REVIEW.md: cleanup.corrected is fewer than the existing violations the findings "
            "record as fixed"
        )
        self.assertIn(
            fewer,
            self.assert_rejected(
                evidence=build_evidence_with(outcome="findings", findings=[existing])
            ),
        )
        self.assert_accepted(
            evidence=build_evidence_with(
                outcome="findings", findings=[existing], cleanup=dict(cleanup, corrected=1)
            )
        )
        # Corrections that are no finding of their own may be counted as well.
        self.assert_accepted(
            evidence=build_evidence_with(
                outcome="findings", findings=[existing], cleanup=dict(cleanup, corrected=40)
            )
        )
        self.assertIn(
            f"{at}.corrected is negative",
            self.assert_rejected(evidence=build_evidence_with(cleanup=dict(cleanup, corrected=-1))),
        )
        remainder = (
            "REVIEW.md: cleanup.remaining must name the findings recorded as accepted, "
            "and nothing else"
        )
        # Nothing remains in a record that has no finding.
        self.assertIn(
            remainder,
            self.assert_rejected(
                evidence=build_evidence_with(cleanup=dict(cleanup, remaining=["PY-010"]))
            ),
        )

    def test_an_excluded_file_names_a_category_or_an_approved_exception(self) -> None:
        """A changed file stands outside the cleanup as generated, vendored or third-party output.

        Otherwise it stands outside only under an approved exception that covers its rule.
        """
        approved = {
            "standards-exceptions.json": json.dumps(
                {"repository": "x", "exceptions": [{"id": "EX-1", "rule": "PY-003"}]}
            )
        }
        changed = {"a.py": "x = 1\n"}

        def leaving(entry: Dict[str, object]) -> Dict[str, object]:
            """Return the evidence of a record that reviews nothing and excludes a.py as told."""
            return build_evidence_with(
                files=["a.py"],
                cleanup={
                    "reviewed_in_full": [],
                    "corrected": 0,
                    "remaining": [],
                    "excluded": [entry],
                },
            )

        for reason in gda.EXCLUSION_REASONS:
            with self.subTest(reason=reason):
                self.assert_accepted(
                    candidate_files=changed,
                    base_files=approved,
                    evidence=leaving({"path": "a.py", "reason": reason}),
                )
        self.assertIn(
            "REVIEW.md: coding standards evidence: cleanup.excluded[0] must name generated, "
            "vendored or third_party as its reason, or an approved exception",
            self.assert_rejected(
                candidate_files=changed,
                evidence=leaving({"path": "a.py", "reason": "did not look"}),
            ),
        )
        under = {"path": "a.py", "reason": "legacy names", "rule": "PY-003", "exception": "EX-1"}
        self.assert_accepted(candidate_files=changed, base_files=approved, evidence=leaving(under))
        self.assertIn(
            "REVIEW.md: exception EX-1 on an excluded file does not cover rule CPP-001",
            self.assert_rejected(
                candidate_files=changed,
                base_files=approved,
                evidence=leaving(dict(under, rule="CPP-001")),
            ),
        )
        self.assertIn(
            "REVIEW.md: exception EX-1 is not approved at the base revision",
            self.assert_rejected(candidate_files=changed, evidence=leaving(under)),
        )

    def test_languages_cover_the_reviewed_files(self) -> None:
        """Every file reviewed in full, and every file a finding cites, has its language listed."""
        message = "REVIEW.md: coding standards evidence: a.cc is cpp, which is not in languages"
        cleanup = {"reviewed_in_full": ["a.cc"], "corrected": 0, "remaining": [], "excluded": []}
        self.assertIn(
            message,
            self.assert_rejected(evidence=build_evidence_with(files=["a.cc"], cleanup=cleanup)),
        )
        self.assert_accepted(
            evidence=build_evidence_with(
                files=["a.cc"], languages=["cpp"], manual_rules=["CPP-001"], cleanup=cleanup
            )
        )
        self.assertIn(
            message,
            self.assert_rejected(
                evidence=build_evidence_with(
                    outcome="findings", findings=[dict(FIXED_FINDING, path="a.cc")], files=["a.cc"]
                )
            ),
        )
        # An outcome without reviewed source records no file as reviewed in full.
        for outcome in ("not_applicable", "generated_only"):
            with self.subTest(outcome=outcome):
                self.assertIn(
                    "REVIEW.md: coding standards evidence: "
                    f"{outcome} records files reviewed in full",
                    self.assert_rejected(
                        evidence=build_evidence_with(
                            outcome=outcome, reason="No handwritten source.", cleanup=cleanup
                        )
                    ),
                )
        # A file in no covered language, a document for example, needs no language.
        self.assert_accepted(
            evidence=build_evidence_with(
                files=["README.md"], cleanup=dict(cleanup, reviewed_in_full=["README.md"])
            )
        )

    def test_placeholder_evidence_is_rejected(self) -> None:
        """A value that is nothing but an angle-bracketed token is no evidence.

        It is the form of the skill's example. Angle brackets inside a sentence are text.
        """
        at = "REVIEW.md: coding standards evidence"
        cases = [
            (build_evidence_with(files=["<file>"]), f"{at}: files must be a list of text"),
            (
                build_evidence_with(manual_rules=["<rule>"]),
                f"{at}: manual_rules must be a list of text",
            ),
            (
                build_evidence_with(automated_checks=[dict(PASSED_CHECK, result="<output>")]),
                "REVIEW.md: a check must carry its result",
            ),
            (
                build_evidence_with(
                    outcome="findings",
                    findings=[dict(FIXED_FINDING, description="<what is wrong>")],
                ),
                f"{at}: findings[0].description is missing or has the wrong type",
            ),
            (
                build_evidence_with(missing_verification=[dict(MISSING, impact="<impact>")]),
                f"{at}: missing_verification[0] must have check, impact and exception",
            ),
            (
                build_evidence_with(
                    cleanup={
                        "reviewed_in_full": ["<path>"],
                        "corrected": 0,
                        "remaining": [],
                        "excluded": [],
                    }
                ),
                f"{at}: cleanup.reviewed_in_full and .remaining must be lists of text",
            ),
        ]
        for evidence, message in cases:
            with self.subTest(message=message):
                self.assertIn(message, self.assert_rejected(evidence=evidence))
        self.assert_accepted(
            evidence=build_evidence_with(
                outcome="findings",
                findings=[
                    dict(FIXED_FINDING, description="Uses std::vector<int> where a span fits.")
                ],
            )
        )

    def test_exceptions_must_be_approved_at_the_base_revision(self) -> None:
        """An exception must be approved at the base revision.

        On a finding, an excluded file or a missing check it must also cover that rule.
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
                evidence=build_evidence_with(
                    outcome="findings", findings=[finding], cleanup=ACCEPTING_CLEANUP
                )
            ),
        )
        self.assertIn(
            f"REVIEW.md: exception EX-9 {not_at_base}",
            self.assert_rejected(
                base_files=approved,
                evidence=build_evidence_with(
                    outcome="findings",
                    findings=[dict(finding, exception="EX-9")],
                    cleanup=ACCEPTING_CLEANUP,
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
            evidence=build_evidence_with(
                outcome="findings", findings=[finding], cleanup=ACCEPTING_CLEANUP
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
                    outcome="findings",
                    findings=[dict(finding, rule="PY-004")],
                    cleanup=ACCEPTING_CLEANUP,
                ),
            ),
        )
        # The same on a missing check.
        self.assertIn(
            "REVIEW.md: exception EX-1 on a missing check does not cover rule CPP-001",
            self.assert_rejected(
                base_files=approved,
                evidence=build_evidence_with(
                    missing_verification=[dict(MISSING, exception="EX-1", rule="CPP-001")]
                ),
            ),
        )
        self.assert_accepted(
            base_files=approved,
            evidence=build_evidence_with(
                missing_verification=[dict(MISSING, exception="EX-1", rule="PY-003")]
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
