import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import standards_tool as tool  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
# A tiny handbook page in the shape the real ones have: a title, numbered sections, labelled lines.
PAGE_HTML = (
    "<html><body><nav>Menu</nav><article>\n"
    "<h1>Tiny Standards</h1>\n"
    "<p>Intro.</p>\n"
    "<h2>1. Scope</h2>\n"
    "<p><strong>Required:</strong> Stay in scope.</p>\n"
    "<p>Recommended: Say why.</p>\n"
    "<h3>1.1 Details</h3>\n"
    "<p>Required: Be detailed.</p>\n"
    "<h2>2. Examples</h2>\n"
    "<p>An example.</p>\n"
    "</article></body></html>\n"
)
CHANGED_HTML = PAGE_HTML.replace("Intro.", "Intro, revised.")
RULE_META = {"origin": "handbook", "classification": "Required", "applies": "C++", "severity": "Warning",
             "check": "none", "manual": "none", "source": "cpp:1", "exceptions": "team-lead"}


def rule(rule_id: str, title: str, **overrides: str) -> str:
    meta = dict(RULE_META)
    meta.update(overrides)
    return "### {} · {}\n\n{}\n\nRequirement text for {}.\n".format(
        rule_id, title, " ".join("`{}={}`".format(key, value) for key, value in meta.items()), rule_id)


POLICY = {"origin": "policy", "manual": "Read the rules for the task.", "source": "policy:README.md",
          "exceptions": "none"}
CPP_DOC = ("# C++ standards\n\n## Rules\n\n"
           + rule("CPP-001", "Stay in scope")
           + "\n" + rule("CPP-002", "Say why", classification="Recommended", exceptions="compelling-reason")
           + "\n" + rule("CPP-003", "Be detailed", classification="Required+Recommended", source="cpp:1.1",
                         exceptions="none")
           + "\n## Source coverage\n\n"
           "| Source section | Requirement lines | Rules |\n"
           "| --- | --- | --- |\n"
           "| 1 | 1 required, 1 recommended | CPP-001, CPP-002 |\n"
           "| 1.1 | 1 required | CPP-003 |\n"
           "| 2 | none | no requirement |\n")
DOCS = {
    "coding-standards.md": "# Coding standards\n\n" + rule("CORE-001", "Load what you need", applies="all", **POLICY),
    "cpp.md": CPP_DOC,
    "dart.md": "# Dart standards\n\n" + rule("DART-001", "Name things well", applies="Dart", **POLICY),
    "python.md": "# Python standards\n\n" + rule("PY-001", "Name things well", applies="Python", **POLICY),
    "typescript.md": "# TypeScript standards\n\n" + rule("TS-001", "Name things well", applies="TypeScript", **POLICY),
    "review-checklist.md": "# Review checklist\n\n" + rule("REV-001", "Record the pass", applies="all", **POLICY),
}
NAMESPACES = {"CORE": "Common rules.", "CPP": "C++.", "DART": "Dart.", "PY": "Python.", "TS": "TypeScript.",
              "REV": "Review.", "ARCH": "Architecture invariants."}
DOC_NAMESPACES = {"coding-standards.md": "CORE", "cpp.md": "CPP", "dart.md": "DART", "python.md": "PY",
                  "typescript.md": "TS", "review-checklist.md": "REV"}
EXCEPTIONS = {"repository": "example", "exceptions": [
    {"id": "EX-001", "rule": "CPP-002", "scope": ["tests/"], "reason": "Legacy names.",
     "alternative": "Rename in a follow-up.", "approval": "owner, 2026-12-23", "review": "each release"}]}
# What a passing plain check prints: the pass, then the line naming what it left out.
PLAIN_PASS = ("standards: ok\n"
              "standards: not checked here: source coverage and ARCH ownership, "
              "which gda.py check runs in the GeniusDevAgent repository\n")


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_package(root: Path) -> Path:
    standards = root / "standards"
    for name, text in DOCS.items():
        write(standards / name, text)
    write(standards / "sources" / "cpp.txt", tool.extract_text(PAGE_HTML))
    documents = [{"path": name, "sha256": tool.digest_file(standards / name), "namespaces": [DOC_NAMESPACES[name]],
                  "sources": ["cpp"] if name == "cpp.md" else []} for name in DOCS]
    manifest = {"version": "1.0.0",
                "sources": [{"id": "cpp", "title": "Tiny Standards", "url": "https://example.invalid/cpp/",
                             "revision": "2.0", "retrieved": "2026-12-01",
                             "sha256": tool.digest_file(standards / "sources" / "cpp.txt"),
                             "snapshot": "sources/cpp.txt"}],
                "documents": documents, "namespaces": NAMESPACES, "superseded": [], "retired": ["CPP-000"]}
    write(standards / "manifest.json", json.dumps(manifest, indent=2) + "\n")
    return standards


def run(*args: object) -> Tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = tool.main([str(arg) for arg in args])
    return code, out.getvalue()


class StandardsToolTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.standards = build_package(self.root)
        self.snapshot = self.standards / "sources" / "cpp.txt"

    def tool(self, command: str, *args: object) -> Tuple[int, str]:
        return run(command, "--standards", self.standards, *args)

    def check(self, *args: object) -> List[str]:
        """Run the full check on the owning repository and require it to fail; return its lines."""
        code, out = self.tool("check", "--repo", self.root, "--full", *args)
        self.assertEqual(code, tool.EXIT_ERROR, out)
        return [line for line in out.splitlines() if line != ""]

    def assert_clean(self) -> None:
        code, out = self.tool("check", "--repo", self.root, "--full")
        self.assertEqual((code, out), (tool.EXIT_OK, "standards: ok\n"))

    def assert_reported(self, expected: str) -> None:
        self.assertTrue(any(expected in line for line in self.check()), expected)

    def manifest(self) -> Dict[str, object]:
        return json.loads((self.standards / "manifest.json").read_text(encoding="utf-8"))

    def test_extract_text_follows_the_reference_algorithm(self) -> None:
        """Inline elements separate words, punctuation does not, pre is kept, links and nav are dropped."""
        html = ('<nav>Menu</nav><article><h1 id="t">Title<a class="headerlink" href="#t">¶</a></h1>'
                '<p>Use <code>x</code>, then y.</p><pre>keep  this\n   line</pre>'
                '<table><tr><th>A</th><td>B</td></tr></table><ul><li>one</li></ul><script>bad()</script>'
                '</article><footer>after</footer>')
        self.assertEqual(tool.extract_text(html),
                         "# Title\n\nUse x, then y.\n\nkeep  this\n   line\n\n\n | A | B\n\n\n\n- one\n")
        self.assertEqual(tool.extract_text(PAGE_HTML).splitlines(),
                         ["# Tiny Standards", "", "Intro.", "", "## 1. Scope", "", "Required: Stay in scope.", "",
                          "Recommended: Say why.", "", "### 1.1 Details", "", "Required: Be detailed.", "",
                          "## 2. Examples", "", "An example."])

    def test_snapshot_sections_keys_and_counts(self) -> None:
        sections = tool.snapshot_sections(tool.extract_text(PAGE_HTML))
        self.assertEqual(sections, {"1": (1, 1), "1.1": (1, 0), "2": (0, 0)})
        landing = "# Handbook\n\n### Naming\n\nRequired: Name well.\n\n#### C++\n\ntext\n\n### SOLID\n\n"
        self.assertEqual(tool.snapshot_sections(landing), {"Naming": (1, 0), "C++": (0, 0), "SOLID": (0, 0)})
        mixed = landing.replace("### Naming", "## 1. Naming")
        self.assertEqual(tool.snapshot_sections(mixed), {"1": (1, 0)})

    def test_default_standards_dir_is_beside_the_tool(self) -> None:
        self.assertEqual(tool.find_default_standards_dir(), ROOT / "standards")

    def test_resolve_lists_ordered_files_offline(self) -> None:
        with mock.patch.object(tool, "fetch_url", side_effect=AssertionError("network used")):
            code, out = self.tool("resolve")
        self.assertEqual(code, tool.EXIT_OK)
        result = json.loads(out)
        self.assertEqual(result["version"], "1.0.0")
        self.assertEqual([Path(entry["path"]).name for entry in result["files"]],
                         ["coding-standards.md", "cpp.md", "dart.md", "python.md", "typescript.md"])
        self.assertIsNone(result["exceptions"])
        for entry in result["files"]:
            self.assertEqual(entry["sha256"], tool.digest_file(Path(entry["path"])))
        write(self.root / "standards-exceptions.json", json.dumps(EXCEPTIONS))
        code, out = self.tool("resolve", "--languages", "Python, c++", "--review", "--repo", self.root)
        self.assertEqual(code, tool.EXIT_OK)
        result = json.loads(out)
        self.assertEqual([Path(entry["path"]).name for entry in result["files"]],
                         ["coding-standards.md", "python.md", "cpp.md", "review-checklist.md"])
        self.assertEqual(result["exceptions"]["sha256"], tool.digest_file(self.root / "standards-exceptions.json"))

    def test_resolve_fails_on_a_missing_or_corrupted_file(self) -> None:
        (self.standards / "python.md").unlink()
        code, out = self.tool("resolve", "--languages", "python")
        self.assertEqual(code, tool.EXIT_ERROR)
        self.assertIn("python.md: missing", out)
        code, out = self.tool("resolve", "--languages", "nonsense")
        self.assertEqual(code, tool.EXIT_ERROR)
        self.assertIn("unknown language", out)
        write(self.standards / "cpp.md", CPP_DOC + "edited\n")
        code, out = self.tool("resolve", "--languages", "cpp")
        self.assertEqual(code, tool.EXIT_ERROR)
        self.assertIn("cpp.md: hash differs from the manifest", out)

    def test_check_passes_on_a_good_package(self) -> None:
        write(self.root / "standards-exceptions.json", json.dumps(EXCEPTIONS))
        self.assert_clean()

    def test_check_reports_rule_problems(self) -> None:
        # name: document, its new text, the expected report, and whether the manifest hash is refreshed first.
        cases = {
            "duplicate": ("coding-standards.md", DOCS["coding-standards.md"] + rule("CPP-001", "Again"),
                          "duplicate rule id", True),
            "malformed": ("coding-standards.md", DOCS["coding-standards.md"] + "### CPP-1 · Bad\n\n`x=y`\n\ntext\n",
                          "malformed rule id: CPP-1", True),
            "retired": ("coding-standards.md", DOCS["coding-standards.md"] + rule("CPP-000", "Old"),
                        "CPP-000 is retired", True),
            "missing key": ("python.md", DOCS["python.md"] + rule("PY-002", "No manual").replace("`manual=none` ", ""),
                            "PY-002 lacks manual", True),
            "classification": ("python.md", DOCS["python.md"] + rule("PY-002", "Bad", classification="Mandatory"),
                               "classification=Mandatory", True),
            "namespace": ("python.md", DOCS["python.md"] + rule("XXX-002", "Bad"), "unregistered namespace", True),
            "metadata": ("python.md", DOCS["python.md"] + "### PY-002 · Bad\n\n`origin=policy`, `check=none`\n\ntext\n",
                         "no single metadata line", True),
            "heading": ("python.md", DOCS["python.md"] + "### PY-002: Bad\n\ntext\n", "malformed rule heading", True),
            "hash": ("python.md", DOCS["python.md"] + "edited\n", "python.md: hash differs from the manifest", False),
            "unlisted": ("extra.md", "# Extra\n", "extra.md: not listed in the manifest", True),
        }
        for name, (document, text, expected, frozen) in cases.items():
            with self.subTest(case=name):
                original = (self.standards / document).read_text(encoding="utf-8") \
                    if (self.standards / document).exists() else None
                write(self.standards / document, text)
                if frozen:
                    self.assertEqual(self.tool("freeze")[0], tool.EXIT_OK)
                self.assert_reported(expected)
                if original is None:
                    (self.standards / document).unlink()
                else:
                    write(self.standards / document, original)
                self.assertEqual(self.tool("freeze")[0], tool.EXIT_OK)
        self.assert_clean()

    def test_check_reports_coverage_problems(self) -> None:
        body = CPP_DOC.split("\n## Source coverage")[0]
        header = "\n## Source coverage\n\n| Source section | Requirement lines | Rules |\n| --- | --- | --- |\n"
        rows = ("| 1 | 1 required, 1 recommended | CPP-001, CPP-002 |\n"
                "| 1.1 | 1 required | CPP-003 |\n| 2 | none | no requirement |\n")
        cases = {
            "lacks a section": (body + header + rows.replace("| 1.1 | 1 required | CPP-003 |\n", ""),
                                "no row for source section '1.1'"),
            "counts differ": (body + header + rows.replace("1 required, 1 recommended", "2 required, 1 recommended"),
                              "states 2 required, 1 recommended but the page has 1 required, 1 recommended"),
            "none with lines": (body + header + rows.replace("| 1 | 1 required, 1 recommended", "| 1 | none"),
                                "says none but the page has 1 required, 1 recommended"),
            "no requirement with lines": (
                body + header + rows.replace("| 1.1 | 1 required | CPP-003 |", "| 1.1 | 1 required | no requirement |"),
                "says 'no requirement' but the page has labelled lines"),
            "no required rule": (
                body + header + rows.replace("| 1.1 | 1 required | CPP-003 |", "| 1.1 | 1 required | CPP-002 |"),
                "has a required line but cites no Required rule"),
            "unknown rule": (
                body + header + rows.replace("| 1.1 | 1 required | CPP-003 |", "| 1.1 | 1 required | CPP-009 |"),
                "cites unknown rule CPP-009"),
            "row not a section": (body + header + rows + "| 9 | none | no requirement |\n",
                                  "'9' is not a section of the source page"),
            "no table": (body + "\n", "no '## Source coverage' section for its source pages"),
            "tampered snapshot": (None, "sources/cpp.txt: hash differs from the manifest"),
        }
        for name, (document, expected) in cases.items():
            with self.subTest(case=name):
                if document is not None:
                    write(self.standards / "cpp.md", document)
                    self.assertEqual(self.tool("freeze")[0], tool.EXIT_OK)
                else:
                    write(self.snapshot, tool.extract_text(PAGE_HTML) + "Required: extra.\n")
                self.assert_reported(expected)
                write(self.standards / "cpp.md", CPP_DOC)
                write(self.snapshot, tool.extract_text(PAGE_HTML))
                self.assertEqual(self.tool("freeze")[0], tool.EXIT_OK)
        self.assert_clean()

    def test_check_reports_exceptions_problems(self) -> None:
        broken = json.loads(json.dumps(EXCEPTIONS))
        broken["exceptions"][0]["rule"] = "NOPE-001"
        write(self.root / "standards-exceptions.json", json.dumps(broken))
        self.assert_reported("standards-exceptions.json: exceptions[0]: rule NOPE-001 does not exist")
        del broken["exceptions"][0]["approval"]
        write(self.root / "standards-exceptions.json", json.dumps(broken))
        self.assert_reported("standards-exceptions.json: exceptions[0]: approval is missing or empty")
        write(self.root / "standards-exceptions.json", "{not json")
        self.assert_reported("standards-exceptions.json: not valid JSON")

    def test_check_reports_an_arch_rule_missing_from_the_rules_file(self) -> None:
        write(self.standards / "coding-standards.md",
              DOCS["coding-standards.md"] + rule("ARCH-001", "One owner", applies="all", **POLICY))
        self.assertEqual(self.tool("freeze")[0], tool.EXIT_OK)
        self.assertEqual(self.tool("check")[0], tool.EXIT_OK)
        self.assert_reported("rules/cpp.md: missing, so ARCH-001 cannot be confirmed")
        write(self.root / "rules" / "cpp.md", "# C++ rules\n\n## Invariants\n")
        self.assert_reported("rules/cpp.md: ARCH-001 is named in the standards but not labelled here")
        write(self.root / "rules" / "cpp.md", "# C++ rules\n\n### ARCH-001 · One owning module per domain rule\n")
        self.assert_clean()

    def test_check_without_full_passes_on_a_copy_that_has_no_snapshots(self) -> None:
        """A plain check exits 0 on a copy of the package without its sources folder and prints the two lines exactly."""
        installed = self.root / "installed"
        shutil.copytree(str(self.standards), str(installed))
        shutil.rmtree(str(installed / "sources"))
        for args in ((), ("--repo", self.root)):
            with self.subTest(args=args):
                code, out = run("check", "--standards", installed, *args)
                self.assertEqual((code, out), (tool.EXIT_OK, PLAIN_PASS))

    def test_check_without_full_needs_no_rules_file_for_arch(self) -> None:
        """A plain check with a repository that has no rules/cpp.md says nothing about ARCH; the full check does."""
        write(self.standards / "coding-standards.md",
              DOCS["coding-standards.md"] + rule("ARCH-001", "One owner", applies="all", **POLICY))
        self.assertEqual(self.tool("freeze")[0], tool.EXIT_OK)
        code, out = self.tool("check", "--repo", self.root)
        self.assertEqual((code, out), (tool.EXIT_OK, PLAIN_PASS))
        self.assert_reported("rules/cpp.md: missing, so ARCH-001 cannot be confirmed")

    def test_check_without_full_still_requires_a_coverage_table(self) -> None:
        """A document that names source pages and has no coverage table is reported by the plain check too."""
        write(self.standards / "cpp.md", CPP_DOC.split("\n## Source coverage")[0] + "\n")
        self.assertEqual(self.tool("freeze")[0], tool.EXIT_OK)
        code, out = self.tool("check", "--repo", self.root)
        self.assertEqual(code, tool.EXIT_ERROR, out)
        self.assertIn("standards/cpp.md: no '## Source coverage' section for its source pages", out)

    def test_check_full_needs_a_repo(self) -> None:
        """--full without --repo exits 1 with its message."""
        code, out = self.tool("check", "--full")
        self.assertEqual((code, out), (tool.EXIT_ERROR,
                                       "standards: --full needs --repo, the repository that owns the package\n"))

    def test_check_full_reports_a_missing_snapshot(self) -> None:
        """A missing snapshot is reported by the full check and by nothing else."""
        self.snapshot.unlink()
        self.assert_reported("standards/sources/cpp.txt: missing")
        code, out = self.tool("check", "--repo", self.root)
        self.assertEqual((code, out), (tool.EXIT_OK, PLAIN_PASS))

    def test_check_full_reports_a_tampered_snapshot(self) -> None:
        """A tampered snapshot is reported by the full check and by nothing else."""
        write(self.snapshot, tool.extract_text(PAGE_HTML) + "Required: extra.\n")
        self.assert_reported("standards/sources/cpp.txt: hash differs from the manifest")
        code, out = self.tool("check", "--repo", self.root)
        self.assertEqual((code, out), (tool.EXIT_OK, PLAIN_PASS))

    def test_index_output_shape_and_filters(self) -> None:
        code, out = self.tool("index")
        self.assertEqual(code, tool.EXIT_OK)
        result = json.loads(out)
        self.assertEqual(result["version"], "1.0.0")
        self.assertEqual([entry["id"] for entry in result["rules"]],
                         ["CORE-001", "CPP-001", "CPP-002", "CPP-003", "DART-001", "PY-001", "TS-001", "REV-001"])
        entry = result["rules"][1]
        self.assertEqual(entry["document"], "cpp.md")
        self.assertEqual(entry["line"], 5)
        self.assertEqual(entry["title"], "Stay in scope")
        self.assertEqual(entry["applies"], ["C++"])
        self.assertEqual(entry["source"], ["cpp:1"])
        self.assertEqual(entry["exceptions"], ["team-lead"])
        self.assertEqual(entry["classification"], "Required")
        code, out = self.tool("index", "--namespace", "CPP")
        self.assertEqual([entry["id"] for entry in json.loads(out)["rules"]], ["CPP-001", "CPP-002", "CPP-003"])
        code, out = self.tool("index", "--languages", "python")
        self.assertEqual([entry["id"] for entry in json.loads(out)["rules"]], ["CORE-001", "PY-001", "REV-001"])

    def test_upstream_reports_through_the_double(self) -> None:
        before = (self.standards / "manifest.json").read_bytes(), self.snapshot.read_bytes()
        with mock.patch.object(tool, "fetch_url", return_value=PAGE_HTML) as fetch:
            code, out = self.tool("upstream")
        self.assertEqual(code, tool.EXIT_OK)
        self.assertIn("cpp: unchanged", out)
        fetch.assert_called_once_with("https://example.invalid/cpp/")
        with mock.patch.object(tool, "fetch_url", return_value=CHANGED_HTML):
            code, out = self.tool("upstream")
        self.assertEqual(code, tool.EXIT_ERROR)
        self.assertIn("cpp: changed", out)
        self.assertIn("-Intro.", out)
        self.assertIn("+Intro, revised.", out)
        with mock.patch.object(tool, "fetch_url", side_effect=OSError("unreachable")):
            code, out = self.tool("upstream")
        self.assertEqual(code, tool.EXIT_FETCH_FAILED)
        self.assertIn("cpp: fetch failed: unreachable", out)
        self.assertEqual((self.standards / "manifest.json").read_bytes(), before[0])
        self.assertEqual(self.snapshot.read_bytes(), before[1])

    def test_snapshot_rewrites_snapshots_and_hashes(self) -> None:
        before = (self.standards / "manifest.json").read_bytes()
        with mock.patch.object(tool, "fetch_url", side_effect=OSError("unreachable")):
            code, out = self.tool("snapshot")
        self.assertEqual((code, self.snapshot.read_bytes(), (self.standards / "manifest.json").read_bytes()),
                         (tool.EXIT_FETCH_FAILED, tool.extract_text(PAGE_HTML).encode("utf-8"), before))
        with mock.patch.object(tool, "fetch_url", return_value=CHANGED_HTML):
            code, out = self.tool("snapshot")
        self.assertEqual(code, tool.EXIT_OK)
        self.assertEqual(self.snapshot.read_text(encoding="utf-8"), tool.extract_text(CHANGED_HTML))
        source = self.manifest()["sources"][0]
        self.assertEqual(source["sha256"], tool.digest_file(self.snapshot))
        self.assertNotEqual(source["retrieved"], "2026-12-01")
        with mock.patch.object(tool, "fetch_url", return_value=CHANGED_HTML):
            self.assertEqual(self.tool("upstream")[0], tool.EXIT_OK)
        self.assert_clean()

    def test_freeze_rewrites_document_hashes(self) -> None:
        write(self.standards / "python.md", DOCS["python.md"] + "More text.\n")
        self.assert_reported("python.md: hash differs from the manifest")
        code, out = self.tool("freeze")
        self.assertEqual(code, tool.EXIT_OK)
        self.assertIn("freeze: wrote 6 document hashes", out)
        manifest = self.manifest()
        self.assertEqual([d["sha256"] for d in manifest["documents"] if d["path"] == "python.md"],
                         [tool.digest_file(self.standards / "python.md")])
        self.assertEqual(list(manifest), ["version", "sources", "documents", "namespaces", "superseded", "retired"])
        self.assert_clean()
        (self.standards / "python.md").unlink()
        code, out = self.tool("freeze")
        self.assertEqual(code, tool.EXIT_ERROR)
        self.assertIn("python.md: missing", out)
        self.assertEqual(json.loads(json.dumps(manifest["documents"])), self.manifest()["documents"])

    def test_check_reports_a_missing_manifest(self) -> None:
        (self.standards / "manifest.json").unlink()
        self.assertEqual(self.check(), ["standards/manifest.json: package missing"])
        code, out = self.tool("resolve")
        self.assertEqual((code, out), (tool.EXIT_ERROR, "standards/manifest.json: package missing\n"))


if __name__ == "__main__":
    unittest.main()
