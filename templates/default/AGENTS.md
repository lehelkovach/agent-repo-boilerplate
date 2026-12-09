# Agent Instructions for {{REPOSITORY_NAME}}

<!-- Length budget: 1000 words, enforced by .AGENT/scripts/check.py. Keep this line. -->
<!-- [fill: replace every item like this one, then delete this comment]
<slug> and <task> are file-name patterns. -->

## Start of every job

- Read this file, any more specific `AGENTS.md` below it, the task, and any handoff or
  report that concerns it. Resume from these files, not from memory.
- Check the branch and working tree. Preserve work that is not yours.

## Authority

May do without asking:

- [fill: for example, create branches, commit, open pull requests]
- [fill: for example, merge into the main branch when the full test run is green]

Always needs the owner's own words (quoted, never inferred from an ambiguous reply):

- sending, posting or publishing anything in the owner's or the organization's name;
- spending money: purchases, paid services, new cloud resources;
- deleting data or rewriting shared history (removing your own finished handoff is not
  deleting data; see Handoff);
- changing production, its configuration, secrets or access;
- [fill: anything else specific to this project, or delete this line]

If unsure, treat an action as the second kind. Record a standing permission here with
its date.

## Definition of done

1. A failing test first, then the change, then that test passing.
2. The full test run (`[fill: full test command]`) is green on the exact commit being
   merged. When other branches are open, combine them first on an integration branch
   (not the main branch) and run it there too.
3. The claim in the pull request is what the tests show and nothing more. Say what was
   not verified.
4. A measurement is reported with its size and method, never rounded up.

## Evidence and honesty

- Write each audit, diagnosis, measurement or review to
  `.AGENT/reports/YYYY-MM-DD-<slug>.md` and add it to the index in
  `.AGENT/reports/README.md` in the same change.
- Label illustrative numbers as illustrative. A target is not a result.
- Keep observed facts, inferences and what someone said apart; say which one a
  conclusion rests on.

## Outcome check

Tests guard the code, not the outcome.

- Where it runs: [fill: URL, host or job, or "not deployed yet"]
- What to read there: [fill: logs, records or dashboards that show real results]
- How often: [fill: after every deploy, daily or weekly]

A user-facing change is done when its effect is seen there, or its note says it was not
checked.

## Handoff

- Add one change note when the change works: copy `.AGENT/changes/CHANGE-TEMPLATE.md` to
  `.AGENT/changes/YYYY-MM-DD-<slug>.md`. Never edit a shared changelog; release steps
  are in `.AGENT/changes/README.md`.
- The task record is the issue or pull request; without a tracker, it is the branch and
  its change note.
- Unfinished work goes in a handoff, not a half-filled note: copy
  `.AGENT/handoffs/HANDOFF-TEMPLATE.md` to `.AGENT/handoffs/<task>.md` (`<task>` is the
  issue number or a short slug), commit it on the task's branch, and name that branch
  in the issue or your message to the next person.
- Handoffs live on task branches, not on the main branch. To find open work from any
  branch: `python3 .AGENT/scripts/check.py --handoffs`, or `git branch -a` and
  `git log --all --stat -- .AGENT/handoffs`.
- Once the change note records the result, remove the handoff in a commit on its branch.
- A session ends with its work committed and pushed. A branch may end with failing tests
  only if a handoff names the failing test.
- Before finishing, run `python3 .AGENT/scripts/check.py`.

## Safety

Never print or commit secrets or personal data; name a secret only by its variable.
