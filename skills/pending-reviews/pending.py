#!/usr/bin/env python3
"""List open review requests, assignments, unanswered @mentions and issues with a fix PR, using gh."""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone

# ponytail: only the newest 50 reviews/threads and 100 comments per item are read;
# page the inner connections if an old mention on a very busy PR goes missing.
_BODY = "author{login} createdAt bodyHTML"
_COMMON = ("url number title createdAt repository{nameWithOwner} " + _BODY + " comments(last:100){nodes{" + _BODY + "}}"
           " assignees(first:20){nodes{login}}"
           " assigned:timelineItems(itemTypes:ASSIGNED_EVENT,last:30){nodes{... on AssignedEvent{createdAt assignee{... on User{login}}}}}")
_WHO = "requestedReviewer{__typename ... on User{login} ... on Team{combinedSlug}}"
_PR = "number url state mergedAt baseRefName repository{nameWithOwner}"
_LINKED = (" closedBy:closedByPullRequestsReferences(first:10,includeClosedPrs:true){nodes{" + _PR + "}}"
           " linked:timelineItems(itemTypes:[CROSS_REFERENCED_EVENT,REOPENED_EVENT],last:50){nodes{"
           "... on CrossReferencedEvent{source{... on PullRequest{" + _PR + "}}} ... on ReopenedEvent{reopenedAt:createdAt}}}")
QUERY = """query($q:String!,$cursor:String){search(type:ISSUE,query:$q,first:20,after:$cursor){
pageInfo{hasNextPage endCursor}
nodes{
... on Issue{%(common)s%(linked)s}
... on PullRequest{%(common)s isDraft
  reviewRequests(first:30){nodes{%(who)s}}
  timelineItems(itemTypes:REVIEW_REQUESTED_EVENT,last:50){nodes{... on ReviewRequestedEvent{createdAt %(who)s}}}
  reviews(last:50){nodes{%(body)s}}
  reviewThreads(last:50){nodes{comments(last:30){nodes{%(body)s}}}}}
}}}""" % {"common": _COMMON, "who": _WHO, "body": _BODY, "linked": _LINKED}

_QUOTE = re.compile(r"<blockquote.*?</blockquote>", re.S)
# GitHub only renders this class for real users, never for code spans or teams.
_MENTION = re.compile(r'<a class="user-mention[^"]*"[^>]*>@([^<]+)</a>')

# Bot commands such as "@codex review": these logins never answer under that name.
_BOTS = {"claude", "codex", "coderabbitai", "copilot", "dependabot"}


def gh(*args):
    try:
        proc = subprocess.run(["gh"] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8")
    except OSError as exc:
        sys.exit("cannot run gh: {}".format(exc))
    if proc.returncode:
        sys.exit("gh failed: {}".format(proc.stderr.strip()))
    return proc.stdout


def search(query):
    nodes, cursor = [], None
    while True:
        args = ["api", "graphql", "-f", "query=" + QUERY, "-f", "q=" + query]
        if cursor:
            args += ["-f", "cursor=" + cursor]
        page = json.loads(gh(*args))["data"]["search"]
        nodes += [n for n in page["nodes"] if n]
        if not page["pageInfo"]["hasNextPage"]:
            return nodes
        cursor = page["pageInfo"]["endCursor"]


def messages(item):
    """(time, author, mentioned logins) for the body and every comment and review, oldest first."""
    nodes = [item] + item["comments"]["nodes"] + item.get("reviews", {}).get("nodes", [])
    for thread in item.get("reviewThreads", {}).get("nodes", []):
        nodes += thread["comments"]["nodes"]
    out = []
    for node in nodes:
        author = ((node.get("author") or {}).get("login") or "").lower()
        html = _QUOTE.sub("", node.get("bodyHTML") or "")
        mentioned = {m.lower() for m in _MENTION.findall(html)}
        out.append((node["createdAt"], author, mentioned))
    return sorted(out, key=lambda m: m[0])


def _reviewer(node):
    who = node.get("requestedReviewer") or {}
    return who.get("login") or who.get("combinedSlug")


def _requested_at(item, name):
    times = [e["createdAt"] for e in item["timelineItems"]["nodes"] if _reviewer(e) == name]
    return max(times) if times else item["createdAt"]


def fix_prs(item):
    """(merged, open) PRs that close or mention an issue; empty for PRs."""
    events = item.get("linked", {}).get("nodes", [])
    reopened = max([e["reopenedAt"] for e in events if e.get("reopenedAt")], default="")
    nodes = item.get("closedBy", {}).get("nodes", []) + [e.get("source") for e in events]
    prs = sorted({n["url"]: n for n in nodes if n and n.get("url")}.values(), key=lambda n: n["url"])
    # A merge from before the last reopen did not fix it.
    return ([p for p in prs if p["state"] == "MERGED" and p["mergedAt"] > reopened],
            [p for p in prs if p["state"] == "OPEN"])


def classify(items, requested_urls, user):
    """Return the pending lists as (since, who, item) tuples."""
    me = user.lower()
    lists = {"fixed_me": [], "review_me": [], "assigned_me": [], "mentions_me": [], "review_them": [], "mentions_them": []}
    for item in items:
        msgs = messages(item)
        mine = ((item.get("author") or {}).get("login") or "").lower() == me
        requested = [_reviewer(n) for n in item.get("reviewRequests", {}).get("nodes", [])]
        requested = [name for name in requested if name]

        if item["url"] in requested_urls:
            # A team request has no login of ours; fall back to the newest request.
            direct = [n for n in requested if n.lower() == me] or [n for n in requested if "/" in n]
            since = max([_requested_at(item, n) for n in direct] or [item["createdAt"]])
            author = (item.get("author") or {}).get("login") or "ghost"
            lists["review_me"].append((since, author, item))
        if me in [(n.get("login") or "").lower() for n in item["assignees"]["nodes"]]:
            times = [e["createdAt"] for e in item["assigned"]["nodes"]
                     if ((e.get("assignee") or {}).get("login") or "").lower() == me]
            author = (item.get("author") or {}).get("login") or "ghost"
            merged, pending_prs = fix_prs(item)
            key = "fixed_me" if merged and not pending_prs else "assigned_me"
            lists[key].append((max(times or [item["createdAt"]]), author, item))
        if mine:
            for name in requested:
                if name.lower() != me:
                    lists["review_them"].append((_requested_at(item, name), name, item))

        last_by = {}
        for when, author, _ in msgs:
            last_by[author] = when
        asked_me, i_asked = {}, {}
        for when, author, mentioned in msgs:
            if author != me and me in mentioned and when > last_by.get(me, ""):
                asked_me.setdefault(author, when)
            if author == me:
                for other in mentioned - _BOTS - {me}:
                    if when > last_by.get(other, ""):
                        i_asked.setdefault(other, when)
        lists["mentions_me"] += [(when, who, item) for who, when in asked_me.items()]
        lists["mentions_them"] += [(when, who, item) for who, when in i_asked.items()]
    return lists


# Logins go in backticks, not after "@": a pasted report must not ping everyone in it.
GROUPS = (
    ("Merged fix but still open: verify and close", (("fixed_me", "Assigned, opened by"),)),
    ("Pending on `{user}`", (("review_me", "Review requested by"), ("assigned_me", "Assigned, opened by"),
                             ("mentions_me", "Unanswered mention from"))),
    ("Waiting on others", (("review_them", "Review by"), ("mentions_them", "Reply from"))),
)


def line(since, who, item, verb, now):
    then = datetime.fromisoformat(since.replace("Z", "+00:00"))
    title = item["title"].replace("@", "").replace("[", "\\[").replace("]", "\\]")
    repo = item["repository"]["nameWithOwner"]

    def ref(pr):
        other = pr["repository"]["nameWithOwner"]
        return "[{}#{}]({})".format("" if other == repo else other.split("/")[-1], pr["number"], pr["url"])

    merged, pending_prs = fix_prs(item)
    notes = ""
    if merged:
        notes += " - merged: " + ", ".join("{} into {}".format(ref(p), p["baseRefName"]) for p in merged)
    if pending_prs:
        notes += " - open PR: " + ", ".join(map(ref, pending_prs))
    return "- {} `{}`: [#{} {}]({}){} - since {} ({}d){}".format(
        verb, who, item["number"], title, item["url"], " (draft)" if item.get("isDraft") else "",
        then.astimezone().strftime("%Y-%m-%d"), (now - then).days, notes)


def render(lists, user, org, now):
    out = ["# Pending for `{}` in {} - {}".format(user, org, now.astimezone().strftime("%Y-%m-%d %H:%M"))]
    repo_of = lambda row: row[2]["repository"]["nameWithOwner"].split("/")[-1]
    repos = sorted({repo_of(row) for rows in lists.values() for row in rows}, key=str.lower)
    for repo in repos:
        out.append("\n## " + repo)
        for heading, kinds in GROUPS:
            lines = [line(*row, verb=verb, now=now) for key, verb in kinds
                     for row in sorted(lists[key], key=lambda r: r[0]) if repo_of(row) == repo]
            if lines:
                out += ["\n**{}**".format(heading.format(user=user))] + lines
    if not repos:
        out.append("\nNothing pending.")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", help="GitHub login (default: the current gh login)")
    parser.add_argument("--org", default="GeniusVentures")
    args = parser.parse_args()
    user = args.user or gh("api", "user", "--jq", ".login").strip()
    base = "org:{} is:open archived:false ".format(args.org)

    requested = search(base + "is:pr review-requested:" + user)
    items = {n["url"]: n for n in requested}
    for qualifier in ("involves:", "assignee:", "mentions:", "reviewed-by:"):
        items.update((n["url"], n) for n in search(base + qualifier + user))

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    lists = classify(items.values(), {n["url"] for n in requested}, user)
    print(render(lists, user, args.org, datetime.now(timezone.utc)))


if __name__ == "__main__":
    main()
