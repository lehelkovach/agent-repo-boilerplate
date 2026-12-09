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
  RUNBOOK.md                       project notes: how to run it and its tests, where its logs are
  changes/
    README.md                      how change notes work
    CHANGE-TEMPLATE.md             copy this to YYYY-MM-DD-<slug>.md, one note per change
    archive/<version>/             notes already assembled into a release (created at release)
  handoffs/
    HANDOFF-TEMPLATE.md            copy to <task>.md on the task's branch when unfinished work passes to another session
  reports/
    README.md                      rules and index for audits, diagnoses, measurements and reviews
  scripts/
    assemble_changes.py            turns change notes into a changelog entry (prints unless --write)
    check.py                       read-only check of the files above; exit 0 pass, 1 problem, 3 fill-ins left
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

The preview prints one line per file: `DRY-RUN WRITE` for a file it would create,
`DRY-RUN PRESERVE` for an existing file whose content differs (it is left alone and you merge
by hand), and nothing for a file that is already identical. With `--apply` the same lines
start with `APPLY`. Running `--apply` a second time prints `No changes required.`

Then commit the installed files on a branch and merge them like any other change, with one
change note marked `Visible to users: no`. A fresh install makes `check.py` exit 3 and list
each `[fill: ...]` item until you fill them in (next section).

**Upgrading.** Run the same two commands against a repository that already has an earlier
version. Missing files are added; every existing file you have edited is preserved. For a
preserved `AGENTS.md` the installer names the sections it lacks, for example
`missing sections: Authority, Definition of done, ...`; copy those sections from
[templates/default/AGENTS.md](templates/default/AGENTS.md). Details:
[2.0 to 2.1](docs/MIGRATION_V2_0_TO_V2_1.md), [1.x to 2.0](docs/MIGRATION_V1_TO_V2.md).

## Adapt it: what to fill in first

Open the installed `AGENTS.md` and replace every `[fill: ...]` item, then delete the
comment at the top that tells you to. Names in angle brackets, such as `<slug>` and `<task>`,
are file-name patterns and stay as they are. In order of value:

1. **Authority.** What an agent may do without asking (commit, open pull requests, merge on
   a green run, deploy to staging) and what always needs your own words. The second list
   ships with sending, spending, deleting, publishing and production changes; add what is
   specific to you.
2. **Definition of done.** Put your real full-test command in place of
   `[fill: full test command]`.
3. **Outcome check.** Where the product runs, what to read there, and how often. Write
   "not deployed yet" if that is the truth.
4. `.AGENT/RUNBOOK.md`: how to run the project and its tests, and where its logs are.

Keep `AGENTS.md` within the budget in its first comment (1000 words; the template uses
about 600). To change the budget, edit the number in that comment; `check.py` reads it.
Leave out step-by-step tool instructions a current coding agent follows unprompted.

**What a small or solo repository can skip.** Authority, the definition of done and change
notes are the core. You can delete the Cursor rule if nobody uses Cursor, leave
`.AGENT/reports/` empty until you measure something, write "not deployed yet" under the
outcome check until there is a deployment, and keep `RUNBOOK.md` to the two or three
commands you would otherwise repeat. Handoffs are only for work that stops unfinished.

## A normal day

- **Start of a session.** The agent reads `AGENTS.md`, the task, and any handoff or report
  that concerns it. Handoffs live on their task branches, not on the main branch, so to
  find open work from any branch run `python3 .AGENT/scripts/check.py --handoffs` (lists
  each `.AGENT/handoffs/<task>.md` on every local and remote-tracking branch), or
  `git branch -a` and `git log --all --stat -- .AGENT/handoffs`.
- **During a change.** It works on its own branch and writes the failing test first. When
  the change works it adds one note, `.AGENT/changes/YYYY-MM-DD-<slug>.md`, filled from
  `CHANGE-TEMPLATE.md`: what changed, why, which tests or command verified it, what a user
  or operator must do, and whether users can see it. Any audit or measurement becomes a
  dated file under `.AGENT/reports/` with a row in its index. Before asking for a merge
  while other branches are open, it combines them on an integration branch (not the main
  branch) and runs the full test run there, because branches that pass alone can still
  conflict together. Before finishing it runs `python3 .AGENT/scripts/check.py`.
- **Handing off.** The task record is the issue or pull request; with no tracker, it is the
  branch and its change note. Work that stops unfinished gets a handoff: copy
  `.AGENT/handoffs/HANDOFF-TEMPLATE.md` to `.AGENT/handoffs/<task>.md`, commit it on the
  task's branch, and name that branch in the issue or the message to the next person. A
  session ends with its work committed and pushed; a branch may end red only if its handoff
  names the failing test. Once the change note records the result, the handoff is removed
  in a commit on that branch, which is not "deleting data": it stays in the history.
- **At a release.** The owner chooses the version. On a release branch made from the main
  branch, `python3 .AGENT/scripts/assemble_changes.py --version 1.4.0 --write` puts the
  entry at the top of `CHANGELOG.md` (that heading is where the version is recorded) and
  moves the notes to `.AGENT/changes/archive/1.4.0/`. Commit both on the release branch and
  merge it; the owner then tags the merge commit `1.4.0`. Without `--write` (and without
  `--version`) the script only prints a preview. Then do the outcome check where the
  product runs. The full steps are in the installed `.AGENT/changes/README.md`.

**What `check.py` checks, and what it does not.** It fails (exit 1) on a conflict marker in
`AGENTS.md`, `CLAUDE.md`, `.AGENT/**/*.md` or the Cursor rules; a report missing from the
index or an indexed report that does not exist; a change note with an empty or unfilled
field; and an `AGENTS.md` over its budget. With no failures but `[fill: ...]` items left in
`AGENTS.md` or `RUNBOOK.md`, it lists each as `UNFILLED` and exits 3. It checks only the shape
of these convention files. It does not run your tests, look at uncommitted work, or know
whether a branch is green; the definition of done covers that.

Run the check in CI if you like; it only reads, and both exit 1 and exit 3 fail the step:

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
