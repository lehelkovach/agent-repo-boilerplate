# Agent Runbook

Short, stable operational notes that do not belong in `AGENTS.md`: how to start the
project locally, where its logs are, which accounts exist (names only, never values).
Policy belongs in `AGENTS.md`; active work belongs in an issue or pull request.

## Start of a session

1. Read `AGENTS.md` and the task. Read a handoff or report only when one concerns it.
2. Inspect the branch, working tree, recent commits and the related pull request.

## End of a change

1. Run the definition of done in `AGENTS.md`.
2. Add one note under `.AGENT/changes/` and, for any audit or measurement, one report
   under `.AGENT/reports/` with its index row.
3. Run `python3 .AGENT/scripts/check.py`.
4. If the session ends before a pull request carries the state, write a handoff.

## After a release

1. `python3 .AGENT/scripts/assemble_changes.py --version <version>`, then `--write`.
2. Do the outcome check in `AGENTS.md` where the product runs.

## Project notes

- <how to run the project and its tests>
- <where the running product's logs or records are>
