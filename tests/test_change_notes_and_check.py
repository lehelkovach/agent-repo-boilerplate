"""Tests for the 2.1 pieces: change notes, the assembler, the check script, the upgrade."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts" / "apply_template.py"
VALIDATOR = ROOT / "scripts" / "validate_template.py"
TEMPLATE = ROOT / "templates" / "default"
ASSEMBLE = TEMPLATE / ".AGENT" / "scripts" / "assemble_changes.py"
CHECK = TEMPLATE / ".AGENT" / "scripts" / "check.py"

NOTE = """# {title}

- **Date:** {date}
- **What changed:** {what}
- **Why:** Users asked for it.
- **Verified by:** `make test` on the merge commit.
- **User or operator action:** {action}
"""


def run(*args: str, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, check=check, text=True, capture_output=True)


def install(target: Path) -> subprocess.CompletedProcess[str]:
    return run(sys.executable, str(INSTALLER), str(target), "--apply")


FILL = re.compile(r"\[fill:[^\]]*\]")


def fill_in(root: Path) -> None:
    """Replace every fill-in placeholder, as a maintainer adapting the template would."""
    for relative in ("AGENTS.md", ".AGENT/RUNBOOK.md"):
        path = root / relative
        path.write_text(FILL.sub("filled in", path.read_text(encoding="utf-8")), encoding="utf-8")


def write_note(root: Path, slug: str, title: str, what: str = "Added a thing.",
               action: str = "none", date: str = "2026-12-09") -> Path:
    path = root / ".AGENT" / "changes" / f"{date}-{slug}.md"
    path.write_text(NOTE.format(title=title, date=date, what=what, action=action), encoding="utf-8")
    return path


def assemble(root: Path, *extra: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return run(sys.executable, str(ASSEMBLE), "--root", str(root), *extra, check=check)


def check_repo(root: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return run(sys.executable, str(CHECK), str(root), *extra, check=False)


class TemplateContentTests(unittest.TestCase):
    def test_agents_template_has_the_required_sections(self) -> None:
        content = (TEMPLATE / "AGENTS.md").read_text(encoding="utf-8")
        for heading in (
            "## Authority",
            "## Definition of done",
            "## Evidence and honesty",
            "## Outcome check",
            "## Handoff",
        ):
            self.assertIn(heading, content)
        self.assertIn("May do without asking", content)
        self.assertIn("Always needs the owner's own words", content)
        self.assertIn("Length budget:", content)
        self.assertIn("when the change works", content)
        self.assertIn("commit it on the task's branch", content)
        self.assertIn("only if a handoff names the failing test", content)
        self.assertIn("removing your own finished handoff is not\n  deleting data", content)
        self.assertIn("python3 .AGENT/scripts/check.py --handoffs", content)
        self.assertIn("git log --all --stat -- .AGENT/handoffs", content)
        self.assertIn("integration branch", content)
        self.assertIn("without a tracker", content)
        self.assertIn("then delete this comment", content)

    def test_one_handoff_file_name_everywhere(self) -> None:
        files = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "docs/MIGRATION_V1_TO_V2.md"]
        files += [p for p in TEMPLATE.rglob("*") if p.is_file() and p.suffix in {".md", ".mdc"}]
        for path in files:
            for name in re.findall(r"\.AGENT/handoffs/(<[^>]+>[^`\s)]*)", path.read_text(encoding="utf-8")):
                self.assertEqual("<task>.md", name, path)

    def test_handoff_template_names_branch_not_commit_hash(self) -> None:
        content = (TEMPLATE / ".AGENT/handoffs/HANDOFF-TEMPLATE.md").read_text(encoding="utf-8")
        self.assertNotIn("latest commit", content.lower())
        self.assertNotIn("subject line", content)
        self.assertIn("is not deleting data", content)

    def test_change_notes_readme_says_when_to_add_a_note(self) -> None:
        content = (TEMPLATE / ".AGENT/changes/README.md").read_text(encoding="utf-8")
        self.assertIn("when the change works", content)
        self.assertIn("handoff", content)
        self.assertIn("The owner chooses the version", content)
        self.assertIn("release branch", content)
        self.assertIn("--version <version> --write", content)
        template = (TEMPLATE / ".AGENT/changes/CHANGE-TEMPLATE.md").read_text(encoding="utf-8")
        self.assertIn("Visible to users", template)
        self.assertIn("not a total", template)

    def test_runbook_does_not_repeat_agents_md(self) -> None:
        content = (TEMPLATE / ".AGENT/RUNBOOK.md").read_text(encoding="utf-8")
        self.assertNotIn("## Start of a session", content)
        self.assertNotIn("## End of a change", content)

    def test_fresh_install_includes_change_notes_and_scripts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sample"
            target.mkdir()
            install(target)
            for relative in (
                ".AGENT/changes/README.md",
                ".AGENT/changes/CHANGE-TEMPLATE.md",
                ".AGENT/scripts/assemble_changes.py",
                ".AGENT/scripts/check.py",
            ):
                self.assertTrue((target / relative).is_file(), relative)
            run(sys.executable, str(VALIDATOR), str(target))
            result = check_repo(target)
            self.assertEqual(3, result.returncode, result.stdout + result.stderr)
            self.assertIn("UNFILLED: AGENTS.md:", result.stdout)
            self.assertIn("UNFILLED: .AGENT/RUNBOOK.md:", result.stdout)
            self.assertNotIn("FAIL", result.stdout)
            fill_in(target)
            result = check_repo(target)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            # File-name patterns such as <slug> and <task> are not fill-ins.
            self.assertIn("<slug>", (target / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertIn("<task>", (target / "AGENTS.md").read_text(encoding="utf-8"))


class AssembleTests(unittest.TestCase):
    def setUp(self) -> None:
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name) / "project"
        self.root.mkdir()
        install(self.root)

    def tearDown(self) -> None:
        self._directory.cleanup()

    def test_prints_by_default_and_writes_nothing(self) -> None:
        note = write_note(self.root, "login", "Login page", what="Added a login page.")
        result = assemble(self.root, "--version", "1.2.0", "--date", "2026-12-10")
        self.assertIn("## 1.2.0 — 2026-12-10", result.stdout)
        self.assertIn("Login page", result.stdout)
        self.assertIn("Added a login page.", result.stdout)
        self.assertTrue(note.is_file())
        self.assertFalse((self.root / "CHANGELOG.md").exists())

    def test_write_prepends_entry_and_archives_notes(self) -> None:
        changelog = self.root / "CHANGELOG.md"
        changelog.write_text("# Changelog\n\n## 1.0.0 — 2026-01-01\n\n- First.\n", encoding="utf-8")
        note = write_note(self.root, "export", "CSV export", action="Run the migration once.")
        assemble(self.root, "--version", "1.1.0", "--date", "2026-12-10", "--write")
        content = changelog.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("# Changelog\n\n## 1.1.0 — 2026-12-10"))
        self.assertLess(content.index("1.1.0"), content.index("1.0.0"))
        self.assertIn("Run the migration once.", content)
        self.assertFalse(note.exists())
        archived = self.root / ".AGENT/changes/archive/1.1.0" / note.name
        self.assertTrue(archived.is_file())
        self.assertTrue((self.root / ".AGENT/changes/CHANGE-TEMPLATE.md").is_file())
        self.assertTrue((self.root / ".AGENT/changes/README.md").is_file())

    def test_write_requires_version(self) -> None:
        write_note(self.root, "x", "X")
        result = assemble(self.root, "--write", check=False)
        self.assertNotEqual(0, result.returncode)

    def test_incomplete_note_blocks_assembly(self) -> None:
        path = self.root / ".AGENT/changes/2026-12-09-bad.md"
        path.write_text("# Bad\n\n- **What changed:** something\n", encoding="utf-8")
        result = assemble(self.root, "--version", "1.0.0", "--write", check=False)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("Why", result.stdout + result.stderr)
        self.assertTrue(path.is_file())
        self.assertFalse((self.root / "CHANGELOG.md").exists())

    def test_print_without_version_previews_unreleased(self) -> None:
        write_note(self.root, "a", "A")
        result = assemble(self.root)
        self.assertIn("## Unreleased", result.stdout)

    def test_notes_not_visible_to_users_are_grouped_as_internal(self) -> None:
        write_note(self.root, "visible", "Visible thing")
        hidden = write_note(self.root, "tooling", "Install conventions")
        hidden.write_text(hidden.read_text(encoding="utf-8") + "- **Visible to users:** no\n",
                          encoding="utf-8")
        out = assemble(self.root, "--version", "1.0.0").stdout
        self.assertIn("### Internal", out)
        self.assertLess(out.index("Visible thing"), out.index("### Internal"))
        self.assertGreater(out.index("Install conventions"), out.index("### Internal"))

    def test_no_notes_is_reported(self) -> None:
        result = assemble(self.root, "--version", "1.0.0", check=False)
        self.assertIn("No change notes", result.stdout)


class ParallelBranchTests(unittest.TestCase):
    def test_notes_from_two_branches_merge_without_conflict_and_assemble(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory) / "repository"
            repository.mkdir()
            run("git", "init", "-b", "main", cwd=repository)
            run("git", "config", "user.email", "tests@example.invalid", cwd=repository)
            run("git", "config", "user.name", "Boilerplate Tests", cwd=repository)
            install(repository)
            fill_in(repository)
            run("git", "add", ".", cwd=repository)
            run("git", "commit", "-m", "Install boilerplate", cwd=repository)

            run("git", "checkout", "-b", "feature-one", cwd=repository)
            write_note(repository, "feature-one", "Feature one")
            run("git", "add", ".", cwd=repository)
            run("git", "commit", "-m", "Feature one", cwd=repository)

            run("git", "checkout", "main", cwd=repository)
            run("git", "checkout", "-b", "feature-two", cwd=repository)
            write_note(repository, "feature-two", "Feature two")
            run("git", "add", ".", cwd=repository)
            run("git", "commit", "-m", "Feature two", cwd=repository)

            run("git", "checkout", "main", cwd=repository)
            run("git", "merge", "--no-edit", "feature-one", cwd=repository)
            run("git", "merge", "--no-edit", "feature-two", cwd=repository)

            self.assertEqual(0, check_repo(repository).returncode)
            result = assemble(repository, "--version", "0.2.0", "--date", "2026-12-10")
            self.assertIn("Feature one", result.stdout)
            self.assertIn("Feature two", result.stdout)


class CheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name) / "project"
        self.root.mkdir()
        install(self.root)
        fill_in(self.root)

    def tearDown(self) -> None:
        self._directory.cleanup()

    def assertFails(self, expected: str, *extra: str) -> None:
        result = check_repo(self.root, *extra)
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn(expected, result.stdout)

    def test_clean_install_passes(self) -> None:
        result = check_repo(self.root)
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("PASS", result.stdout)

    def test_conflict_marker_fails(self) -> None:
        agents = self.root / "AGENTS.md"
        agents.write_text(
            agents.read_text(encoding="utf-8") + "<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> b\n",
            encoding="utf-8",
        )
        self.assertFails("conflict marker")

    def test_conflict_marker_in_note_fails(self) -> None:
        note = write_note(self.root, "x", "X")
        note.write_text(note.read_text(encoding="utf-8") + ">>>>>>> other\n", encoding="utf-8")
        self.assertFails("conflict marker")

    def test_unindexed_report_fails(self) -> None:
        (self.root / ".AGENT/reports/2026-12-09-latency.md").write_text("# Latency\n", encoding="utf-8")
        self.assertFails("not in the index: 2026-12-09-latency.md")

    def test_indexed_report_passes_and_missing_indexed_report_fails(self) -> None:
        readme = self.root / ".AGENT/reports/README.md"
        report = self.root / ".AGENT/reports/2026-12-09-latency.md"
        report.write_text("# Latency\n", encoding="utf-8")
        readme.write_text(
            readme.read_text(encoding="utf-8")
            + "| 2026-12-09 | [Latency](2026-12-09-latency.md) | How slow? | Fine. |\n",
            encoding="utf-8",
        )
        self.assertEqual(0, check_repo(self.root).returncode)
        report.unlink()
        self.assertFails("indexed report does not exist: 2026-12-09-latency.md")

    def test_change_note_missing_field_fails(self) -> None:
        (self.root / ".AGENT/changes/2026-12-09-bad.md").write_text(
            "# Bad\n\n- **What changed:** x\n- **Why:**\n", encoding="utf-8"
        )
        self.assertFails("2026-12-09-bad.md: missing or empty field: Why")

    def test_change_note_with_placeholder_fails(self) -> None:
        write_note(self.root, "ph", "Placeholder", what="<what changed>")
        self.assertFails("missing or empty field: What changed")

    def test_unfilled_placeholder_is_reported_and_real_problems_win(self) -> None:
        runbook = self.root / ".AGENT/RUNBOOK.md"
        runbook.write_text(runbook.read_text(encoding="utf-8") + "- [fill: log location]\n",
                           encoding="utf-8")
        result = check_repo(self.root)
        self.assertEqual(3, result.returncode, result.stdout)
        self.assertIn("UNFILLED: .AGENT/RUNBOOK.md:", result.stdout)
        (self.root / ".AGENT/reports/2026-12-09-x.md").write_text("# X\n", encoding="utf-8")
        result = check_repo(self.root)
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("UNFILLED", result.stdout)
        self.assertIn("FAIL", result.stdout)

    def test_instruction_comment_left_in_place_counts_as_unfilled(self) -> None:
        agents = self.root / "AGENTS.md"
        agents.write_text(agents.read_text(encoding="utf-8")
                          + "<!-- [fill: replace every item like this one, then delete this comment] -->\n",
                          encoding="utf-8")
        result = check_repo(self.root)
        self.assertEqual(3, result.returncode, result.stdout)
        self.assertIn("then delete this comment", result.stdout)

    def test_change_note_with_fill_placeholder_fails(self) -> None:
        write_note(self.root, "fp", "Fill placeholder", what="[fill: what changed]")
        self.assertFails("missing or empty field: What changed")

    def test_change_note_with_unfilled_optional_field_fails(self) -> None:
        note = write_note(self.root, "opt", "Optional")
        note.write_text(note.read_text(encoding="utf-8")
                        + "- **Visible to users:** [fill: yes or no]\n", encoding="utf-8")
        self.assertFails("unfilled field: Visible to users")

    def test_agents_over_budget_fails(self) -> None:
        agents = self.root / "AGENTS.md"
        agents.write_text(agents.read_text(encoding="utf-8") + ("word " * 2000) + "\n", encoding="utf-8")
        self.assertFails("AGENTS.md has")

    def test_budget_is_read_from_agents_file(self) -> None:
        agents = self.root / "AGENTS.md"
        content = agents.read_text(encoding="utf-8")
        agents.write_text(content.replace("Length budget: 1000 words", "Length budget: 50 words"),
                          encoding="utf-8")
        self.assertFails("budget of 50")

    def test_state_document_flags_released_entries_still_marked_unreleased(self) -> None:
        archive = self.root / ".AGENT/changes/archive/1.0.0"
        archive.mkdir(parents=True)
        (archive / "2026-12-01-search.md").write_text("# Search\n", encoding="utf-8")
        state = self.root / "docs/state.md"
        state.parent.mkdir()
        state.write_text(
            "- Search (2026-12-01-search): unreleased\n- Export (2026-12-05-export): unreleased\n",
            encoding="utf-8",
        )
        self.assertFails("2026-12-01-search", "--state-doc", "docs/state.md")
        result = check_repo(self.root, "--state-doc", "docs/state.md")
        self.assertNotIn("2026-12-05-export", result.stdout)


class HandoffListingTests(unittest.TestCase):
    def test_lists_handoffs_committed_on_other_branches(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory) / "repository"
            repository.mkdir()
            run("git", "init", "-b", "main", cwd=repository)
            run("git", "config", "user.email", "tests@example.invalid", cwd=repository)
            run("git", "config", "user.name", "Boilerplate Tests", cwd=repository)
            install(repository)
            fill_in(repository)
            run("git", "add", ".", cwd=repository)
            run("git", "commit", "-m", "Install boilerplate", cwd=repository)
            run("git", "checkout", "-b", "task/42-login", cwd=repository)
            (repository / ".AGENT/handoffs/42-login.md").write_text("# Handoff\n", encoding="utf-8")
            run("git", "add", ".", cwd=repository)
            run("git", "commit", "-m", "Handoff for 42", cwd=repository)
            run("git", "checkout", "main", cwd=repository)
            before = run("git", "status", "--porcelain", cwd=repository).stdout

            result = check_repo(repository, "--handoffs")

            self.assertEqual(0, result.returncode, result.stdout)
            self.assertIn("HANDOFF: task/42-login: .AGENT/handoffs/42-login.md", result.stdout)
            self.assertNotIn("HANDOFF-TEMPLATE.md", result.stdout)
            self.assertEqual(before, run("git", "status", "--porcelain", cwd=repository).stdout)
            self.assertNotIn("HANDOFF:", check_repo(repository).stdout)

    def test_handoffs_mode_outside_git_is_a_note_not_a_failure(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sample"
            target.mkdir()
            install(target)
            fill_in(target)
            result = check_repo(target, "--handoffs")
            self.assertEqual(0, result.returncode, result.stdout)
            self.assertIn("not a git repository", result.stdout)


class UpgradeTests(unittest.TestCase):
    def test_v2_0_install_gets_only_missing_files_and_section_hints(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sample"
            target.mkdir()
            install(target)
            # Simulate a 2.0 install: no change notes or scripts, an older AGENTS.md.
            for relative in (
                ".AGENT/changes/README.md",
                ".AGENT/changes/CHANGE-TEMPLATE.md",
                ".AGENT/scripts/assemble_changes.py",
                ".AGENT/scripts/check.py",
            ):
                (target / relative).unlink()
            old_agents = "# Agent Instructions for sample\n\n## Workflow\n\n- Our own rule.\n"
            (target / "AGENTS.md").write_text(old_agents, encoding="utf-8")
            runbook = target / ".AGENT/RUNBOOK.md"
            runbook.write_text("# Our runbook\n", encoding="utf-8")

            result = install(target)

            self.assertEqual(old_agents, (target / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertEqual("# Our runbook\n", runbook.read_text(encoding="utf-8"))
            self.assertTrue((target / ".AGENT/changes/CHANGE-TEMPLATE.md").is_file())
            self.assertTrue((target / ".AGENT/scripts/check.py").is_file())
            agents_line = next(
                line for line in result.stdout.splitlines() if line.rstrip().endswith(")")
                and "AGENTS.md" in line
            )
            self.assertIn("PRESERVE", agents_line)
            self.assertIn("missing sections: Authority, Definition of done", agents_line)

            second = install(target)
            self.assertNotIn("WRITE", second.stdout)


if __name__ == "__main__":
    unittest.main()
