# Plan: repo-bootstrap

- **Brief:** specs/features/repo-bootstrap/brief.md (with its Shape)
- **Shared standards:** none needed; the feature has no screen and no service
- **Flags:** none

## Owed
- none (first slice of the feature)

## Slice 1
- **Slice brief:** specs/features/repo-bootstrap/S-001.md
- **Story:** w01 (proposed id; the owner has not confirmed it yet)
- **Statement:** The install command says whether the machine has the recorded runtime.
- **Criteria:** AC-1, AC-2
- **Risk class:** none
- **Depth:** SKIM; undo: easy, because reverting the commit removes one new
  file that nothing calls; spread: small, because no workflow, script or
  feature runs `scripts/install.sh` yet (the runtime record only names its
  path); read: the runtime record, `.github/scripts/runtime-check.sh` (it
  checks the `INSTALL` path's form and never runs it) and the review
  workflow's use of the record.
- **Threat model:** not an ACCESS slice.
- **Why here:** it is the first slice; every later feature's install steps
  go into this script.
- **Why this size:** one trigger, one outcome; est. 15 diff lines.
- **Locked checks:** 2 `CHECK` groups, no `REGRESSION` group.
  CHECK 1 (happy, AC-1): a patch release of the recorded version is
  accepted with exit code 0 and the `Install OK` line.
  CHECK 2 (unhappy and edge, AC-2): the minor version just below, the one
  just above, a version that only starts with the same digits, and no
  `python3` at all are each refused with exit code 1 and one line naming
  the recorded and the found version.
  The check puts a stub `python3` on the PATH, so its result does not
  depend on the machine it runs on.
  LOCKED: acceptance/repo-bootstrap-install.sh
- **Flags added:** none
- **Risks scanned:** app-wide only
- **Budget touched:** none, because the script reads one file and runs one
  command, on no hot path.
- **Watch in production:** none, because nothing runs the script in
  production until a deploy step calls it; that step's slice names the
  signal.
- **Decisions:** the wanted version is read from the runtime record; not
  taken: writing it in the script, which would make a second copy.
- **Intermediate state:** `scripts/install.sh` exists and checks the
  runtime; it installs nothing. Intended; no flag.
- **Undo:** revert the commit.
