#!/usr/bin/env bash
# Locked check for plans/repo-bootstrap-plan.md, Slice 1.
# Run from the repository root: bash acceptance/repo-bootstrap-install.sh
# It reads the code in the current folder, never the folder this file is in.
set -u
script=scripts/install.sh
record=.github/guard-data/runtime.txt
fails=0
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }

[ -f "$script" ] || { echo "FAIL: $script does not exist"; exit 1; }
want="$(sed -n 's/^RUNTIME=python //p' "$record")"
[ -n "$want" ] || { echo "FAIL: no 'RUNTIME=python <version>' line in $record"; exit 1; }
major="${want%.*}"; minor="${want#*.}"

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
# Only these programs are on the PATH, so "no python3" is a real case
mkdir "$tmp/bin"
for p in bash sed awk grep cut tr cat head; do ln -s "$(command -v "$p")" "$tmp/bin/$p"; done

run() { # <found version, or none>: sets rc, out, err
  rm -rf "$tmp/py"; mkdir "$tmp/py"
  if [ "$1" != none ]; then
    printf '#!/bin/sh\n[ "$1" = --version ] && echo "Python %s"\n' "$1" > "$tmp/py/python3"
    chmod +x "$tmp/py/python3"
  fi
  rc=0
  PATH="$tmp/py:$tmp/bin" "$tmp/bin/bash" "$script" > "$tmp/out" 2> "$tmp/err" < /dev/null || rc=$?
  out="$(cat "$tmp/out")"; err="$(cat "$tmp/err")"
}

# CHECK 1
# proves AC-1: a patch release of the recorded version is accepted
run "$want.4"
[ "$rc" = 0 ] || bad "AC-1: python $want.4 gave exit code $rc, wanted 0"
[ "$out" = "Install OK: python $want.4" ] || bad "AC-1: standard output was '$out', wanted 'Install OK: python $want.4'"

# CHECK 2
# proves AC-2: any other version, or no python3, is refused by name
for found in "$major.$((minor - 1)).9" "$major.$((minor + 1)).0" "${want}0.1" none; do
  run "$found"
  [ "$rc" = 1 ] || bad "AC-2: python $found gave exit code $rc, wanted 1"
  [ "$(printf '%s\n' "$err" | grep -c .)" = 1 ] || bad "AC-2: python $found: standard error is not one line: '$err'"
  printf '%s' "$err" | grep -qw -- "$want" || bad "AC-2: python $found: standard error does not name the recorded version $want: '$err'"
  printf '%s' "$err" | grep -qw -- "$found" || bad "AC-2: python $found: standard error does not name the found version: '$err'"
  case "$out$err" in *"Install OK"*) bad "AC-2: python $found: printed 'Install OK'" ;; esac
done

[ "$fails" = 0 ] && echo "PASS: AC-1 and AC-2 hold for recorded python $want"
[ "$fails" = 0 ]
