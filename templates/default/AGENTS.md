# Agent Instructions for {{REPOSITORY_NAME}}

<!-- Length budget: 1000 words. Every agent reads this file at the start of every job,
so keep it to authority, evidence and handoff; `.AGENT/scripts/check.py` enforces the
budget. Replace each <angle-bracket> item and delete examples that do not apply. -->

## Start of every job

- Read this file, any more specific `AGENTS.md` below it, the task, and any handoff or
  report that concerns it. Resume from these files, not from memory.
- Check the branch and working tree. Preserve work that is not yours.

## Authority

May do without asking:

- <for example: create branches, commit, open pull requests>
- <for example: merge into `<branch>` when the full test run is green>

Always needs the owner's own words (quoted, never inferred from an ambiguous reply):

- sending, posting or publishing anything in the owner's or the organization's name;
- spending money: purchases, paid services, new cloud resources;
- deleting data or rewriting shared history;
- changing production, its configuration, secrets or access;
- <anything else specific to this project>

When unsure which list an action belongs to, treat it as the second. Record a standing
permission here with its date.

## Definition of done

1. A failing test first, then the change, then that test passing.
2. The full test run (`<command>`) is green on the exact commit being merged.
3. The claim in the pull request is what the tests show and nothing more. Say what was
   not verified.
4. A measurement is reported with its size and method, never rounded up.

## Evidence and honesty

- Write each audit, diagnosis, measurement or review to
  `.AGENT/reports/YYYY-MM-DD-<slug>.md` and add it to the index in
  `.AGENT/reports/README.md` in the same change.
- Label illustrative numbers as illustrative. A target is not a result.
- Keep what was observed, what was inferred and what someone said apart, and say which
  one a conclusion rests on.

## Outcome check

Tests guard the code, not the outcome. Check what the product actually did where it runs.

- Where it runs: <URL, host, job, or "not deployed yet">
- What to read there: <logs, records or dashboards that show real results>
- How often: <after every deploy; daily; weekly>

A change that affects users is not finished until its effect has been seen there, or
its change note says that it has not been.

## Handoff

- Every change adds one note: copy `.AGENT/changes/CHANGE-TEMPLATE.md` to
  `.AGENT/changes/YYYY-MM-DD-<slug>.md`. Do not edit a shared changelog; notes are
  assembled at release by `.AGENT/scripts/assemble_changes.py`.
- Task state lives in the issue or pull request. If work must pass to another session
  before one exists, copy `.AGENT/handoffs/HANDOFF-TEMPLATE.md` to
  `.AGENT/handoffs/<task>.md`.
- Never coordinate through one shared queue or append-only log.
- Before finishing, run `python3 .AGENT/scripts/check.py`.

## Safety

- Never print or commit secrets, tokens or personal data. Name a secret only by its
  variable name.
- Never discard changes that are not yours.
