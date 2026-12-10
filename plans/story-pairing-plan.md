# Plan: story-pairing

- **Brief:** specs/features/story-pairing/brief.md (with its Shape)
- **Shared standards:** none needed; the feature has no screen and no service
- **Flags:** none

## Owed
- none (first slices of the feature)

## Slice 1
- **Slice brief:** specs/features/story-pairing/S-001.md
- **Story:** none (project tooling; no story file)
- **Statement:** The find command prints every file of a story.
- **Criteria:** AC-1, AC-2
- **Risk class:** none
- **Depth:** SKIM; undo: easy, because reverting the commit removes two
  new files that nothing calls; spread: small, because no hook, workflow
  or script runs `scripts/stories.py` before slice 5; read: `.gitignore`
  (the story folders are ignored, so they are never in a working copy).
- **Threat model:** not an ACCESS slice.
- **Why here:** slices 2 and 4 use its file lookup to tell whether a
  story is already in the accepted folder.
- **Why this size:** one trigger, one outcome; est. 20 diff lines plus a
  unit test.
- **Locked checks:** 2 `CHECK` groups, no `REGRESSION` group.
  CHECK 1 (happy and edge, AC-1): the story's files in the first folder,
  in its `archive/`, in the accepted folder and only in `archive/` are
  each printed, with the folders taken from git config and from the
  environment; `a011` and `ba01` files are not.
  CHECK 2 (unhappy, AC-2): an id with no file exits 1 with one line
  naming it; folders not set exits 2 with one line naming `stories.root`.
  LOCKED: acceptance/story-pairing-find.sh
- **Flags added:** none
- **Risks scanned:** app-wide only
- **Budget touched:** none, because it lists two small folders, on no
  hot path.
- **Watch in production:** none, because nothing runs it until slice 5;
  that slice names the signal.
- **Decisions:** the id is matched as a whole part of the file name; not
  taken: reading an id line inside the file, because whether every story
  file has one was not checked. The folders come from git config; not
  taken: a path in a tracked file, which would publish it.
- **Intermediate state:** the command exists and nothing calls it.
  Intended; no flag.
- **Undo:** revert the commit.

## Slice 2
- **Slice brief:** specs/features/story-pairing/S-002.md
- **Story:** none (project tooling; no story file)
- **Statement:** The owed command lists each complete story not yet promoted.
- **Criteria:** AC-3, AC-4, AC-5
- **Risk class:** none
- **Depth:** SKIM; undo: easy, because reverting the commit removes one
  command that nothing calls; spread: small, as slice 1; read: the review
  workflow's result lines (`.github/workflows/slice-review.yml` lines 296
  to 297 write `PASS <path>` or `FAIL <path>`; lines 271 to 280 indent a
  check's own output) and `.github/scripts/test-lock.sh` line 14 (the
  `LOCKED:` line shape).
- **Threat model:** not an ACCESS slice.
- **Why here:** slice 4 refuses on its answer; slice 3 only feeds it.
- **Why this size:** one trigger, one outcome; est. 35 diff lines plus
  unit tests.
- **Locked checks:** 2 `CHECK` groups, no `REGRESSION` group.
  CHECK 1 (happy, AC-3): a story cited by two slices, both on main, both
  checks passed, is printed.
  CHECK 2 (unhappy and edge, AC-4, AC-5): a story whose check failed, one
  whose check has no result line, one already in the accepted folder and
  a slice that cites `none` are not printed; an indented `PASS` line and
  the near-miss positions `Slice 22 of demo` and `Slice 2 of demolition`
  do not count; with slice 2 off main nothing is printed; with no saved
  results nothing is printed and one line goes to standard error.
  LOCKED: acceptance/story-pairing-owed.sh
- **Flags added:** none
- **Risks scanned:** app-wide only
- **Budget touched:** none, because it reads the plans, one `git log`
  and one small file.
- **Watch in production:** none, because nothing runs it until slice 5.
- **Decisions:** "on main" is read from the `Position:` line of main's
  commit messages; not taken: asking GitHub per slice. This leans on two
  things: the squash message is the PR description (seen on main's three
  newest commits) and a build PR states `Position: Slice N of <feature>`
  (the reviewer's rule; no slice PR has merged here yet, so the line
  itself was not seen on main). A slice merged without that line is
  never counted, so its story is never listed: the failure is silence,
  not a wrong promotion.
- **Intermediate state:** the command works when a results file is put
  in place by hand; slice 3 fetches it. Intended; no flag.
- **Undo:** revert the commit.

## Slice 3
- **Slice brief:** specs/features/story-pairing/S-003.md
- **Story:** none (project tooling; no story file)
- **Statement:** The refresh command saves the latest merged review's results.
- **Criteria:** AC-6, AC-7
- **Risk class:** none
- **Depth:** SKIM; undo: easy, because reverting the commit removes one
  command and the saved file is a copy; spread: small, as slice 1; read:
  `.github/workflows/slice-review.yml` lines 357 to 361 (the results are
  uploaded as the artifact `locked-check-results`, file `results.txt`).
- **Threat model:** not an ACCESS slice. It reads this repository's own
  runs with the session's `gh` login and sends nothing.
- **Why here:** slice 4 runs it before it decides.
- **Why this size:** one trigger, one outcome; est. 25 diff lines plus
  unit tests.
- **Locked checks:** 2 `CHECK` groups, no `REGRESSION` group.
  CHECK 1 (happy, AC-6): with a stand-in `gh`, the saved results equal
  the fetched file, and the three calls name PR 12, its commit and run 777.
  CHECK 2 (unhappy and edge, AC-7): a fetched review that ran no locked
  check leaves the saved results and exits 0; a failing `gh` and one that
  sleeps 30 seconds each exit 3 within 8 seconds, one line on standard
  error, saved results unchanged.
  LOCKED: acceptance/story-pairing-refresh.sh
- **Flags added:** none
- **Risks scanned:** app-wide only
- **Budget touched:** session start, from slice 5 on: at most 5 seconds
  per call, three calls.
- **Watch in production:** none until slice 5; then the line `refresh`
  prints on standard error when a fetch fails.
- **Decisions:** the results are read from the run's artifact; not
  taken: the `slice-review` check's summary, which holds the reviewer's
  words and not one line per check. The artifact is kept 90 days (seen:
  made 2026-12-10, expires 2027-03-10); after that the fetch fails and
  the saved copy stays. Not checked: how long the download takes; the
  5-second limit and the saved copy make the plan not depend on it.
- **Intermediate state:** the command works by hand; nothing calls it.
  Intended; no flag.
- **Undo:** revert the commit; delete `story-results.txt` from the git
  folder.

## Slice 4
- **Slice brief:** specs/features/story-pairing/S-004.md
- **Story:** none (project tooling; no story file)
- **Statement:** The gate command refuses gh pr create while a promotion is owed.
- **Criteria:** AC-8, AC-9
- **Risk class:** none
- **Depth:** SKIM; undo: easy, because reverting the commit removes one
  command that nothing calls; spread: small, as slice 1; read:
  `.claude/hooks/block-merge.sh` lines 8 to 14 (how a Bash hook reads its
  JSON and refuses with exit code 2).
- **Threat model:** not an ACCESS slice.
- **Why here:** it needs slices 2 and 3; slice 5 wires it.
- **Why this size:** one trigger, one outcome; est. 15 diff lines plus
  unit tests.
- **Locked checks:** 2 `CHECK` groups, no `REGRESSION` group.
  CHECK 1 (happy, AC-8): `gh pr create --fill` and the same words with
  extra spaces after `cd x &&` are each refused with exit code 2 and a
  line naming `a01`.
  CHECK 2 (unhappy and edge, AC-9): `git status`, `gh pr view 3` and
  `gh pr created` pass in silence; `gh pr create` passes once the story
  is in the accepted folder.
  LOCKED: acceptance/story-pairing-gate.sh
- **Flags added:** none
- **Risks scanned:** app-wide only
- **Budget touched:** every Bash command, from slice 5 on: one JSON read
  unless the command opens a PR.
- **Watch in production:** none until slice 5; then a refused
  `gh pr create` with no promotion really owed.
- **Decisions:** the gate decides on the saved results when the refresh
  fails; not taken: refusing whenever the fetch fails, which would stop
  every PR while the network is down.
- **Intermediate state:** the command exists and nothing calls it.
  Intended; no flag.
- **Undo:** revert the commit.

## Slice 5
- **Slice brief:** specs/features/story-pairing/S-005.md
- **Story:** none (project tooling; no story file)
- **Statement:** Sessions run the refresh, owed and gate commands by hook.
- **Criteria:** AC-10, AC-11
- **Risk class:** SHARED (`.claude/**` in the risk map); the slice holds
  that one file and nothing else.
- **Depth:** WATCH; undo: easy, because reverting the commit restores
  the file; spread: wide, because every session in this repository loads
  it; read: `.claude/settings.json`, `.claude/hooks/block-merge.sh`,
  `.claude/hooks/model_gate.py`. No flag: the owner merges it and the
  first session after the merge is the small share.
- **Threat model:** not an ACCESS slice.
- **Why here:** last, because it only wires commands the first four
  slices make.
- **Why this size:** one trigger, one outcome; est. 15 diff lines.
- **Locked checks:** 1 `CHECK` group, 1 `REGRESSION` group.
  CHECK 1 (happy, AC-10): the two new entries are in the file.
  REGRESSION 1 (AC-11): the block-merge hook, the model gate on its
  four events, the allow rule and the attribution values are unchanged.
  It passes before the work. What it guards: this slice edits the one
  file that holds the merge guard's and the model gate's hook entries,
  so an edit that drops or rewrites one of them must fail the check.
  LOCKED: acceptance/story-pairing-hooks.sh
- **Flags added:** none
- **Risks scanned:** app-wide only
- **Budget touched:** session start (the entry's time limit is 20
  seconds) and every Bash command (one JSON read).
- **Watch in production:** the first session after the merge: it starts,
  shows the model gate's line as before, and a Bash command still runs.
  Undo command: revert the commit.
- **Decisions:** the entries go in `.claude/settings.json`; not taken: a
  second settings file, which sessions do not load. Not checked: the
  longest time a session-start hook may run. The existing entries set 10
  seconds themselves (`.claude/settings.json` lines 29 and 40), which is
  a setting, not a limit; one `gh` call from this machine took 0.5 to
  0.6 seconds. Not checked: whether a session-start hook's output is
  shown when its command exits non-zero; `owed` always exits 0 for that
  reason.
- **Intermediate state:** the feature is complete.
- **Undo:** revert the commit.
