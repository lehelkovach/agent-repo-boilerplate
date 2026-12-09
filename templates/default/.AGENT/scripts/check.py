#!/usr/bin/env python3
"""Read-only check of the agent instruction, report and change-note files.

Exits 1 and prints one FAIL line per problem; exits 0 with PASS when clean.
Standard library only. It never writes.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


DEFAULT_BUDGET = 1000
BUDGET = re.compile(r"Length budget:\s*(\d+)\s*words", re.IGNORECASE)
# Git writes these at the start of a line. A bare "=======" is left out on purpose:
# it is also a Markdown heading underline, and it never appears without the others.
CONFLICT = re.compile(r"^(<{7}|>{7}|\|{7})(\s|$)")
REPORT_NAME = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*\.md")
NOTE_SLUG = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*")
NOTE_SKIP = {"README.md", "CHANGE-TEMPLATE.md"}
REQUIRED_FIELDS = ("What changed", "Why", "Verified by", "User or operator action")
FIELD = re.compile(r"^\s*[-*]\s+\*\*(?P<name>[^*]+?):\*\*\s*(?P<value>.*)$")
UNRELEASED = re.compile(r"\b(unreleased|not released|not live|not shipped)\b", re.IGNORECASE)


def instruction_files(root: Path) -> list[Path]:
    files = [root / name for name in ("AGENTS.md", "CLAUDE.md") if (root / name).is_file()]
    files += sorted((root / ".AGENT").rglob("*.md")) if (root / ".AGENT").is_dir() else []
    rules = root / ".cursor" / "rules"
    files += sorted(rules.glob("*.mdc")) if rules.is_dir() else []
    return files


def check_conflicts(root: Path) -> list[str]:
    problems = []
    for path in instruction_files(root):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if CONFLICT.match(line):
                problems.append(f"{path.relative_to(root)}:{number}: conflict marker")
                break
    return problems


def check_reports(root: Path) -> list[str]:
    directory = root / ".AGENT" / "reports"
    index = directory / "README.md"
    if not directory.is_dir():
        return []
    if not index.is_file():
        return [".AGENT/reports/README.md (the report index) is missing"]
    text = index.read_text(encoding="utf-8")
    listed = set(REPORT_NAME.findall(text.split("## Index", 1)[-1]))
    problems = []
    for path in sorted(directory.glob("*.md")):
        if path.name == "README.md":
            continue
        if not REPORT_NAME.fullmatch(path.name):
            problems.append(f".AGENT/reports/{path.name}: not named YYYY-MM-DD-<slug>.md")
        elif path.name not in listed:
            problems.append(f"report not in the index: {path.name}")
    for name in sorted(listed):
        if not (directory / name).is_file():
            problems.append(f"indexed report does not exist: {name}")
    return problems


def note_fields(path: Path) -> dict[str, str]:
    fields = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = FIELD.match(line)
        if match:
            fields[match.group("name").strip()] = match.group("value").strip()
    return fields


def check_notes(root: Path) -> list[str]:
    directory = root / ".AGENT" / "changes"
    if not directory.is_dir():
        return []
    problems = []
    for path in sorted(directory.glob("*.md")):
        if path.name in NOTE_SKIP:
            continue
        if not REPORT_NAME.fullmatch(path.name):
            problems.append(f".AGENT/changes/{path.name}: not named YYYY-MM-DD-<slug>.md")
        fields = note_fields(path)
        for name in REQUIRED_FIELDS:
            value = fields.get(name, "")
            if not value or re.fullmatch(r"<[^>]*>", value):
                problems.append(f".AGENT/changes/{path.name}: missing or empty field: {name}")
    return problems


def check_budget(root: Path) -> list[str]:
    agents = root / "AGENTS.md"
    if not agents.is_file():
        return ["AGENTS.md is missing"]
    text = agents.read_text(encoding="utf-8")
    match = BUDGET.search(text)
    budget = int(match.group(1)) if match else DEFAULT_BUDGET
    words = len(text.split())
    if words > budget:
        return [f"AGENTS.md has {words} words, over its budget of {budget}"]
    return []


def check_state_doc(root: Path, state_doc: Path) -> list[str]:
    path = root / state_doc
    if not path.is_file():
        return [f"state document not found: {state_doc}"]
    archive = root / ".AGENT" / "changes" / "archive"
    released = {p.stem: p.parent.name for p in archive.rglob("*.md")} if archive.is_dir() else {}
    problems = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        status = UNRELEASED.search(line)
        if not status:
            continue
        for slug in NOTE_SLUG.findall(line):
            if slug in released:
                problems.append(
                    f"{state_doc}:{number}: says '{status.group(1)}' but {slug} was "
                    f"released in {released[slug]}"
                )
    return problems


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", type=Path, default=Path("."),
                        help="repository root (default: current directory)")
    parser.add_argument("--state-doc", type=Path,
                        help="optional status document whose entries name change-note slugs")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    problems = (
        check_conflicts(root) + check_reports(root) + check_notes(root) + check_budget(root)
    )
    if args.state_doc:
        problems += check_state_doc(root, args.state_doc)
    for problem in problems:
        print(f"FAIL: {problem}")
    if problems:
        return 1
    print(f"PASS: {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
