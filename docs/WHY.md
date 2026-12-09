# Why these conventions

Each convention here answers something that went wrong, or kept going right, in one private
product repository where several coding agents worked in parallel. That repository used an older, heavier version of these
files. This is one project's experience, written down so you can judge whether it applies to
yours; it is not a study and has no numbers you should rely on.

## 1. Written continuity is what survives

- **What happened.** Agent sessions lost their context and machines restarted. Agents started
  for a single job knew nothing except what was in the repository. Work resumed from files,
  never from anyone's memory of an earlier conversation.
- **What the convention does.** `AGENTS.md` holds the rules; issues and pull requests hold
  task state; `.AGENT/handoffs/` covers the gap before a pull request exists;
  `.AGENT/reports/` keeps findings; `.AGENT/changes/` keeps what each change did.
- **What it costs.** Someone has to write these files at the end of a piece of work, and the
  next session has to read them.

## 2. An explicit authority list pays for itself

- **What happened.** A short list of what the agent could do without asking (for example,
  merge on a green test run) and what always needed the owner's own words (anything that
  sends, spends, deletes, publishes or changes production) let agents act alone most of the
  time and stop where they had to.
- **What the convention does.** The `Authority` section of `AGENTS.md`, with the
  always-ask list prefilled and a rule that an unclear case belongs on that list.
- **What it costs.** The owner has to decide and write down the lists, and keep them current
  as trust grows.

## 3. A definition of done keeps claims honest

- **What happened.** Four rules kept claims tied to evidence: a failing test first; the
  full test run on the exact commit being merged; the claim is what the tests show and
  nothing more; measurements reported with their size and method, never rounded up.
- **What the convention does.** The `Definition of done` and `Evidence and honesty` sections,
  and dated, indexed reports for anything measured.
- **What it costs.** Slower individual changes: writing the test first and running the full
  suite every time.

## 4. Shared single files collide

- **What happened.** When every change had to edit one changelog, one status file and one
  backlog, parallel branches conflicted in those files on almost every merge.
- **What the convention does.** One file per change under `.AGENT/changes/`, one per report,
  one per handoff. `assemble_changes.py` builds the changelog entry at release. Two notes
  added on two branches merge cleanly; the tests prove that case.
- **What it costs.** A release step, and changelog text that is written per change rather
  than edited as a whole.

## 5. A hand-kept "current state" document drifts

- **What happened.** A document describing what was built and live ended up contradicting
  the changelog in several places, with features marked "not live" weeks after they shipped.
- **What the convention does.** The template does not ship a state document. If you keep
  one, write the change-note slug next to each entry and run
  `check.py --state-doc <file>`; it reports entries still marked unreleased whose note has
  been assembled into a release. The check is deliberately narrow: it trusts slugs, not prose.
- **What it costs.** Writing the slug next to each entry. Lines without a slug are not
  checked.

## 6. Process guards the code, not the outcome

- **What happened.** Every check was green while the product was doing the wrong thing in
  production. It was found by reading what the running product recorded, not by tests.
- **What the convention does.** The `Outcome check` section: where the product runs, what to
  read there, how often, and a rule that a user-facing change is not finished until its
  effect has been seen there or its note says it has not.
- **What it costs.** Access to the running system and the habit of looking.

## 7. Length is a cost

- **What happened.** Every agent read the instructions at the start of every job. Rules
  written for weaker tools (which package manager, which commands in which order) were
  mostly noise for current agents; rules about authority, evidence and handoff were not.
- **What the convention does.** The installed `AGENTS.md` states a word budget (1000 words;
  the template uses about half) and `check.py` fails when the file goes over it.
- **What it costs.** Choosing what to leave out, and moving operational detail to
  `.AGENT/RUNBOOK.md` or the tool's own documentation.
