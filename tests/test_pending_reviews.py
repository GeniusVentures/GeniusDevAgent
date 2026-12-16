import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "pending-reviews"))
import pending  # noqa: E402


def at(day, author, *mentions, quoted=""):
    html = "".join('<a class="user-mention" href="#">@{}</a> '.format(m) for m in mentions)
    if quoted:
        html += '<blockquote><a class="user-mention" href="#">@{}</a></blockquote>'.format(quoted)
    return {"author": {"login": author}, "createdAt": "2026-01-{:02d}T00:00:00Z".format(day), "bodyHTML": html}


def pr(url, author, comments=(), requested=(), events=()):
    who = lambda name: {"requestedReviewer": {"login": name}}
    item = at(1, author)
    item.update(url=url, comments={"nodes": list(comments)}, assignees={"nodes": []}, assigned={"nodes": []},
                reviewRequests={"nodes": [who(n) for n in requested]},
                timelineItems={"nodes": [dict(who(n), createdAt=at(d, "x")["createdAt"]) for n, d in events]})
    return item


class PendingReviewsTests(unittest.TestCase):
    def test_review_requests_both_directions(self):
        items = [pr("mine", "Me", requested=["Boss"], events=[("Boss", 2), ("Boss", 5)]),
                 pr("theirs", "boss", requested=["Me"], events=[("Me", 3)])]
        lists = pending.classify(items, {"theirs"}, "me")
        self.assertEqual([(r[0][:10], r[1]) for r in lists["review_them"]], [("2026-01-05", "Boss")])
        self.assertEqual([(r[0][:10], r[1]) for r in lists["review_me"]], [("2026-01-03", "boss")])

    def test_assigned_items_are_dated_from_the_assignment(self):
        item = pr("u", "boss")
        item["assignees"] = {"nodes": [{"login": "Me"}]}
        item["assigned"] = {"nodes": [{"createdAt": at(4, "x")["createdAt"], "assignee": {"login": "Me"}}]}
        lists = pending.classify([item], set(), "me")
        self.assertEqual([(r[0][:10], r[1]) for r in lists["assigned_me"]], [("2026-01-04", "boss")])

    def test_issues_with_a_merged_fix_are_split_out(self):
        def issue(url, *prs, reopened=None):
            item = pr(url, "boss")
            item["assignees"] = {"nodes": [{"login": "me"}]}
            events = [{"source": {"url": "h/" + state + str(day), "state": state,
                                  "mergedAt": at(day, "x")["createdAt"]}} for state, day in prs]
            if reopened:
                events.append({"reopenedAt": at(reopened, "x")["createdAt"]})
            item["linked"] = {"nodes": events}
            return item
        items = [issue("fixed", ("MERGED", 3)), issue("half", ("MERGED", 3), ("OPEN", 4)),
                 issue("back", ("MERGED", 3), reopened=5), issue("none", ("CLOSED", 3))]
        lists = pending.classify(items, set(), "me")
        self.assertEqual([r[2]["url"] for r in lists["fixed_me"]], ["fixed"])
        self.assertEqual([r[2]["url"] for r in lists["assigned_me"]], ["half", "back", "none"])

    def test_markdown_is_split_by_repo_and_pings_nobody(self):
        def row(repo, number):
            item = {"number": number, "title": "[x] bump @types/node", "url": "https://h/" + repo,
                    "repository": {"nameWithOwner": "org/" + repo}}
            item["closedBy"] = {"nodes": [{"number": 9, "url": "https://h/pr", "state": "OPEN",
                                           "mergedAt": None, "repository": {"nameWithOwner": "org/a"}}]}
            return (at(2, "x")["createdAt"], "Boss", item)
        lists = {"fixed_me": [], "review_me": [], "assigned_me": [row("b", 2)], "mentions_me": [],
                 "review_them": [row("a", 1)], "mentions_them": []}
        out = pending.render(lists, "me", "org", datetime(2026, 1, 5, tzinfo=timezone.utc))
        self.assertLess(out.index("## a"), out.index("## b"))
        self.assertIn("- Review by `Boss`: [#1 \\[x\\] bump types/node](https://h/a) - since", out)
        self.assertIn("open PR: [#9](https://h/pr)", out)
        self.assertIn("open PR: [a#9](https://h/pr)", out)
        self.assertNotIn("@", out)
        self.assertNotIn("Pending on", out[:out.index("## b")])

    def test_mention_is_pending_until_the_mentioned_person_writes_again(self):
        item = pr("u", "me", comments=[
            at(2, "ann", "me"),
            at(3, "me", "bob", "cat", "codex"),
            at(4, "bob"),
            at(5, "dan", "me"),
            at(6, "eve", quoted="me"),
        ])
        lists = pending.classify([item], set(), "me")
        self.assertEqual([r[1] for r in lists["mentions_me"]], ["dan"])
        self.assertEqual([r[1] for r in lists["mentions_them"]], ["cat"])


if __name__ == "__main__":
    unittest.main()
