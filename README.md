# Agent Repo Boilerplate

A small set of files you install into a repository so that coding agents (and people) who
work in it in separate sessions know what they may do, what "done" means, and where to find
and leave the state of the work. It is plain Markdown plus two standard-library Python
scripts, with an installer that previews before it writes and never overwrites your files.

Version 2.1. See [CHANGELOG.md](CHANGELOG.md).

## Who it is for

- Repositories where coding agents do real work across many sessions, especially several
  agents on parallel branches at once.
- Maintainers who want an agent to act on its own most of the time and stop at the points
  where a person must decide.

Who should not bother: a repository one person edits with occasional autocomplete or chat
help, or a short-lived experiment. The files cost reading time on every session; if no
session ever has to pick up another one's work, that cost buys nothing.

It is not an agent, an orchestration server or a task tracker. It installs files and checks
them; nothing runs in the background.

## Why: what one project's experience showed

These conventions come from a private product repository in which several coding agents
worked in parallel and shipped often, using an older and heavier version of the same
ideas. What follows is that one project's experience, not a measurement; [docs/WHY.md](docs/WHY.md)
gives each lesson with what happened, what the convention does and what it costs.

- **Written continuity is what survived.** Sessions lost their context and machines
  restarted; in that project, work resumed from files in the repository, not from anyone's
  memory. So the state lives in `AGENTS.md`, handoffs, reports and change notes.
- **An explicit authority list paid for itself there.** A short list of what the agent may
  do without asking, and what always needs the owner's own words, let the agent act alone
  most of the time and stop where it had to.
- **A definition of done kept claims honest.** Test first, the full test run on the exact
  commit, a pull request that claims only what the tests show, and measurements reported
  with their size and method.
- **Shared single files collided.** When every change edited one changelog, parallel
  branches conflicted in it on most merges. One note file per change, assembled at release,
  is how this template avoids that.
- **A hand-kept status document drifted** from what had actually shipped. The check script
  can flag entries still marked unreleased after their change was assembled into a release.
- **Green tests did not mean the product did the right thing.** In that project a wrong
  behaviour in production was found by reading what the running product recorded. The
  template has an "Outcome check" section for where to look and how often.
- **Length was a cost.** Every agent reads the instructions at the start of every job, so
  the installed `AGENTS.md` has a word budget that the check script enforces.

## Installed layout

```text
AGENTS.md                          rules every session reads: authority, done, evidence, outcome check, handoff
.AGENT/
  RUNBOOK.md                       stable operational notes: how to run the project, where its logs are
  changes/
    README.md                      how change notes work
    CHANGE-TEMPLATE.md             copy this to YYYY-MM-DD-<slug>.md, one note per change
    archive/<version>/             notes already assembled into a release (created at release)
  handoffs/
    HANDOFF-TEMPLATE.md            copy this only when work must pass to another session before a pull request exists
  reports/
    README.md                      rules and index for audits, diagnoses, measurements and reviews
  scripts/
    assemble_changes.py            turns change notes into a changelog entry (prints unless --write)
    check.py                       read-only check of the files above; exits 1 on any problem
.cursor/
  rules/
    agent-conventions.mdc          short pointer for Cursor, which reads its own rules directory
```

`CHANGELOG.md` is created in your repository the first time you assemble a release with
`--write`, unless you already have one.

## Install, preview and upgrade

You need Python 3 and nothing else (the tests run on 3.11, 3.12 and 3.13).

```sh
git clone https://github.com/lehelkovach/agent-repo-boilerplate.git
python3 agent-repo-boilerplate/scripts/apply_template.py /path/to/your/repo          # preview only
python3 agent-repo-boilerplate/scripts/apply_template.py /path/to/your/repo --apply  # write
python3 agent-repo-boilerplate/scripts/validate_template.py /path/to/your/repo       # all files present
```

The preview prints one line per file: `WRITE` for a file it would create, `PRESERVE` for an
existing file whose content differs (it is left alone and you merge by hand), and nothing for
a file that is already identical. Running `--apply` a second time prints
`No changes required.`

**Upgrading.** Run the same two commands against a repository that already has an earlier
version. Missing files are added; every existing file you have edited is preserved. For a
preserved `AGENTS.md` the installer names the sections it lacks, for example
`missing sections: Authority, Definition of done, ...`; copy those sections from
[templates/default/AGENTS.md](templates/default/AGENTS.md). Details:
[2.0 to 2.1](docs/MIGRATION_V2_0_TO_V2_1.md), [1.x to 2.0](docs/MIGRATION_V1_TO_V2.md).

## Adapt it: what to fill in first

Open the installed `AGENTS.md` and replace the `<angle-bracket>` items. In order of value:

1. **Authority.** What an agent may do without asking (commit, open pull requests, merge on
   a green run, deploy to staging) and what always needs your own words. The second list
   ships with sending, spending, deleting, publishing and production changes; add what is
   specific to you.
2. **Definition of done.** Put your real full-test command in place of `<command>`.
3. **Outcome check.** Where the product runs, what to read there, and how often. Write
   "not deployed yet" if that is the truth.
4. `.AGENT/RUNBOOK.md` "Project notes": how to run the project and where its logs are.

Keep `AGENTS.md` within the budget in its first comment (1000 words; the template uses
about half). To change the budget, edit the number in that comment; `check.py` reads it.
Leave out step-by-step tool instructions a current coding agent follows unprompted.

## A normal day

- **Start of a session.** The agent reads `AGENTS.md`, the task, and any handoff or report
  that concerns it. Nothing else is required reading.
- **During a change.** It works on its own branch, writes the failing test first, and adds
  one note, `.AGENT/changes/YYYY-MM-DD-<slug>.md`, filled from `CHANGE-TEMPLATE.md`: what
  changed, why, how it was verified, and what a user or operator must do. Any audit or
  measurement becomes a dated file under `.AGENT/reports/` with a row in its index. Before
  finishing it runs `python3 .AGENT/scripts/check.py`, which fails on a conflict marker, a
  report missing from the index or an indexed report that does not exist, a note with an
  empty field, or an `AGENTS.md` over budget.
- **At a release.** `python3 .AGENT/scripts/assemble_changes.py --version 1.4.0` prints the
  changelog entry, with an "Action required" list first. Add `--write` to put it at the top
  of `CHANGELOG.md` and move the notes to `.AGENT/changes/archive/1.4.0/`. Then do the
  outcome check where the product runs.
- **Handing off.** State belongs in the issue or pull request. If the session ends before
  either exists, copy `.AGENT/handoffs/HANDOFF-TEMPLATE.md` to a file named for the task.

Run the check in CI if you like; it only reads:

```yaml
- run: python3 .AGENT/scripts/check.py
```

**Optional status-document check.** If you keep a status page whose lines name change-note
slugs (for example `- Search box (2026-12-09-search): unreleased`), run
`python3 .AGENT/scripts/check.py --state-doc docs/status.md`. It fails on any line that says
`unreleased`, `not released`, `not live` or `not shipped` and names a note that has already
been assembled into a release. It matches slugs only, so lines that do not name a slug are
never checked.

## Beside tool-specific files

`AGENTS.md` is the one source of policy. Several coding agents read a root `AGENTS.md`
directly. For a tool that reads its own file, keep that file a short pointer rather than a
second copy:

- **Claude Code** reads `CLAUDE.md`. A one-line `CLAUDE.md` containing `@AGENTS.md` imports
  it; add only what is specific to that tool below it.
- **Cursor** reads `.cursor/rules/`; the installed `agent-conventions.mdc` points back to
  `AGENTS.md`.

The installer never touches an existing `CLAUDE.md` or other tool file, and `check.py` scans
`CLAUDE.md` for conflict markers when one exists.

## What it deliberately does not do

- No agent runtime, server, scheduler, chat or webhook integration, or automatic spawning of
  agents.
- No required task tracker. Task state belongs in your issues or pull requests.
- No shared activity log or work queue that every session appends to.
- No overwriting, deleting or moving of your files, except that `assemble_changes.py
  --write` moves the change notes it assembled into the archive.
- No third-party dependencies.

## Developing this repository

The files that get installed are under `templates/default/`; the root `AGENTS.md` governs
work on this repository itself. Checks:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/validate_template.py
git diff --check
```

Contributions are welcome as pull requests that keep the installer dry-run by default,
idempotent and standard-library only, with a test for each behaviour.

## License

This repository does not include a license file yet. Until one is added, ask the owner
before reusing or redistributing it.
