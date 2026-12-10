#!/usr/bin/env bash
# Locked check for plans/story-pairing-plan.md, Slice 4.
# Run from the repository root: bash acceptance/story-pairing-gate.sh
# It reads the code in the current folder and works on a made-up repository
# in a temporary folder. A stand-in `gh` always fails, so nothing is fetched.
set -u
tool="$PWD/scripts/stories.py"
fails=0
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
[ -f "$tool" ] || { echo "FAIL: scripts/stories.py does not exist"; exit 1; }

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
fx="$tmp/fx"; mkdir -p "$tmp/open" "$tmp/done" "$tmp/bin" "$fx/plans"
touch "$tmp/open/1-a01-first.md"
printf '# Plan: demo\n\n## Slice 1\n- **Story:** a01\n  LOCKED: acceptance/demo-one.sh\n' > "$fx/plans/demo-plan.md"
printf 'RUNTIME OK\n\nPASS acceptance/demo-one.sh\n' > "$tmp/results.txt"
git init -q -b main "$fx"; git -C "$fx" add -A
git -C "$fx" -c user.name=check -c user.email=check@example.invalid commit -q -m "one (#2)" -m "Position:       Slice 1 of demo. Before: none."
git -C "$fx" update-ref refs/remotes/origin/main HEAD
printf '#!/bin/sh\nexit 1\n' > "$tmp/bin/gh"; chmod +x "$tmp/bin/gh"

run() { # <the Bash command the hook is told about>: sets rc, out, err
  rc=0
  printf '{"tool_name":"Bash","tool_input":{"command":"%s"}}' "$1" > "$tmp/in.json"
  (cd "$fx" && PATH="$tmp/bin:$PATH" STORIES_ROOT="$tmp/open" STORIES_ACCEPTED="$tmp/done" \
    STORY_RESULTS="$tmp/results.txt" python3 "$tool" gate) > "$tmp/out" 2> "$tmp/err" < "$tmp/in.json" || rc=$?
  out="$(cat "$tmp/out")"; err="$(cat "$tmp/err")"
}

# CHECK 1
# proves AC-8: opening a PR is refused, by story id, while a promotion is owed
for cmd in "gh pr create --fill" "cd x && gh  pr   create -t y"; do
  run "$cmd"
  [ "$rc" = 2 ] || bad "AC-8: '$cmd' gave exit code $rc, wanted 2"
  printf '%s' "$err" | grep -qw a01 || bad "AC-8: '$cmd': standard error does not name a01: '$err'"
  printf '%s' "$err" | grep -qi promot || bad "AC-8: '$cmd': standard error does not say a promotion is owed: '$err'"
done

# CHECK 2
# proves AC-9: any other command, or no promotion owed, passes in silence
for cmd in "git status" "gh pr view 3" "gh pr created"; do
  run "$cmd"
  [ "$rc" = 0 ] || bad "AC-9: '$cmd' gave exit code $rc, wanted 0"
  [ -z "$out$err" ] || bad "AC-9: '$cmd' printed '$out$err'"
done
mv "$tmp/open/1-a01-first.md" "$tmp/done/"
run "gh pr create --fill"
[ "$rc" = 0 ] || bad "AC-9: nothing owed, yet 'gh pr create' gave exit code $rc"

[ "$fails" = 0 ] && echo "PASS: AC-8 and AC-9 hold"
[ "$fails" = 0 ]
