#!/usr/bin/env bash
# Locked check for plans/story-pairing-plan.md, Slice 1.
# Run from the repository root: bash acceptance/story-pairing-find.sh
# It reads the code in the current folder and works on made-up story files
# in a temporary folder, never on the project's own stories.
set -u
tool="$PWD/scripts/stories.py"
fails=0
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
[ -f "$tool" ] || { echo "FAIL: scripts/stories.py does not exist"; exit 1; }

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/open/archive" "$tmp/done/archive" "$tmp/repo" "$tmp/bare"
touch "$tmp/open/1-a01-first-thing.md" "$tmp/open/archive/1-a01-old-wording.md" \
  "$tmp/done/2-a02-second-thing.md" "$tmp/done/archive/5-a03-dropped.md" \
  "$tmp/open/3-a011-near-miss.md" "$tmp/open/4-ba01-near-miss.md"
git init -q -b main "$tmp/repo"; git init -q -b main "$tmp/bare"
git -C "$tmp/repo" config stories.root "$tmp/open"
git -C "$tmp/repo" config stories.accepted "$tmp/done"

run() { # <folder to run in> <id> [NAME=value ...]: sets rc, out, err
  local dir="$1" id="$2"; shift 2
  rc=0
  (cd "$dir" && env -u STORIES_ROOT -u STORIES_ACCEPTED "$@" python3 "$tool" find "$id") \
    > "$tmp/out" 2> "$tmp/err" < /dev/null || rc=$?
  out="$(sort "$tmp/out")"; err="$(cat "$tmp/err")"
}
same() { # <label> <wanted lines>
  [ "$rc" = 0 ] || bad "$1: exit code $rc, wanted 0"
  [ "$out" = "$2" ] || bad "$1: printed '$out', wanted '$2'"
}

# CHECK 1
# proves AC-1: every file of the story is found, archive/ included
want_a01="$(printf '%s\n' "$tmp/open/1-a01-first-thing.md" "$tmp/open/archive/1-a01-old-wording.md" | sort)"
run "$tmp/repo" a01
same "AC-1: a01, folders from git config" "$want_a01"
run "$tmp/bare" a01 STORIES_ROOT="$tmp/open" STORIES_ACCEPTED="$tmp/done"
same "AC-1: a01, folders from the environment" "$want_a01"
run "$tmp/repo" a02
same "AC-1: a02, in the accepted folder" "$tmp/done/2-a02-second-thing.md"
run "$tmp/repo" a03
same "AC-1: a03, only in archive/" "$tmp/done/archive/5-a03-dropped.md"

# CHECK 2
# proves AC-2: an id with no file, or folders not set, is said in one line
run "$tmp/repo" a09
[ "$rc" = 1 ] || bad "AC-2: a09 gave exit code $rc, wanted 1"
[ -z "$out" ] || bad "AC-2: a09 printed '$out' on standard output"
[ "$(printf '%s\n' "$err" | grep -c .)" = 1 ] || bad "AC-2: a09: standard error is not one line: '$err'"
printf '%s' "$err" | grep -qw a09 || bad "AC-2: a09: standard error does not name the id: '$err'"
run "$tmp/bare" a01
[ "$rc" = 2 ] || bad "AC-2: folders not set gave exit code $rc, wanted 2"
[ "$(printf '%s\n' "$err" | grep -c .)" = 1 ] || bad "AC-2: folders not set: standard error is not one line: '$err'"
printf '%s' "$err" | grep -qF stories.root || bad "AC-2: folders not set: standard error does not name stories.root: '$err'"

[ "$fails" = 0 ] && echo "PASS: AC-1 and AC-2 hold"
[ "$fails" = 0 ]
