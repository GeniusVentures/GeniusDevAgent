#!/usr/bin/env python3
"""GeniusDevAgent: install shared GNUS skills, agents and rules."""
import argparse
import os
import sys
from pathlib import Path
from typing import List, Optional

# Every gdalib module is imported before any command runs, agents via
# gdalib.install: `gda.py update` git-pulls new files and then keeps
# running in this process, so a late import would mix old and new code.
from gdalib.common import ROOT
from gdalib.gsd_evidence import gsd_evidence
from gdalib.gsd_setup import GSD_REVIEW_DEPTHS, gsd_configure
from gdalib.install import install, uninstall, update
from gdalib.rules import rules_add, rules_check, rules_update
from gdalib.sources import check


def _cmd_gsd(parser: argparse.ArgumentParser, args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    if repo == Path.home().resolve():
        print("refusing to configure the home folder", file=sys.stderr)
        return 1
    if args.review_depth is not None and args.action != "configure":
        parser.error("--review-depth applies only to gsd configure")
    if args.action == "evidence":
        if args.migrate:
            parser.error("--migrate applies only to gsd configure and gsd check")
        if not all((args.base, args.head, args.policy)):
            parser.error("gsd evidence requires --base, --head and --policy")
        return gsd_evidence(repo, args.base, args.head, args.policy)
    return gsd_configure(repo, args.action == "check", args.migrate, args.review_depth)


def _cmd_check(args: argparse.Namespace) -> int:
    errors = check(ROOT)
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


def _cmd_rules(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print("not a folder: {}".format(repo), file=sys.stderr)
        return 1
    if repo == Path.home().resolve():
        print("refusing to put rules in the home folder: {}".format(repo), file=sys.stderr)
        return 1
    if args.rules_command == "add":
        sections = [s.strip() for s in args.sections.split(",") if s.strip()]
        return rules_add(ROOT, repo, sections)
    if args.rules_command == "update":
        return rules_update(ROOT, repo)
    return rules_check(ROOT, repo, args.latest)


def _cmd_install(args: argparse.Namespace) -> int:
    return install(ROOT, Path.home(), args.gsm, os.environ, args.force)


def _cmd_uninstall(args: argparse.Namespace) -> int:
    return uninstall(Path.home())


def _cmd_update(args: argparse.Namespace) -> int:
    return update(ROOT, Path.home(), os.environ)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gda.py")
    sub = parser.add_subparsers(dest="command", required=True)
    rules = sub.add_parser("rules", help="manage the shared rules block in a project's AGENTS.md")
    rules_sub = rules.add_subparsers(dest="rules_command", required=True)
    for name in ("add", "update", "check"):
        cmd = rules_sub.add_parser(name)
        cmd.add_argument("repo", help="project folder")
        if name == "add":
            cmd.add_argument("--sections", required=True, help="comma list, e.g. core,cpp")
        if name == "check":
            cmd.add_argument("--latest", action="store_true", help="also fail when behind this clone")
    gsd = sub.add_parser("gsd", help="configure native GSD project skill registrations")
    gsd.add_argument("action", choices=("configure", "check", "evidence"))
    gsd.add_argument("repo", nargs="?", default=".")
    gsd.add_argument("--migrate", action="store_true",
                     help="also undo forced settings from the old configure (deep depth, executor review skills)")
    gsd.add_argument("--review-depth", choices=GSD_REVIEW_DEPTHS,
                     help="set workflow.code_review_depth explicitly (configure only; overrides --migrate)")
    gsd.add_argument("--base", help="full target commit SHA for evidence check")
    gsd.add_argument("--head", help="full PR head SHA for evidence check")
    gsd.add_argument("--policy", help="full approved GeniusDevAgent policy SHA")
    sub.add_parser("check", help="validate this repo")
    inst = sub.add_parser("install", help="copy skills into your home")
    inst.add_argument("--gsm", action="store_true", help="include the GSM skills")
    inst.add_argument("--force", action="store_true", help="overwrite files we did not write")
    sub.add_parser("uninstall", help="remove what install wrote")
    sub.add_parser("update", help="git pull, then install")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "gsd":
        return _cmd_gsd(parser, args)
    if args.command == "check":
        return _cmd_check(args)
    if args.command == "rules":
        return _cmd_rules(args)
    if args.command == "install":
        return _cmd_install(args)
    if args.command == "uninstall":
        return _cmd_uninstall(args)
    return _cmd_update(args)


if __name__ == "__main__":
    sys.exit(main())
