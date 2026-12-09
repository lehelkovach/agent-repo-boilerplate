# Change notes

One small file per change, so branches worked on in parallel never edit the same file.
At release the notes are assembled into one changelog entry and moved to `archive/`.

## Rules

- Copy `CHANGE-TEMPLATE.md` to `YYYY-MM-DD-<slug>.md` (the date of the change and a
  lower-case, hyphenated slug) in the same branch as the change.
- Fill in every field. Write `none` when no user or operator action is needed.
- Never edit another change's note or a shared changelog to record your change.
- `python3 .AGENT/scripts/check.py` fails when a note is missing a field.

## Release

```sh
python3 .AGENT/scripts/assemble_changes.py --version 1.4.0            # print the entry
python3 .AGENT/scripts/assemble_changes.py --version 1.4.0 --write    # write it
```

Without `--write` the script only prints. With it, the entry is added at the top of
`CHANGELOG.md` (or the file named by `--changelog`) and the notes move to
`archive/<version>/`. Review and commit the result like any other change.
