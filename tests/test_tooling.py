"""Tests of the formatter and linter configuration: what ruff covers and what it leaves out.

Ruff is the formatter and linter pyproject.toml names. The Python files that no change had
touched when the standard was adopted are excluded from it, and they are excluded only for as
long as they stay as they were: an exclusion must not outlive the file it was written for. So
the baseline is pinned here by content. Nothing in this module runs ruff; CI does that.
"""

import re
import unittest
from pathlib import Path
from typing import List

from test_adoption import digest

ROOT = Path(__file__).resolve().parents[1]
# What each excluded file held when the standard was adopted.
BASELINE = {
    "gda_fleet_update.py": ("39516f1b5964c2991342853255d9e536ac946631236e437fe5537c87b825d2ff"),
    "skills/pending-reviews/pending.py": (
        "4a240371725eeb8d833cb3e77593f3ade50f3e3e1da78961543198928f710c12"
    ),
    "tests/test_agents.py": ("015bec0430dfa32b93a139415b020da4476cd6fa3ec82833c5f3d3e771e1eeea"),
    "tests/test_pending_reviews.py": (
        "826022a74b67cc56052b21018e9040994f9b40304416bc840d05d454462a1abd"
    ),
    "tests/test_standup_examples.py": (
        "64be1057dc4d29ea9411ab3365df4244e84c210c913953e144538e6f9c44590c"
    ),
}
EXCLUSION_LIST = re.compile(r"extend-exclude = \[(.*?)\]", re.DOTALL)
LISTED_PATH = re.compile(r'"([^"]+)"')


class ToolingTests(unittest.TestCase):
    """The exclusion list and the baseline name the same files, and those files did not change."""

    def read_excluded(self) -> List[str]:
        """Return the files pyproject.toml excludes from ruff."""
        text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        listed = EXCLUSION_LIST.search(text)
        self.assertIsNotNone(listed, "pyproject.toml no longer lists the excluded files")
        return LISTED_PATH.findall(listed[1] if listed else "")

    def test_excluded_files_are_the_untouched_ones(self) -> None:
        """Every excluded file is one the baseline holds.

        It is unchanged since the standard was adopted.
        """
        excluded = self.read_excluded()
        self.assertEqual(sorted(excluded), sorted(BASELINE))
        for name in excluded:
            with self.subTest(path=name):
                self.assertEqual(
                    digest((ROOT / name).read_bytes()),
                    BASELINE[name],
                    f"{name} changed since the baseline: bring the whole file up to the standard "
                    "(cleanup.md, CLEAN-040), then remove its exclusion and its entry here",
                )


if __name__ == "__main__":
    unittest.main()
