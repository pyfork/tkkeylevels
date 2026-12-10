#!/usr/bin/env bash
# Locked check for plans/story-pairing-plan.md, Slice 2.
# Run from the repository root: bash acceptance/story-pairing-owed.sh
# It reads the code in the current folder and works on a made-up repository,
# plans, review results and story files in a temporary folder.
set -u
tool="$PWD/scripts/stories.py"
fails=0
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
[ -f "$tool" ] || { echo "FAIL: scripts/stories.py does not exist"; exit 1; }

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
fx="$tmp/fx"; mkdir -p "$tmp/open" "$tmp/done" "$fx/plans"
touch "$tmp/open/1-a01-first.md" "$tmp/open/2-a02-second.md" \
  "$tmp/done/3-a03-third.md" "$tmp/open/4-a04-fourth.md"
slice() { printf '## Slice %s\n- **Statement:** made up.\n- **Story:** %s\n- **Locked checks:** one group.\n  LOCKED: %s\n\n' "$@"; }
{ echo "# Plan: demo"; echo
  slice 1 a01 acceptance/demo-one.sh
  slice 2 "a01 (second half)" acceptance/demo-two.sh
  slice 3 a02 acceptance/demo-three.sh
  slice 4 "none (tooling)" acceptance/demo-four.sh; } > "$fx/plans/demo-plan.md"
{ echo "# Plan: other"; echo
  slice 1 a03 acceptance/other-one.sh
  slice 2 a04 acceptance/other-two.sh; } > "$fx/plans/other-plan.md"
cat > "$tmp/results.txt" <<'EOF'
RUNTIME OK

PASS acceptance/demo-one.sh
    PASS: made-up output

PASS acceptance/demo-two.sh

FAIL acceptance/demo-three.sh
    PASS acceptance/demo-three.sh

PASS acceptance/demo-four.sh

PASS acceptance/other-one.sh

=== FULL TEST SUITE (PR's own test config: advisory) ===
PASS: true
EOF
g() { git -C "$fx" -c user.name=check -c user.email=check@example.invalid "$@"; }
git init -q -b main "$fx"; g add -A
land() { g commit -q --allow-empty -m "$1" -m "$2"; }
land "plan" "no position line"
land "near misses (#1)" "Position:       Slice 22 of demo. Before: none.
Position:       Slice 2 of demolition. Before: none."
land "one (#2)" "Position:       Slice 1 of demo. Before: none."
land "three (#3)" "Position:       Slice 3 of demo. Before: Slice 2."
land "four (#4)" "Position:       Slice 4 of demo. Before: Slice 3."
land "other one (#5)" "Position:       Slice 1 of other. Before: none."
land "other two (#6)" "Position:       Slice 2 of other. Before: Slice 1."
land "two (#7)" "Position:       Slice 2 of demo. Before: Slice 1."

run() { # [NAME=value ...]: sets rc, out, err
  rc=0
  (cd "$fx" && env STORIES_ROOT="$tmp/open" STORIES_ACCEPTED="$tmp/done" STORY_RESULTS="$tmp/results.txt" "$@" \
    python3 "$tool" owed) > "$tmp/out" 2> "$tmp/err" < /dev/null || rc=$?
  out="$(cat "$tmp/out")"; err="$(cat "$tmp/err")"
}

# CHECK 1
# proves AC-3: a story whose slices are all on main with every locked check passed is owed
g update-ref refs/remotes/origin/main HEAD
run
[ "$rc" = 0 ] || bad "AC-3: exit code $rc, wanted 0"
printf '%s\n' "$out" | grep -qxF "a01 complete: promote it" || bad "AC-3: no line 'a01 complete: promote it' in '$out'"

# CHECK 2
# proves AC-4: a failed or unrun check, a slice not on main, or no results means not complete
# proves AC-5: a story already in the accepted folder is not owed
[ "$out" = "a01 complete: promote it" ] || bad "AC-4/AC-5: printed '$out', wanted only the a01 line (a02's check failed, a04's did not run, a03 is accepted)"
g update-ref refs/remotes/origin/main HEAD~1
run
[ "$rc" = 0 ] || bad "AC-4: slice 2 not on main: exit code $rc, wanted 0"
[ -z "$out" ] || bad "AC-4: slice 2 of demo is not on main, yet it printed '$out'"
g update-ref refs/remotes/origin/main HEAD
run STORY_RESULTS="$tmp/no-such-file.txt"
[ "$rc" = 0 ] || bad "AC-4: no results file: exit code $rc, wanted 0"
[ -z "$out" ] || bad "AC-4: no results file, yet it printed '$out'"
[ "$(printf '%s\n' "$err" | grep -c .)" = 1 ] || bad "AC-4: no results file: standard error is not one line: '$err'"
mv "$tmp/open/1-a01-first.md" "$tmp/done/"
run
[ -z "$out" ] || bad "AC-5: a01 is in the accepted folder, yet it printed '$out'"

[ "$fails" = 0 ] && echo "PASS: AC-3, AC-4 and AC-5 hold"
[ "$fails" = 0 ]
