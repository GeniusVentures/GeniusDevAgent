#!/usr/bin/env python3
"""Standards package tool: resolve, check, index, upstream, snapshot and freeze.

The package is the ``standards`` folder beside this file. That is the repository's own
package here and the installed copy in each skill folder, so the default is right in
both layouts. The rules are parsed from the Markdown; no second copy of them exists.
Standard library only, Python 3.9+. Nothing here imports ``gda.py``.
"""

import argparse
import datetime
import difflib
import enum
import hashlib
import json
import os
import re
import sys
import tempfile
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple, cast

TOOL_VERSION = "1.0"
STANDARDS_DIRNAME = "standards"
MANIFEST_NAME = "manifest.json"
EXCEPTIONS_NAME = "standards-exceptions.json"
ARCH_RULES_FILE = Path("rules") / "cpp.md"
ENTRY_DOCUMENT = "coding-standards.md"
REVIEW_DOCUMENT = "review-checklist.md"
# The package's languages in load order, each with the document it loads.
LANGUAGES = (
    ("cpp", "cpp.md"),
    ("dart", "dart.md"),
    ("python", "python.md"),
    ("typescript", "typescript.md"),
)
LANGUAGE_ALIASES = {"c++": "cpp"}
USER_AGENT = "gda-standards-tool/" + TOOL_VERSION
FETCH_TIMEOUT_SECONDS = 30


class ExitCode(enum.IntEnum):
    """The exit status a command ends with."""

    OK = 0
    ERROR = 1
    FETCH_FAILED = 2


class Command(enum.Enum):
    """A command the tool runs."""

    RESOLVE = "resolve"
    CHECK = "check"
    INDEX = "index"
    UPSTREAM = "upstream"
    SNAPSHOT = "snapshot"
    FREEZE = "freeze"


COMMANDS = tuple(command.value for command in Command)

RULE_ID = r"[A-Z][A-Z0-9]*-[0-9]{3}"
RULE_ID_RE = re.compile(RULE_ID)
RULE_HEADING = re.compile(r"^(.+?) · (.*)$")
LEVEL_2_HEADING = "## "
LEVEL_3_HEADING = "### "
META_LINE = re.compile(r"(?:`[^`]+`(?:[ \t]+|$))+")
META_TOKEN = re.compile(r"`([^`]+)`")
RULE_KEYS = (
    "origin",
    "classification",
    "applies",
    "severity",
    "check",
    "manual",
    "source",
    "exceptions",
)
LIST_KEYS = ("applies", "source", "exceptions")


class RuleOrigin(enum.Enum):
    """Where a rule comes from: the handbook or the project's policy."""

    HANDBOOK = "handbook"
    POLICY = "policy"


class RuleClassification(enum.Enum):
    """How a rule is classified: Required, Recommended or both."""

    REQUIRED = "Required"
    RECOMMENDED = "Recommended"
    REQUIRED_AND_RECOMMENDED = "Required+Recommended"


class RuleSeverity(enum.Enum):
    """The severity a rule carries."""

    WARNING = "Warning"
    CRITICAL = "Critical"


RULE_VALUES = {
    "origin": tuple(value.value for value in RuleOrigin),
    "classification": tuple(value.value for value in RuleClassification),
    "severity": tuple(value.value for value in RuleSeverity),
}


class ExceptionKind(enum.Enum):
    """A kind of exception a rule admits, as its exceptions line names it."""

    TEAM_LEAD = "team-lead"
    COMPELLING_REASON = "compelling-reason"
    OWNER_APPROVAL = "owner-approval"
    PROJECT_EXCEPTION = "project-exception"
    NONE = "none"


EXCEPTION_KINDS = tuple(kind.value for kind in ExceptionKind)
MANIFEST_KEYS = ("version", "sources", "documents", "namespaces", "superseded", "retired")
SOURCE_KEYS = ("id", "title", "url", "revision", "retrieved", "sha256", "snapshot")
DOCUMENT_KEYS = ("path", "sha256", "namespaces", "sources")
SUPERSEDED_KEYS = ("id", "replaced_by", "note")
EXCEPTION_KEYS = ("id", "rule", "scope", "reason", "alternative", "approval", "review")
HEX_64 = re.compile(r"[0-9a-f]{64}")
COVERAGE_HEADING = "## Source coverage"
COVERAGE_HEADER = ("Source section", "Requirement lines", "Rules")
TABLE_ROW = re.compile(r"^\|(.*)\|$")
NO_REQUIREMENT = "no requirement"
ANY_HEADING = re.compile(r"^#{1,6} ")
NUMBERED_HEADING = re.compile(r"^#{2,4} (\d+(?:\.\d+)*)[ .]")
UNNUMBERED_HEADING = re.compile(r"^#{2,4} (.+)$")
LABELLED_LINE = re.compile(r"^(Required|Recommended):")
COUNTS_CELL = re.compile(r"(?:(\d+) required)?(?:, )?(?:(\d+) recommended)?")
ARCH_ID = re.compile(r"\bARCH-[0-9]{3}\b")

# The HTML pieces the snapshot extraction needs.
SKIP_TAGS = ("script", "style", "nav", "svg")
INLINE_TAGS = (
    "a",
    "abbr",
    "b",
    "bdi",
    "bdo",
    "cite",
    "code",
    "data",
    "dfn",
    "em",
    "i",
    "kbd",
    "mark",
    "q",
    "rp",
    "rt",
    "ruby",
    "s",
    "samp",
    "small",
    "span",
    "strong",
    "sub",
    "sup",
    "time",
    "u",
    "var",
    "wbr",
)
BLOCK_TAGS = (
    "p",
    "li",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "pre",
    "tr",
    "br",
    "div",
    "ul",
    "ol",
    "table",
    "blockquote",
    "hr",
    "article",
    "summary",
    "details",
)
HEADING_MARKERS = {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### "}
PERMANENT_LINK_CLASS = "headerlink"
INLINE_PUNCTUATION = ".,;:!?)],.'\"’”"
HORIZONTAL_SPACE = " \t"
ALL_SPACE = " \t\n"

Rule = Dict[str, object]
Meta = Dict[str, str]


class ArticleText(HTMLParser):
    """Collect the text of a page's ``<article>`` element; the snapshot hash depends on this.

    Inside the article, ``script``, ``style``, ``nav``, ``svg`` and the headings' permanent-link
    anchors are skipped. Each block element emits a newline before and after itself; ``h1`` to
    ``h4`` also emit a ``#`` marker and a space, ``li`` emits ``- `` and ``td`` and ``th`` emit
    `` | ``. Text inside ``pre`` is kept byte for byte. Elsewhere whitespace is collapsed, and
    an inline element beside text separates the words unless the next character is punctuation.
    ``get_text`` returns what was collected.
    """

    def __init__(self) -> None:
        """Start outside every article, skipping nothing, outside ``pre``, nothing collected."""
        super().__init__(convert_charrefs=True)
        self._depth = 0  # article nesting; text counts only inside an article
        self._skipping = ""  # the tag whose subtree is skipped, or ""
        self._in_pre = False
        self._out = []  # type: List[str]
        self._pending_gap = False  # an inline element just ended or is about to start

    def get_text(self) -> str:
        """Return everything collected so far as one string."""
        return "".join(self._out)

    def _mark_gap(self) -> None:
        """Remember that the next text must be separated from the text before it."""
        if not self._in_pre:
            self._pending_gap = True

    def _end_line(self) -> None:
        """End the current line outside ``pre``, dropping its trailing spaces."""
        if not self._in_pre:
            while len(self._out) > 0 and self._out[-1] in HORIZONTAL_SPACE:
                self._out.pop()
            self._out.append("\n")
            self._pending_gap = False

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        """Count an opening ``article``, or emit what the tag demands inside one.

        Args:
            tag: The tag name, in lower case.
            attrs: The tag's attributes, each with its value or None.
        """
        if tag == "article":
            self._depth += 1
            return
        if self._depth == 0 or self._skipping != "":
            return
        classes = dict(attrs).get("class")
        if classes is None:
            classes = ""
        if tag in SKIP_TAGS or (tag == "a" and PERMANENT_LINK_CLASS in classes):
            self._skipping = tag
        elif tag == "pre":
            self._end_line()
            self._in_pre = True
        elif tag in ("td", "th"):
            self._out.append(" | ")
        elif tag in BLOCK_TAGS:
            self._end_line()
            if tag in HEADING_MARKERS:
                self._out.append(HEADING_MARKERS[tag])
            elif tag == "li":
                self._out.append("- ")
        elif tag in INLINE_TAGS:
            self._mark_gap()

    def handle_endtag(self, tag: str) -> None:
        """Count a closing ``article``, or end inside the article what the tag's start tag began.

        Args:
            tag: The tag name, in lower case.
        """
        if tag == "article":
            self._depth = max(0, self._depth - 1)
            return
        if self._depth == 0:
            return
        if self._skipping != "":
            if tag == self._skipping:
                self._skipping = ""
            return
        if tag == "pre":
            self._in_pre = False
            self._end_line()
        elif tag in BLOCK_TAGS:
            self._end_line()
        elif tag in INLINE_TAGS:
            self._mark_gap()

    def handle_data(self, data: str) -> None:
        """Append the text: byte for byte inside ``pre``, else with its whitespace collapsed.

        Args:
            data: The text between two tags.
        """
        if self._depth == 0 or self._skipping != "":
            return
        if self._in_pre:
            self._out.append(data)
            return
        text = " ".join(data.split())
        if text == "":
            if len(self._out) > 0 and self._out[-1] not in ALL_SPACE:
                self._out.append(" ")
            return
        if len(self._out) > 0 and self._out[-1] in ALL_SPACE:
            text = text.lstrip(" ")
            self._pending_gap = False
        elif self._pending_gap and text[0] not in INLINE_PUNCTUATION:
            self._out.append(" ")
        self._pending_gap = False
        if text != "":
            self._out.append(text)


def extract_text(html: str) -> str:
    """Return the normalized text of an HTML page's article, one block per line, LF endings.

    Args:
        html: The page as fetched.

    Returns:
        The article's text, with no blank line at either end and one final newline.
    """
    parser = ArticleText()
    parser.feed(html)
    return parser.get_text().strip("\n") + "\n"


def find_default_standards_dir() -> Path:
    """Return the standards folder beside this tool."""
    return Path(__file__).resolve().parent / STANDARDS_DIRNAME


def label_path(standards: Path, path: Path, repo: Optional[Path] = None) -> str:
    """Return a path as reports name it: inside the package by the package's name, else by the repo.

    Args:
        standards: The standards folder, whose name is kept so the line reads ``standards/x.md``.
        path: The file to name.
        repo: The adopting repository, for files that live outside the package.
    """
    try:
        return "/".join(
            part for part in (standards.name, path.relative_to(standards).as_posix()) if part != ""
        )
    except ValueError:
        pass
    if repo is not None:
        try:
            return path.relative_to(repo).as_posix()
        except ValueError:
            pass
    return str(path)


def digest_bytes(data: bytes) -> str:
    """Return the SHA-256 of a text file's bytes as the installer writes them.

    CRLF is folded to LF before the bytes are hashed.

    Args:
        data: The file's bytes.
    """
    try:
        data = data.decode("utf-8").replace("\r\n", "\n").encode("utf-8")
    except UnicodeDecodeError:
        pass
    return hashlib.sha256(data).hexdigest()


def digest_file(path: Path) -> str:
    """Return the SHA-256 of a file's bytes with CRLF folded to LF.

    Args:
        path: The file to hash.
    """
    return digest_bytes(path.read_bytes())


def write_text(path: Path, text: str) -> None:
    """Write a text file atomically, with LF endings.

    Args:
        path: The file to write.
        text: The content.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".standards-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        os.replace(tmp, str(path))
    except BaseException:
        if Path(tmp).exists():
            os.unlink(tmp)
        raise


def read_manifest(standards: Path) -> Dict[str, object]:
    """Return the parsed manifest of a standards package.

    Args:
        standards: The standards folder.

    Raises:
        ValueError: When the manifest is missing, unparsable or not an object.
    """
    path = standards / MANIFEST_NAME
    name = label_path(standards, path)
    if not path.is_file():
        raise ValueError(name + ": package missing")
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(name + f": not valid JSON ({exc})")
    if not isinstance(manifest, dict):
        raise ValueError(name + ": not a JSON object")
    return manifest


def write_manifest(standards: Path, manifest: Dict[str, object]) -> None:
    """Write the manifest back with the same key order and two-space indentation.

    Args:
        standards: The standards folder.
        manifest: The manifest, already updated in place.
    """
    path = standards / MANIFEST_NAME
    write_text(path, json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")


def canonical_language(name: str) -> str:
    """Return the canonical name of a language, whatever its case or alias.

    Args:
        name: A language name, such as ``Python``, ``C++`` or ``cpp``.

    Returns:
        The name the package uses for it, such as ``python`` or ``cpp``.
    """
    lowered = name.strip().lower()
    return LANGUAGE_ALIASES.get(lowered, lowered)


def find_language_name(name: str) -> str:
    """Return the canonical name of a language given on the command line.

    Args:
        name: A language name, in any case, such as ``Python`` or ``c++``.

    Raises:
        ValueError: When the name is not one of the package's languages.
    """
    canonical = canonical_language(name)
    if canonical not in dict(LANGUAGES):
        raise ValueError(
            f"unknown language: {name} (one of {', '.join(language for language, _ in LANGUAGES)})"
        )
    return canonical


def split_languages(value: Optional[str]) -> Optional[List[str]]:
    """Return the canonical names in a comma list, or None when none was given.

    Args:
        value: The command-line value.

    Raises:
        ValueError: When a name is not a language of the package.
    """
    if value is None:
        return None
    names = [find_language_name(part) for part in value.split(",") if part.strip() != ""]
    return names if len(names) > 0 else None


def parse_rule(lines: List[str], start: int) -> Tuple[Optional[Rule], int, List[str]]:
    """Parse one rule from a level-3 heading.

    Args:
        lines: The document's lines.
        start: The index of the heading line.

    Returns:
        The rule (``id``, ``title``, ``line``, ``meta``, ``text``), or None when its heading or
        metadata line is malformed; the index of the next heading; and the problems found, each
        already prefixed with ``line N: ``.
    """
    heading = lines[start][len(LEVEL_3_HEADING) :].strip()
    match = RULE_HEADING.match(heading)
    if match is None:
        return None, start + 1, [f"line {start + 1}: malformed rule heading: {heading}"]
    rule_id, title = match[1].strip(), match[2].strip()
    if RULE_ID_RE.fullmatch(rule_id) is None:
        return None, start + 1, [f"line {start + 1}: malformed rule id: {rule_id}"]
    problems = []  # type: List[str]
    if title == "":
        problems.append(f"line {start + 1}: rule {rule_id} has no title")
    index = start + 1
    while index < len(lines) and lines[index].strip() == "":
        index += 1
    if index >= len(lines) or lines[index].startswith("#"):
        return None, index, problems + [f"line {start + 1}: rule {rule_id} has no metadata line"]
    meta_line = lines[index]
    if META_LINE.fullmatch(meta_line) is None:
        return (
            None,
            index + 1,
            problems
            + [
                f"line {index + 1}: rule {rule_id} has no single metadata line of backticked tokens"
            ],
        )
    meta = {}  # type: Meta
    for token in META_TOKEN.findall(meta_line):
        key, separator, value = token.partition("=")
        if separator == "" or key == "":
            problems.append(f"line {index + 1}: rule {rule_id} has a token without '=': {token}")
        elif key not in RULE_KEYS:
            problems.append(f"line {index + 1}: rule {rule_id} has an unknown key {key}")
        elif key in meta:
            problems.append(f"line {index + 1}: rule {rule_id} repeats {key}")
        else:
            meta[key] = value
            if value == "":
                problems.append(f"line {index + 1}: rule {rule_id} has an empty {key}")
    for key in RULE_KEYS:
        if key not in meta:
            problems.append(f"line {index + 1}: rule {rule_id} lacks {key}")
    for key, allowed in RULE_VALUES.items():
        if key in meta and meta[key] not in allowed:
            problems.append(
                f"line {index + 1}: rule {rule_id} has {key}={meta[key]} "
                f"(one of {', '.join(allowed)})"
            )
    if "check" in meta and meta["check"] != "none" and ":" not in meta["check"]:
        problems.append(f"line {index + 1}: rule {rule_id} check must be tool:rule or none")
    if "exceptions" in meta:
        for part in meta["exceptions"].split(","):
            if part not in EXCEPTION_KINDS:
                problems.append(f"line {index + 1}: rule {rule_id} has an unknown exception {part}")
    for key in ("applies", "source"):
        if key in meta and any(part.strip() == "" for part in meta[key].split(",")):
            problems.append(f"line {index + 1}: rule {rule_id} has an empty item in {key}")
    if "source" in meta and any(
        ":" not in part or part.startswith(":") or part.endswith(":")
        for part in meta["source"].split(",")
    ):
        problems.append(
            f"line {index + 1}: rule {rule_id} source must be document:section or policy:reference"
        )
    end = index + 1
    while (
        end < len(lines)
        and not lines[end].startswith(LEVEL_2_HEADING)
        and not lines[end].startswith(LEVEL_3_HEADING)
    ):
        end += 1
    text = "\n".join(lines[index + 1 : end]).strip()
    if text == "":
        problems.append(f"line {start + 1}: rule {rule_id} has no requirement text")
    return (
        {"id": rule_id, "title": title, "line": start + 1, "meta": meta, "text": text},
        end,
        problems,
    )


def parse_rules(text: str) -> Tuple[List[Rule], List[str]]:
    """Parse every rule of a standards document.

    Args:
        text: The document's Markdown. Rules run from the top to the coverage section, if any.

    Returns:
        The rules whose heading and metadata line are well formed, and the problems found.
    """
    lines = text.replace("\r\n", "\n").split("\n")
    rules = []  # type: List[Rule]
    problems = []  # type: List[str]
    index = 0
    while index < len(lines):
        if lines[index].strip() == COVERAGE_HEADING:
            break
        if lines[index].startswith(LEVEL_3_HEADING):
            rule, index, found = parse_rule(lines, index)
            problems += found
            if rule is not None:
                rules.append(rule)
            continue
        index += 1
    return rules, problems


def snapshot_sections(text: str) -> Dict[str, Tuple[int, int]]:
    """Return each section of a snapshot page with its counts of labelled lines.

    Args:
        text: The normalized text of one handbook page.

    Returns:
        Keys are the numbers of the page's numbered headings, such as ``4.5``, or the whole
        text of its unnumbered headings when the page has none. A page with numbered headings
        uses those only. Any other heading, such as the level-1 page title, closes the section.
    """
    sections = {}  # type: Dict[str, Tuple[int, int]]
    current = None  # type: Optional[str]
    numbered_page = False
    for line in text.splitlines():
        if ANY_HEADING.match(line) is not None:
            numbered = NUMBERED_HEADING.match(line)
            plain = UNNUMBERED_HEADING.match(line)
            if numbered is not None:
                numbered_page = True
                current = numbered[1]
            else:
                current = plain[1].strip() if plain is not None else None
            if current is not None:
                sections.setdefault(current, (0, 0))
            continue
        labelled = LABELLED_LINE.match(line)
        if current is not None and labelled is not None:
            required, recommended = sections[current]
            if labelled[1] == "Required":
                sections[current] = (required + 1, recommended)
            else:
                sections[current] = (required, recommended + 1)
    if numbered_page:
        sections = {
            key: value
            for key, value in sections.items()
            if NUMBERED_HEADING.match("## " + key + " ") is not None
        }
    return sections


def parse_counts(cell: str) -> Optional[Tuple[int, int]]:
    """Return the (required, recommended) counts a coverage cell states, or None when malformed.

    Args:
        cell: The middle cell of a coverage row: ``none``, or counts written as ``2 required,
            1 recommended`` with each part present only when it is non-zero.
    """
    if cell == "none":
        return 0, 0
    match = COUNTS_CELL.fullmatch(cell)
    if match is None or (match[1] is None and match[2] is None):
        return None
    counts = (
        int(match[1]) if match[1] is not None else 0,
        int(match[2]) if match[2] is not None else 0,
    )
    # A count of zero is written by leaving that part out, never as ``0 required``.
    return (
        None
        if (match[1] is not None and counts[0] == 0) or (match[2] is not None and counts[1] == 0)
        else counts
    )


def find_coverage_problems(
    text: str, sections: Optional[Dict[str, Tuple[int, int]]], rules: Dict[str, Meta]
) -> List[str]:
    """Check a document's source coverage table.

    When the snapshots' sections are given, the table is checked against them too.

    Args:
        text: The document's Markdown.
        sections: The snapshots' sections with their labelled-line counts, or None to stop after the
            table and its rows are checked, which needs no snapshot.
        rules: The package's rules by ID, for the classification check.

    Returns:
        Problems, each prefixed with ``line N: `` where a row is at fault.
    """
    lines = text.replace("\r\n", "\n").split("\n")
    start = next((i for i, line in enumerate(lines) if line.strip() == COVERAGE_HEADING), None)
    if start is None:
        return [f"no '{COVERAGE_HEADING}' section for its source pages"]
    table = lines[start + 1 :]
    table = table[
        : next((i for i, line in enumerate(table) if line.startswith(LEVEL_2_HEADING)), len(table))
    ]
    if not any(
        TABLE_ROW.match(line) is not None
        and [cell.strip() for cell in TABLE_ROW.match(line)[1].split("|")] == list(COVERAGE_HEADER)
        for line in table
    ):
        return [
            "no coverage table with the header '| Source section | Requirement lines | Rules |'"
        ]
    rows = {}  # type: Dict[str, Tuple[int, Tuple[int, int], List[str], bool]]
    problems = []  # type: List[str]
    for offset, line in enumerate(table):
        row = TABLE_ROW.match(line)
        if row is None:
            continue
        cells = [cell.strip() for cell in row[1].split("|")]
        number = start + 2 + offset
        if cells == list(COVERAGE_HEADER) or (len(cells) == 3 and set(cells[0]) <= set("-: ")):
            continue
        if len(cells) != 3:
            problems.append(f"line {number}: malformed coverage row")
            continue
        key, counts, cited = cells
        stated = parse_counts(counts)
        if stated is None:
            problems.append(
                f"line {number}: coverage counts '{counts}' are not "
                f"'N required, M recommended' or 'none'"
            )
            stated = (0, 0)
        cited_ids = [] if cited == NO_REQUIREMENT else [part.strip() for part in cited.split(",")]
        if cited != NO_REQUIREMENT and any(
            RULE_ID_RE.fullmatch(part) is None for part in cited_ids
        ):
            problems.append(
                f"line {number}: coverage row '{key}' cites something that is not a rule ID"
            )
        if key in rows:
            problems.append(f"line {number}: duplicate coverage row for '{key}'")
        rows[key] = (number, stated, cited_ids, cited == NO_REQUIREMENT)
    if sections is None:
        return problems
    for key in sections:
        if key not in rows:
            problems.append(f"coverage table has no row for source section '{key}'")
    for key, (number, stated, cited_ids, says_no_requirement) in rows.items():
        if key not in sections:
            problems.append(
                f"line {number}: coverage row '{key}' is not a section of the source page"
            )
            continue
        required, recommended = sections[key]
        if stated != (required, recommended):
            if stated == (0, 0):
                problems.append(
                    f"line {number}: coverage row '{key}' says none but the page has "
                    f"{required} required, {recommended} recommended"
                )
            else:
                problems.append(
                    f"line {number}: coverage row '{key}' states {stated[0]} required, "
                    f"{stated[1]} recommended but the page has {required} required, "
                    f"{recommended} recommended"
                )
        if says_no_requirement and (required != 0 or recommended != 0):
            problems.append(
                f"line {number}: coverage row '{key}' says '{NO_REQUIREMENT}' "
                f"but the page has labelled lines"
            )
        for rule_id in cited_ids:
            if rule_id not in rules:
                problems.append(f"line {number}: coverage row '{key}' cites unknown rule {rule_id}")
        for needed, word in ((required, "Required"), (recommended, "Recommended")):
            if needed != 0 and not any(
                word in rules[rule_id].get("classification", "")
                for rule_id in cited_ids
                if rule_id in rules
            ):
                problems.append(
                    f"line {number}: coverage row '{key}' has a {word.lower()} line "
                    f"but cites no {word} rule"
                )
    return problems


def fetch_url(url: str) -> str:
    """Fetch a page with a plain client name.

    Args:
        url: The page to fetch.

    Raises:
        OSError: When the page cannot be reached. URLError is one.
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT_SECONDS) as response:
        return response.read().decode("utf-8")


def find_manifest_problems(
    standards: Path, manifest: Dict[str, object]
) -> Tuple[Dict[str, str], Dict[str, str], List[str]]:
    """Check the manifest's shape and build the lookups the other checks need.

    Args:
        standards: The standards folder.
        manifest: The parsed manifest. A key that is not a list is replaced by an empty one.

    Returns:
        The document path to sha256, the source id to snapshot path, and the problems.
    """
    name = label_path(standards, standards / MANIFEST_NAME)
    problems = []  # type: List[str]
    for key in MANIFEST_KEYS:
        if key not in manifest:
            problems.append(f"{name}: {key} is missing")
    if (
        not isinstance(manifest.get("version"), str)
        or str(manifest.get("version", "")).strip() == ""
    ):
        problems.append(f"{name}: version must be non-empty text")
    for key in ("sources", "documents", "superseded", "retired"):
        if key in manifest and not isinstance(manifest[key], list):
            problems.append(f"{name}: {key} must be a list")
            manifest[key] = []
    if not isinstance(manifest.get("namespaces"), dict) or any(
        not isinstance(k, str) or not isinstance(v, str)
        for k, v in dict(manifest.get("namespaces", {})).items()
    ):
        problems.append(f"{name}: namespaces must map each prefix to a description")
        manifest["namespaces"] = {}
    documents, snapshots = {}, {}  # type: Dict[str, str], Dict[str, str]
    for index, source in enumerate(cast(List[object], manifest.get("sources", []))):
        where = f"{name}: sources[{index}]"
        if not isinstance(source, dict):
            problems.append(where + ": not an object")
            continue
        for key in SOURCE_KEYS:
            if not isinstance(source.get(key), str) or str(source[key]).strip() == "":
                problems.append(f"{where}: {key} is missing or empty")
        if not isinstance(source.get("id"), str) or not isinstance(source.get("snapshot"), str):
            continue
        if source["id"] in snapshots:
            problems.append(f"{where}: duplicate source id {source['id']}")
        snapshot = Path(source["snapshot"])
        if snapshot.is_absolute() or ".." in snapshot.parts:
            problems.append(f"{where}: snapshot must be a relative path inside the package")
            continue
        snapshots[source["id"]] = snapshot.as_posix()
        if HEX_64.fullmatch(str(source.get("sha256", ""))) is None:
            problems.append(f"{where}: sha256 must be 64 hex digits")
    for index, document in enumerate(cast(List[object], manifest.get("documents", []))):
        where = f"{name}: documents[{index}]"
        if not isinstance(document, dict):
            problems.append(where + ": not an object")
            continue
        for key in DOCUMENT_KEYS:
            if key not in document:
                problems.append(f"{where}: {key} is missing")
        if not isinstance(document.get("path"), str) or not isinstance(document.get("sha256"), str):
            continue
        if document["path"] in documents:
            problems.append(f"{where}: duplicate document {document['path']}")
        documents[document["path"]] = document["sha256"]
        if HEX_64.fullmatch(document["sha256"]) is None:
            problems.append(f"{where}: sha256 must be 64 hex digits")
        if not isinstance(document.get("namespaces"), list) or any(
            not isinstance(x, str) for x in cast(List[object], document["namespaces"])
        ):
            problems.append(f"{where}: namespaces must be a list of prefixes")
        if not isinstance(document.get("sources"), list) or any(
            not isinstance(x, str) or x not in snapshots
            for x in cast(List[object], document["sources"])
        ):
            problems.append(f"{where}: sources must list known source ids")
    for index, entry in enumerate(cast(List[object], manifest.get("superseded", []))):
        if not isinstance(entry, dict) or any(
            not isinstance(entry.get(key), str) or entry[key].strip() == ""
            for key in SUPERSEDED_KEYS
        ):
            problems.append(f"{name}: superseded[{index}] must have {', '.join(SUPERSEDED_KEYS)}")
    for index, rule_id in enumerate(cast(List[object], manifest.get("retired", []))):
        if not isinstance(rule_id, str) or RULE_ID_RE.fullmatch(rule_id) is None:
            problems.append(f"{name}: retired[{index}] is not a rule ID")
    return documents, snapshots, problems


def find_document_problems(
    standards: Path, documents: Dict[str, str]
) -> Tuple[Dict[str, str], List[str]]:
    """Check the installed documents against the manifest.

    Every document must exist with its manifest hash, and nothing unlisted may be installed.

    Args:
        standards: The standards folder.
        documents: The manifest's document path to sha256.

    Returns:
        The texts of the documents that exist, and the problems.
    """
    texts = {}  # type: Dict[str, str]
    problems = []  # type: List[str]
    for path, sha256 in documents.items():
        file = standards / path
        name = label_path(standards, file)
        if not file.is_file():
            problems.append(f"{name}: missing")
            continue
        digest = digest_file(file)
        if digest != sha256:
            problems.append(
                f"{name}: hash differs from the manifest ({sha256[:12]} there, "
                f"{digest[:12]} here); run freeze"
            )
        try:
            texts[path] = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(name + ": not UTF-8 text")
    for file in sorted(standards.glob("*.md")):
        if file.name not in documents:
            problems.append(f"{label_path(standards, file)}: not listed in the manifest")
    return texts, problems


def find_snapshot_problems(
    standards: Path, manifest: Dict[str, object], snapshots: Dict[str, str]
) -> List[str]:
    """Check that every snapshot exists with the hash the manifest records for its source.

    Args:
        standards: The standards folder.
        manifest: The parsed manifest.
        snapshots: The source id to snapshot path lookup.
    """
    problems = []  # type: List[str]
    for source in cast(List[Dict[str, object]], manifest.get("sources", [])):
        if not isinstance(source, dict) or source.get("id") not in snapshots:
            continue
        file = standards / snapshots[str(source["id"])]
        if not file.is_file():
            problems.append(f"{label_path(standards, file)}: missing")
        elif digest_file(file) != source.get("sha256"):
            problems.append(
                f"{label_path(standards, file)}: hash differs from the manifest; run snapshot"
            )
    return problems


def find_rule_problems(
    standards: Path, manifest: Dict[str, object], texts: Dict[str, str]
) -> Tuple[Dict[str, Meta], List[str]]:
    """Parse every document's rules and check IDs, namespaces, retirement and duplicates.

    Args:
        standards: The standards folder.
        manifest: The parsed manifest.
        texts: The documents' texts by path.

    Returns:
        The rules' metadata by ID, and the problems.
    """
    rules = {}  # type: Dict[str, Meta]
    problems = []  # type: List[str]
    parsed = []  # type: List[Tuple[str, List[Rule]]]
    for path, text in texts.items():
        found, reported = parse_rules(text)
        name = label_path(standards, standards / path)
        problems += [f"{name}: {problem}" for problem in reported]
        parsed.append((name, found))
    namespaces = cast(Dict[str, str], manifest.get("namespaces", {}))
    retired = set(cast(List[str], manifest.get("retired", [])))  # type: Set[str]
    for name, found in parsed:
        for rule in found:
            rule_id = str(rule["id"])
            where = f"{name}: line {rule['line']}: {rule_id}"
            if rule_id in retired:
                problems.append(where + " is retired and must not be defined")
            if rule_id.split("-")[0] not in namespaces:
                problems.append(where + " is in an unregistered namespace")
            if rule_id in rules:
                problems.append(where + " is a duplicate rule id")
                continue
            rules[rule_id] = cast(Meta, rule["meta"])
    return rules, problems


def find_arch_problems(standards: Path, repo: Path, texts: Dict[str, str]) -> List[str]:
    """Check that every ARCH rule ID the standards name is labelled in the repository's rules file.

    Args:
        standards: The standards folder.
        repo: The adopting repository.
        texts: The documents' texts by path.
    """
    named = set()  # type: Set[str]
    for text in texts.values():
        named.update(ARCH_ID.findall(text))
    if len(named) == 0:
        return []
    rules_file = repo / ARCH_RULES_FILE
    name = label_path(standards, rules_file, repo)
    if not rules_file.is_file():
        return [f"{name}: missing, so {', '.join(sorted(named))} cannot be confirmed"]
    text = rules_file.read_text(encoding="utf-8")
    return [
        f"{name}: {rule_id} is named in the standards but not labelled here"
        for rule_id in sorted(named)
        if rule_id not in text
    ]


def find_exceptions_problems(standards: Path, repo: Path, rules: Dict[str, Meta]) -> List[str]:
    """Check an adopting repository's exceptions file, when it has one.

    Args:
        standards: The standards folder, for the report prefix.
        repo: The adopting repository.
        rules: The package's rules by ID.
    """
    path = repo / EXCEPTIONS_NAME
    if not path.is_file():
        return []
    name = label_path(standards, path, repo)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        return [f"{name}: not valid JSON ({exc})"]
    if not isinstance(data, dict):
        return [name + ": not a JSON object"]
    problems = []  # type: List[str]
    if not isinstance(data.get("repository"), str) or str(data["repository"]).strip() == "":
        problems.append(name + ": repository is missing")
    entries = data.get("exceptions")
    if not isinstance(entries, list):
        return problems + [name + ": exceptions must be a list"]
    seen = set()  # type: Set[str]
    for index, entry in enumerate(cast(List[object], entries)):
        where = f"{name}: exceptions[{index}]"
        if not isinstance(entry, dict):
            problems.append(where + ": not an object")
            continue
        for key in EXCEPTION_KEYS:
            if key != "scope" and (
                not isinstance(entry.get(key), str) or str(entry[key]).strip() == ""
            ):
                problems.append(f"{where}: {key} is missing or empty")
        scope = entry.get("scope")
        if (
            not isinstance(scope, list)
            or len(scope) == 0
            or any(not isinstance(x, str) or x.strip() == "" for x in cast(List[object], scope))
        ):
            problems.append(where + ": scope must be a non-empty list of text")
        rule_id = entry.get("rule")
        if isinstance(rule_id, str) and rule_id.strip() != "" and rule_id not in rules:
            problems.append(f"{where}: rule {rule_id} does not exist")
        identifier = entry.get("id")
        if isinstance(identifier, str) and identifier.strip() != "":
            if identifier in seen:
                problems.append(f"{where}: duplicate exception id {identifier}")
            seen.add(identifier)
    return problems


def check(standards: Path, repo: Optional[Path], full: bool) -> int:
    """Validate the package, and the repository's exceptions file when one is given.

    Args:
        standards: The standards folder.
        repo: The adopting repository, whose exceptions file is checked.
        full: Also validate what only the owning repository has: every snapshot with its hash,
            every coverage row and count against its snapshot, and every ARCH rule against the
            repository's rules file. Without it a pass prints a second line naming what was not
            checked. Needs ``repo``.

    Returns:
        0 when everything passes; otherwise 1, after printing each problem as ``path: message``.
    """
    if full and repo is None:
        print(
            "standards: --full needs --repo, the repository that owns the package", file=sys.stderr
        )
        return ExitCode.ERROR
    problems = []  # type: List[str]
    manifest = None  # type: Optional[Dict[str, object]]
    try:
        manifest = read_manifest(standards)
    except ValueError as exc:
        problems.append(str(exc))
    rules = {}  # type: Dict[str, Meta]
    texts = {}  # type: Dict[str, str]
    if manifest is not None:
        documents, snapshots, found = find_manifest_problems(standards, manifest)
        problems += found
        texts, found = find_document_problems(standards, documents)
        problems += found
        if full:
            problems += find_snapshot_problems(standards, manifest, snapshots)
        rules, found = find_rule_problems(standards, manifest, texts)
        problems += found
        for document in cast(List[Dict[str, object]], manifest.get("documents", [])):
            path = str(document.get("path", ""))
            if path not in texts:
                continue
            name = label_path(standards, standards / path)
            sources = [str(x) for x in cast(List[object], document.get("sources", []))]
            if len(sources) == 0:
                if COVERAGE_HEADING in texts[path]:
                    problems.append(
                        f"{name}: has a '{COVERAGE_HEADING}' table but names no source pages"
                    )
                continue
            sections = None  # type: Optional[Dict[str, Tuple[int, int]]]
            if full:
                sections = {}
                for source_id in sources:
                    snapshot = standards / snapshots.get(source_id, "")
                    if snapshot.is_file():
                        for key, value in snapshot_sections(
                            snapshot.read_text(encoding="utf-8")
                        ).items():
                            sections.setdefault(key, value)
            problems += [
                f"{name}: {problem}"
                for problem in find_coverage_problems(texts[path], sections, rules)
            ]
        if full and repo is not None:
            problems += find_arch_problems(standards, repo, texts)
    if repo is not None:
        problems += find_exceptions_problems(standards, repo, rules)
    for problem in problems:
        print(problem)
    if len(problems) == 0:
        print("standards: ok")
        if not full:
            print(
                "standards: not checked here: source coverage and ARCH ownership, "
                "which gda.py check runs in the GeniusDevAgent repository"
            )
    return ExitCode.ERROR if len(problems) > 0 else ExitCode.OK


def resolve(
    standards: Path, languages: Optional[List[str]], review: bool, repo: Optional[Path]
) -> int:
    """Print the ordered local files a task loads, with the package version and each file's hash.

    Args:
        standards: The standards folder.
        languages: The canonical names of the languages to load, or every language when None.
        review: Whether to add the review checklist.
        repo: The adopting repository, whose exceptions file is added when it has one.

    Returns:
        0, or 1 when a file is missing, unlisted, or differs from its manifest hash.
    """
    manifest = read_manifest(standards)
    name = label_path(standards, standards / MANIFEST_NAME)
    version = manifest.get("version")
    if not isinstance(version, str) or version == "":
        raise ValueError(name + ": version is missing")
    hashes = {}  # type: Dict[str, str]
    for document in cast(List[Dict[str, object]], manifest.get("documents", [])):
        if isinstance(document.get("path"), str) and isinstance(document.get("sha256"), str):
            hashes[str(document["path"])] = str(document["sha256"])
    wanted = [ENTRY_DOCUMENT]
    for language in (
        languages
        if languages is not None and len(languages) > 0
        else [canonical for canonical, _ in LANGUAGES]
    ):
        document = dict(LANGUAGES).get(language)
        if document is not None and document not in wanted:
            wanted.append(document)
    if review:
        wanted.append(REVIEW_DOCUMENT)
    files = []  # type: List[Dict[str, str]]
    for document in wanted:
        path = standards / document
        reported = label_path(standards, path)
        if not path.is_file():
            raise ValueError(reported + ": missing")
        digest = digest_file(path)
        if document not in hashes:
            raise ValueError(reported + ": not listed in the manifest")
        if hashes[document] != digest:
            raise ValueError(reported + ": hash differs from the manifest")
        files.append({"path": str(path), "sha256": digest})
    result = {"version": version, "files": files, "exceptions": None}  # type: Dict[str, object]
    if repo is not None:
        exceptions = repo / EXCEPTIONS_NAME
        if exceptions.is_file():
            result["exceptions"] = {"path": str(exceptions), "sha256": digest_file(exceptions)}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return ExitCode.OK


def index(standards: Path, namespace: Optional[str], languages: Optional[List[str]]) -> int:
    """Print the rule index as JSON, parsed from the Markdown.

    Args:
        standards: The standards folder.
        namespace: When given, only rules whose ID has this prefix.
        languages: When given, only rules that apply to one of these languages or to all. A rule
            names its languages as the pages do, ``C++`` for one, so both sides are compared by
            their canonical names.

    Returns:
        0, or 1 when the manifest cannot be read.
    """
    manifest = read_manifest(standards)
    if languages is None or len(languages) == 0:
        applies_wanted = set()
    else:
        applies_wanted = set(languages) | {"all"}
    rules = []  # type: List[Dict[str, object]]
    for document in cast(List[Dict[str, object]], manifest.get("documents", [])):
        path = standards / str(document.get("path", ""))
        if not path.is_file():
            continue
        for rule in parse_rules(path.read_text(encoding="utf-8"))[0]:
            meta = cast(Meta, rule["meta"])
            rule_id = str(rule["id"])
            if namespace is not None and rule_id.split("-")[0] != namespace:
                continue
            applies = {canonical_language(part) for part in meta.get("applies", "").split(",")}
            if languages is not None and len(applies & applies_wanted) == 0:
                continue
            entry = {
                "id": rule_id,
                "title": rule["title"],
                "document": document["path"],
                "line": rule["line"],
            }  # type: Dict[str, object]
            for key in RULE_KEYS:
                entry[key] = (
                    [part.strip() for part in meta[key].split(",")]
                    if key in LIST_KEYS
                    else meta.get(key)
                )
            rules.append(entry)
    print(
        json.dumps(
            {"version": manifest.get("version"), "rules": rules}, indent=2, ensure_ascii=False
        )
    )
    return ExitCode.OK


def check_upstream(standards: Path, fetch: Callable[[str], str]) -> int:
    """Compare each source page with its snapshot and report a unified diff; write nothing.

    Args:
        standards: The standards folder.
        fetch: A function that returns a page's HTML for its URL.

    Returns:
        0 when every source is unchanged, 1 when any differs, 2 when any could not be fetched.
    """
    manifest = read_manifest(standards)
    worst = ExitCode.OK
    for source in cast(List[Dict[str, object]], manifest.get("sources", [])):
        if not isinstance(source.get("id"), str):
            continue
        source_id = str(source["id"])
        snapshot_path = standards / str(source.get("snapshot", ""))
        try:
            text = extract_text(fetch(str(source.get("url", ""))))
        except (OSError, ValueError) as exc:
            print(f"{source_id}: fetch failed: {exc}")
            worst = max(worst, ExitCode.FETCH_FAILED)
            continue
        digest = digest_bytes(text.encode("utf-8"))
        if digest == source.get("sha256"):
            print(f"{source_id}: unchanged")
            continue
        print(
            f"{source_id}: changed; manifest records {str(source.get('sha256', ''))[:12]} "
            f"and the page now hashes to {digest[:12]}"
        )
        old = snapshot_path.read_text(encoding="utf-8") if snapshot_path.is_file() else ""
        for line in difflib.unified_diff(
            old.splitlines(),
            text.splitlines(),
            fromfile=str(source.get("snapshot")),
            tofile=source_id,
            lineterm="",
        ):
            print(line)
        worst = max(worst, ExitCode.ERROR)
    return worst


def snapshot(standards: Path, fetch: Callable[[str], str]) -> int:
    """Rewrite every snapshot and the source hashes in the manifest; a reviewed maintenance step.

    Args:
        standards: The standards folder.
        fetch: A function that returns a page's HTML for its URL.

    Returns:
        0 after writing; 2, writing nothing, when any page could not be fetched.
    """
    manifest = read_manifest(standards)
    fetched = {}  # type: Dict[str, str]
    failed = False
    for source in cast(List[Dict[str, object]], manifest.get("sources", [])):
        if not isinstance(source.get("id"), str):
            continue
        try:
            fetched[str(source["id"])] = extract_text(fetch(str(source.get("url", ""))))
        except (OSError, ValueError) as exc:
            print(f"{source['id']}: fetch failed: {exc}")
            failed = True
    if failed:
        return ExitCode.FETCH_FAILED
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    for source in cast(List[Dict[str, object]], manifest.get("sources", [])):
        text = fetched[str(source["id"])]
        write_text(standards / str(source["snapshot"]), text)
        source["sha256"] = digest_bytes(text.encode("utf-8"))
        source["retrieved"] = today
        print(f"{source['id']}: snapshot written, {source['sha256'][:12]}")
    write_manifest(standards, manifest)
    return ExitCode.OK


def freeze(standards: Path) -> int:
    """Rewrite the document hashes in the manifest; run it after editing a document.

    Args:
        standards: The standards folder.

    Returns:
        0 after writing; 1, writing nothing, when a document is missing.
    """
    manifest = read_manifest(standards)
    missing = []  # type: List[str]
    for document in cast(List[Dict[str, object]], manifest.get("documents", [])):
        path = standards / str(document.get("path", ""))
        if path.is_file():
            document["sha256"] = digest_file(path)
        else:
            missing.append(label_path(standards, path) + ": missing")
    if len(missing) > 0:
        for problem in missing:
            print(problem, file=sys.stderr)
        return ExitCode.ERROR
    write_manifest(standards, manifest)
    print(
        f"freeze: wrote {len(cast(List[object], manifest.get('documents', [])))} document hashes "
        f"to {label_path(standards, standards / MANIFEST_NAME)}"
    )
    return ExitCode.OK


def build_parser() -> argparse.ArgumentParser:
    """Return the command-line parser."""
    parser = argparse.ArgumentParser(prog="standards_tool.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in COMMANDS:
        command = sub.add_parser(name)
        command.add_argument(
            "--standards",
            default=None,
            help=f"standards folder (default: {STANDARDS_DIRNAME}) beside this tool",
        )
    resolve_command = sub.choices["resolve"]
    resolve_command.add_argument(
        "--languages", default=None, help="comma list, such as python,typescript"
    )
    resolve_command.add_argument(
        "--review", action="store_true", help="also load the review checklist"
    )
    resolve_command.add_argument(
        "--repo", default=None, help="adopting repository, for its exceptions file"
    )
    sub.choices["check"].add_argument("--repo", default=None, help="adopting repository to check")
    sub.choices["check"].add_argument(
        "--full",
        action="store_true",
        help="also check the snapshots and the ARCH rules against the owning "
        "repository's rules/cpp.md; needs --repo",
    )
    index_command = sub.choices["index"]
    index_command.add_argument("--namespace", default=None, help="only rules with this ID prefix")
    index_command.add_argument("--languages", default=None, help="only rules for these languages")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Run one command.

    Args:
        argv: The arguments after the script name; sys.argv when None.

    Returns:
        The command's exit code; 1 when a file is missing, unparsable or fails its check.
    """
    args = build_parser().parse_args(argv)
    if args.standards is not None and args.standards != "":
        standards = Path(args.standards).resolve()
    else:
        standards = find_default_standards_dir()
    given_repo = getattr(args, "repo", None)
    repo = Path(given_repo).resolve() if given_repo is not None and given_repo != "" else None
    try:
        if args.command == "resolve":
            return resolve(standards, split_languages(args.languages), args.review, repo)
        if args.command == "check":
            return check(standards, repo, args.full)
        if args.command == "index":
            return index(standards, args.namespace, split_languages(args.languages))
        if args.command == "upstream":
            return check_upstream(standards, fetch_url)
        if args.command == "snapshot":
            return snapshot(standards, fetch_url)
        return freeze(standards)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return ExitCode.ERROR


if __name__ == "__main__":
    sys.exit(main())
