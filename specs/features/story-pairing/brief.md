# Brief: story pairing and promotion

## Who it's for
The agent sessions that build this project, and the owner who reads what
they report.

## The problem
A story is written before it is built and is moved to the accepted folder
once it is built and its checks pass. Nothing does that move or reminds
anyone of it, so it is left to memory. The story files are private and are
never in a session's working copy, and an old version of a story sits in
an `archive/` folder, so finding a story's files by its id is guesswork.

## End goal
What a user can see once the feature is done:

1. `python3 scripts/stories.py find <id>` prints the path of every file of
   that story, the ones in `archive/` included.
2. `python3 scripts/stories.py owed` prints `<id> complete: promote it`
   for each story that is complete and not yet in the accepted folder. A
   story is complete when at least one plan slice cites its id, every such
   slice is on `main`, and every locked check of those slices passed in
   the latest merged review.
3. `python3 scripts/stories.py refresh` saves the locked-check results of
   the latest merged review, so point 2 needs no network.
4. Every new session starts with the lines of point 2, until the
   promotion is done.
5. While a promotion is owed, a session's `gh pr create` is refused with
   one line naming the story id.

## Out of scope
- Moving the story file and writing its accepted line: safe because the
  session does it by hand once told, and the reminder stays until it has;
  revisit when a promotion is done wrong or skipped past the reminder.
- The glossary row for a new id shape: safe because it belongs to the
  shared rules, not to this repository; revisit when the shared glossary
  gains its ids table.
- Checking that a story was approved before it was planned: safe because
  the owner approves every plan PR; revisit when a plan cites a story the
  owner has not approved.
- A server-side block on opening a PR: safe because the hook is an early
  reminder and the session-start line repeats; revisit when a PR is opened
  from outside a session while a promotion is owed.

## Limits it must respect
- Public files name story ids only: never a story's path, file name or
  title, and never the folders the stories are in.
- The checks run on made-up stories, plans and results in a temporary
  folder, never on the project's own stories.
- A session must still start when the network is slow or down.

## Anything to match
The existing hooks: `.claude/hooks/block-merge.sh` for a Bash hook that
refuses a command, `.claude/hooks/model_gate.py` for a session-start hook.

## Rough slice list
The one risky slice (it changes `.claude/settings.json`, a risk-map path)
goes last, not first: it only wires up commands, so the four slices that
make those commands must be on `main` before it.

1. Find a story's files by id
2. List the promotions that are owed
3. Save the latest review results
4. Refuse to open a PR while a promotion is owed
5. Wire the two hooks

## Open questions
None that block the plan. What was not checked is in the plan's
Decisions lines.

## Shape

### Entities and invariants
| Entity | Invariants (what must always be true) |
|---|---|
| Story id | One lower-case letter and two digits (`a01`). It is one whole part of the story's file name when the name is split at `-` and `.`. Never reused |
| The two story folders | Named only in the machine's own git config (`stories.root`, `stories.accepted`) or the environment (`STORIES_ROOT`, `STORIES_ACCEPTED`); never in a tracked file |
| Saved results | A copy of one review's `results.txt`; only `refresh` writes it; it is replaced whole or not at all |
| `scripts/stories.py` | `find`, `owed` and `gate` change nothing on disk; no command moves, edits or deletes a story file |

### API sketch
One script, run from the repository root:
`python3 scripts/stories.py find <id> | owed | refresh | gate`.
`gate` reads a hook's JSON on standard input. Exit codes: 0 fine; 1 no
file for the id; 2 refused, or folders not set; 3 fetch failed.

### States
A story, as this feature sees it: not complete → complete (owed) → in the
accepted folder (done). Only the first two are worked out; the third is
where the file is.

### Expected load
| What | Number | Where the number came from | Budget it touches |
|---|---|---|---|
| `refresh` then `owed` | Once per session start, a few dozen a day | One per session | Session start: `refresh` gives up after 5 seconds |
| `gate` | Once per Bash command, hundreds a day | The hook runs on every Bash call | It fetches only for `gh pr create`; any other command reads one JSON and stops |

### Trust boundaries crossed
`refresh` reads this repository's own pull request and workflow run
through `gh`, with the session's login. Nothing is sent out. Text in the
fetched results is matched against fixed line shapes and never run.

### Key choices
| The choice | The option not taken | Why |
|---|---|---|
| "On main" is read from the `Position:` line in main's commit messages | Asking GitHub for each slice's PR | The squash message is the PR description, so the answer is already local |
| Results are fetched once and saved | Fetching inside `owed` | `owed` and the checks stay off the network; a slow fetch cannot stop a session |
| Story folders come from git config | A path in a tracked file | The folders are private; git config is shared by every working copy and never pushed |
| One script with four commands | Four scripts | They share the plan reading and the folder lookup |

### Risky slices
Slice 5, SHARED: it changes `.claude/settings.json`, which every session
loads. It tests the assumption that two more hook entries leave the
existing ones working. If that is wrong, the owner reverts the one commit
and the plan is re-cut with the entries in a file of their own.

### Shared standards still missing
`specs/glossary.md` (the id forms) does not exist yet; the id form is
stated in the table above until it does.
