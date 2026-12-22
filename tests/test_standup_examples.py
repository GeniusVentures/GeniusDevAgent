import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gdalib import common  # noqa: E402

SKILL = common.ROOT / "skills" / "gnus-standup"
EXAMPLES_DIR = SKILL / "examples"
PRESENTATION = SKILL / "presentation.md"
SKILL_MD = SKILL / "SKILL.md"

JSON_BLOCK = re.compile(r"```json\n(.*?)```", re.S)
TEXT_BLOCK = re.compile(r"```text\n(.*?)```", re.S)
SECTION_HEADING = re.compile(r"^## (?P<name>.+?) — (?P<date>\d{4}-\d{2}-\d{2})[ \t]*$", re.M)
NEXT_HEADING = re.compile(r"^## ", re.M)
PROVENANCE = {"measured", "estimated", "self-reported", "unknown"}
FORBIDDEN_TOKENS = ("/home/", "/Users/", "C:\\Users", "~/", "ghp_", "sk-", "AKIA")
HOUR_FIELDS = ("human_time", "ai_runtime", "unattended")
LIST_FIELDS = ("completed", "verification", "blockers", "next_actions")


def load_examples():
    """Map file name -> text, records (json blocks) and report (text block)."""
    examples = {}
    for path in sorted(EXAMPLES_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        report = TEXT_BLOCK.search(text)
        examples[path.name] = {
            "text": text,
            "records": [json.loads(block) for block in JSON_BLOCK.findall(text)],
            "report": report.group(1) if report else "",
        }
    return examples


def split_sections(report):
    """Split a report into per-project sections on `## name — date` headings."""
    sections = {}
    for mark in SECTION_HEADING.finditer(report):
        following = NEXT_HEADING.search(report, mark.end())
        body_end = following.start() if following else len(report)
        sections[mark.group("name")] = {
            "date": mark.group("date"),
            "body": report[mark.end():body_end],
        }
    return sections


def standup_records(examples):
    for example in examples.values():
        for record in example["records"]:
            if record.get("record_type") == "standup":
                yield record


def human_hours_known(project):
    hours = project["human_time"]["hours"]
    return (project["human_time"]["provenance"] != "unknown"
            and isinstance(hours, (int, float)))


def normalize(text):
    return re.sub(r"\s+", " ", text).strip().lower()


class StandupExampleTests(unittest.TestCase):
    def setUp(self):
        self.examples = load_examples()

    def test_expected_example_files_exist(self):
        for name in ("single-project.md", "multi-project.md",
                     "correction.md", "sharing.md", "README.md"):
            self.assertIn(name, self.examples)
        for name in ("single-project.md", "multi-project.md", "correction.md"):
            self.assertTrue(self.examples[name]["records"], name)
            self.assertTrue(self.examples[name]["report"].strip(), name)

    def test_required_fields(self):
        seen_ids = []
        for name, example in self.examples.items():
            for record in example["records"]:
                rid = record.get("record_id", "%s#missing" % name)
                with self.subTest(record=rid):
                    self.assertIn(record.get("record_type"), ("standup", "correction"))
                    for field in ("record_id", "date", "contributor_alias",
                                  "skill_revision", "confirmation_status"):
                        self.assertTrue(record.get(field), "%s empty in %s" % (field, rid))
                    self.assertRegex(record["skill_revision"],
                                     r"^gnus-standup@[A-Za-z0-9._-]+$")
                    self.assertRegex(record["date"], r"^\d{4}-\d{2}-\d{2}$")
                    self.assertIn(record["confirmation_status"],
                                  ("confirmed", "unconfirmed"))
                    if record["record_type"] == "correction":
                        # Corrections carry corrects + was/now entries instead
                        # of the standup projects payload.
                        self.assertTrue(record.get("corrects"), rid)
                        self.assertTrue(record.get("corrections"), rid)
                        for entry in record["corrections"]:
                            self.assertEqual(set(entry), {"project", "field", "was", "now"})
                        continue
                    self.assertTrue(record.get("projects"), rid)
                    for project in record["projects"]:
                        self.assertTrue(project.get("completed"),
                                        "completed empty in %s" % rid)
                        for field in LIST_FIELDS:
                            self.assertIsInstance(project[field], list,
                                                  "%s not a list in %s" % (field, rid))
                        for field in LIST_FIELDS:
                            for item in project[field]:
                                self.assertTrue(item.get("summary"),
                                                "empty summary in %s" % rid)
                        for field in HOUR_FIELDS:
                            hours = project[field]["hours"]
                            self.assertTrue(hours is None
                                            or isinstance(hours, (int, float)),
                                            "%s.hours invalid in %s" % (field, rid))
                        if "unlogged_human_work" in project:
                            unlogged = project["unlogged_human_work"]
                            expected = ("self-reported" if unlogged["hours"] is not None
                                        else "unknown")
                            self.assertEqual(unlogged["provenance"], expected)
                seen_ids.append(record["record_id"])
        self.assertEqual(len(seen_ids), len(set(seen_ids)),
                         "record_id values must be unique")

    def test_provenance_enum(self):
        for record in standup_records(self.examples):
            for project in record["projects"]:
                for field in HOUR_FIELDS + ("unlogged_human_work",):
                    if field == "unlogged_human_work" and field not in project:
                        continue
                    with self.subTest(record=record["record_id"],
                                      project=project["project"], hour=field):
                        self.assertIn(project[field]["provenance"], PROVENANCE)

    def test_unknown_hours_are_never_zero(self):
        for name, example in self.examples.items():
            sections = split_sections(example["report"])
            for record in example["records"]:
                if record["record_type"] != "standup":
                    continue
                for project in record["projects"]:
                    for field in HOUR_FIELDS:
                        hours = project[field]
                        if hours["provenance"] != "unknown":
                            continue
                        with self.subTest(record=record["record_id"],
                                          project=project["project"], hour=field):
                            self.assertTrue(hours["hours"] is None
                                            or hours["hours"] != 0)
                            body = sections[project["project"]]["body"]
                            self.assertIn("unknown", body.lower())

    def test_unattended_is_subset_of_ai_runtime(self):
        for record in standup_records(self.examples):
            for project in record["projects"]:
                unattended = project["unattended"]["hours"]
                runtime = project["ai_runtime"]["hours"]
                if unattended is not None and runtime is not None:
                    self.assertLessEqual(
                        unattended, runtime,
                        "%s (%s): unattended exceeds ai_runtime"
                        % (project["project"], record["record_id"]))

    def test_day_totals(self):
        for record in standup_records(self.examples):
            projects = record["projects"]
            if len(projects) < 2:
                continue
            total = record.get("day_total")
            self.assertTrue(total, record["record_id"])
            known = [p["human_time"]["hours"] for p in projects
                     if human_hours_known(p)]
            self.assertEqual(total["hours"], sum(known), record["record_id"])
            self.assertIs(total["partial"],
                          not all(human_hours_known(p) for p in projects),
                          record["record_id"])
        multi = [r for r in standup_records(self.examples) if len(r["projects"]) > 1]
        self.assertTrue(multi)
        self.assertIs(True, multi[0]["day_total"]["partial"])

    def test_correction_preserves_original(self):
        originals = {}
        for name, example in self.examples.items():
            for record in example["records"]:
                if record["record_type"] == "standup":
                    originals[record["record_id"]] = (name, record)
        corrections = [r for e in self.examples.values() for r in e["records"]
                       if r["record_type"] == "correction"]
        self.assertTrue(corrections)
        for record in corrections:
            with self.subTest(record=record["record_id"]):
                self.assertIn(record["corrects"], originals)
                owner, original = originals[record["corrects"]]
                self.assertNotEqual(owner, "correction.md")
                for entry in record["corrections"]:
                    value = next(p for p in original["projects"]
                                 if p["project"] == entry["project"])
                    for part in entry["field"].split("."):
                        value = value[part]
                    self.assertEqual(value, entry["was"])

    def test_no_absolute_paths_or_secrets(self):
        for name in sorted(self.examples):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, self.examples[name]["text"],
                                 "%s leaked in %s" % (token, name))
            for record in self.examples[name]["records"]:
                serialized = json.dumps(record)
                for token in FORBIDDEN_TOKENS:
                    self.assertNotIn(token, serialized,
                                     "%s leaked in record %s"
                                     % (token, record.get("record_id")))

    def test_markdown_discipline(self):
        for name, example in self.examples.items():
            sections = split_sections(example["report"])
            claimed = set()
            for record in example["records"]:
                if record["record_type"] != "standup":
                    continue
                for project in record["projects"]:
                    pname = project["project"]
                    self.assertIn(pname, sections,
                                  "%s has no Markdown section in %s" % (pname, name))
                    claimed.add(pname)
                    section = sections[pname]
                    self.assertEqual(section["date"], record["date"], pname)
                    self.assertLessEqual(
                        len(section["body"].split()), 150,
                        "%s exceeds 150 words in %s" % (pname, name))
                    body = normalize(section["body"])
                    for field in LIST_FIELDS:
                        for item in project[field]:
                            self.assertIn(normalize(item["summary"]), body,
                                          "summary not paired in Markdown: %s"
                                          % item["summary"])
            self.assertEqual(claimed, set(sections),
                             "unclaimed Markdown sections in %s: %s"
                             % (name, set(sections) - claimed))

    def test_contract_wiring(self):
        skill_lines = SKILL_MD.read_text(encoding="utf-8").splitlines()
        pointer = next(i for i, line in enumerate(skill_lines)
                       if "presentation.md" in line)
        template = next(i for i, line in enumerate(skill_lines)
                        if line.startswith("## [Project / Module]"))
        self.assertLess(pointer, template)
        presentation = PRESENTATION.read_text(encoding="utf-8").lower()
        self.assertIn("provisional", presentation)
        self.assertIn("preview", presentation)
        self.assertIn("consent", presentation)
        self.assertIn("no consumer client is installed", presentation)
        self.assertIn("gnus-standup@unknown", presentation)
        readme = self.examples["README.md"]["text"]
        for phrase in ("GDA #19", "GSM #46", "wire schema"):
            self.assertIn(phrase, readme)


if __name__ == "__main__":
    unittest.main()
