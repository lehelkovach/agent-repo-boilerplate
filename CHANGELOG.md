# Changelog

## 2.1 — unreleased

- `AGENTS.md` template rewritten around short fill-in sections: Authority, Definition of
  done, Evidence and honesty, Outcome check, Handoff. It states a 1000-word budget and uses
  about half of it.
- Change notes: `.AGENT/changes/` with a README and template, one file per change.
- `.AGENT/scripts/assemble_changes.py` assembles notes into a changelog entry (prints by
  default; `--write` updates the changelog and archives the notes).
- `.AGENT/scripts/check.py`, a read-only check for conflict markers, the report index,
  change-note fields, the `AGENTS.md` budget and, optionally, a status document.
- Installer: for a preserved `AGENTS.md`, names the 2.1 sections it lacks. Upgrading a 2.0
  install adds only the missing files.
- `check.py` lists `[fill: ...]` items left in `AGENTS.md` and `RUNBOOK.md` as UNFILLED
  (exit 3 when nothing else fails), flags unfilled note fields, and with `--handoffs` lists
  handoff files committed on every branch.
- Change notes have an optional `Visible to users` field; `no` puts a note under
  "Internal" in the release entry. The template asks for tests by name, not totals.
- One handoff file name, `.AGENT/handoffs/<task>.md`, committed on the task's branch;
  release steps (owner chooses the version, assemble on a release branch, then tag) in
  `.AGENT/changes/README.md`; integration-branch test run before merging parallel work.
- `RUNBOOK.md` reduced to project notes; shorter Cursor rule.
- Documentation: README rewritten for first-time readers, `docs/WHY.md`,
  `docs/MIGRATION_V2_0_TO_V2_1.md`.

## 2.0

- Root `AGENTS.md` replaces `.AGENT/agent.md`; one handoff file per task replaces the
  shared action log and run-once queue.
- `.AGENT/reports/` with an index for audits, diagnoses, measurements and reviews.
- Dry-run-first, idempotent installer and v1 upgrader. See
  [docs/MIGRATION_V1_TO_V2.md](docs/MIGRATION_V1_TO_V2.md).
