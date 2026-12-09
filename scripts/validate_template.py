#!/usr/bin/env python3
"""Validate the source template or an installed target."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = PROJECT_ROOT / "templates" / "default"
REQUIRED = (
    Path("AGENTS.md"),
    Path(".AGENT/RUNBOOK.md"),
    Path(".AGENT/handoffs/HANDOFF-TEMPLATE.md"),
    Path(".AGENT/reports/README.md"),
    Path(".AGENT/changes/README.md"),
    Path(".AGENT/changes/CHANGE-TEMPLATE.md"),
    Path(".AGENT/scripts/assemble_changes.py"),
    Path(".AGENT/scripts/check.py"),
    Path(".cursor/rules/agent-conventions.mdc"),
)
FORBIDDEN_PHRASES = (
    "agent-action-log.md",
    "agent-run-once.md",
    "SLACK_WEBHOOK_URL",
    "start a replacement agent",
)
AGENTS_SECTIONS = (
    "## Authority",
    "## Definition of done",
    "## Evidence and honesty",
    "## Outcome check",
    "## Handoff",
)
# One handoff file name everywhere in the template.
HANDOFF_NAME = re.compile(r"\.AGENT/handoffs/(<[^>]+>[^`\s)]*)")
HANDOFF_FORM = "<task>.md"
# The template must leave room inside the installed budget for the project's own rules.
TEMPLATE_WORD_LIMIT = 600


def validate(root: Path, source_template: bool) -> list[str]:
    errors: list[str] = []
    for relative in REQUIRED:
        path = root / relative
        if not path.is_file():
            errors.append(f"missing required file: {relative}")

    for relative in REQUIRED:
        path = root / relative
        if not path.is_file():
            continue
        content = path.read_text(encoding="utf-8")
        for phrase in FORBIDDEN_PHRASES:
            if phrase in content:
                errors.append(f"{relative} contains deprecated phrase: {phrase}")

    agents = root / "AGENTS.md"
    if agents.is_file() and source_template:
        content = agents.read_text(encoding="utf-8")
        if "{{REPOSITORY_NAME}}" not in content:
            errors.append("source AGENTS.md is missing {{REPOSITORY_NAME}} placeholder")
        for heading in AGENTS_SECTIONS:
            if heading not in content:
                errors.append(f"source AGENTS.md is missing section: {heading}")
        words = len(content.split())
        if words > TEMPLATE_WORD_LIMIT:
            errors.append(
                f"source AGENTS.md has {words} words; keep it under {TEMPLATE_WORD_LIMIT}"
            )
    if source_template:
        for path in sorted(p for p in root.rglob("*") if p.suffix in {".md", ".mdc"}):
            for name in HANDOFF_NAME.findall(path.read_text(encoding="utf-8")):
                if name != HANDOFF_FORM:
                    errors.append(
                        f"{path.relative_to(root)} names a handoff {name}; use {HANDOFF_FORM}"
                    )
    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate agent boilerplate files.")
    parser.add_argument(
        "target",
        nargs="?",
        type=Path,
        help="installed repository to validate; omit to validate the source template",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.target.resolve() if args.target else TEMPLATE_ROOT
    errors = validate(root, source_template=args.target is None)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"PASS: validated {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
