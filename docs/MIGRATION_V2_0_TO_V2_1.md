# Migrating from 2.0 to 2.1

2.1 adds files and sections; it removes nothing you rely on. The reasons for each change are
in [WHY.md](WHY.md).

## What is new

| 2.1 adds | Purpose |
|---|---|
| `AGENTS.md` sections `Authority`, `Definition of done`, `Evidence and honesty`, `Outcome check`, `Handoff` | Fill-in sections for what the agent may do alone, what "done" means, and where to check real outcomes |
| A word budget in the first comment of `AGENTS.md` (1000 words) | Keeps the file every session reads short |
| `.AGENT/changes/README.md`, `.AGENT/changes/CHANGE-TEMPLATE.md` | One note per change instead of edits to a shared changelog |
| `.AGENT/scripts/assemble_changes.py` | Builds a changelog entry from the notes at release; prints unless `--write` |
| `.AGENT/scripts/check.py` | Read-only check: conflict markers, report index, note fields, `AGENTS.md` budget, optional status document |
| Shorter `.AGENT/RUNBOOK.md` and `.cursor/rules/agent-conventions.mdc` | Mention change notes and the check; drop steps agents follow unprompted |

## Upgrade

```sh
python3 /path/to/agent-repo-boilerplate/scripts/apply_template.py /path/to/repo           # preview
python3 /path/to/agent-repo-boilerplate/scripts/apply_template.py /path/to/repo --apply   # write
```

On a 2.0 install the installer writes the four new files and reports `PRESERVE` for
`AGENTS.md`, `.AGENT/RUNBOOK.md` and `.cursor/rules/agent-conventions.mdc`, because the 2.1
versions differ from what you have. It never overwrites them. For `AGENTS.md` it lists the
missing sections, for example:

```text
APPLY PRESERVE /path/to/repo/AGENTS.md (existing content differs; manual merge required; missing sections: Authority, Definition of done, Evidence and honesty, Outcome check, Handoff)
```

Then, by hand:

1. Copy the missing sections from `templates/default/AGENTS.md` into your `AGENTS.md` and
   fill them in. Your 2.0 `Continuity` section can be replaced by `Handoff`.
2. Add the `Length budget` comment at the top of your `AGENTS.md`. Without it `check.py`
   uses 1000 words.
3. If you never edited the 2.0 `RUNBOOK.md` or Cursor rule, you can replace them with the 2.1
   versions from `templates/default/`; otherwise merge what you want.
4. Run `python3 .AGENT/scripts/check.py` and fix what it reports.
5. From now on, add a change note per change instead of editing your changelog. An existing
   `CHANGELOG.md` is kept; assembled entries are inserted under its first heading.

Running the installer again afterwards writes nothing; it keeps reporting `PRESERVE` for
files that differ from the template, which is expected.
