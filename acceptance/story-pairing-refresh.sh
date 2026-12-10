#!/usr/bin/env bash
# Locked check for plans/story-pairing-plan.md, Slice 3.
# Run from the repository root: bash acceptance/story-pairing-refresh.sh
# It reads the code in the current folder. A stand-in `gh` answers from
# made-up files, so nothing is fetched from the network.
set -u
tool="$PWD/scripts/stories.py"
fails=0
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
[ -f "$tool" ] || { echo "FAIL: scripts/stories.py does not exist"; exit 1; }

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
fx="$tmp/fx"; mkdir -p "$tmp/bin"
git init -q -b main "$fx"
git -C "$fx" -c user.name=check -c user.email=check@example.invalid commit -q --allow-empty -m "feat: a made-up slice (#12)"
git -C "$fx" update-ref refs/remotes/origin/main HEAD
printf 'RUNTIME OK\n\nPASS acceptance/demo-one.sh\n\nFAIL acceptance/demo-two.sh\n' > "$tmp/ran.txt"
printf 'RUNTIME OK\n\nTEXT-ONLY PR: no code changed.\n' > "$tmp/text-only.txt"
cat > "$tmp/bin/gh" <<'EOF'
#!/bin/sh
echo "$*" >> "$GH_LOG"
[ "$GH_MODE" = fail ] && exit 1
[ "$GH_MODE" = slow ] && exec sleep 30
case "$1 $2" in
  "pr view") echo abc123 ;;
  "run list") echo 777 ;;
  "run download")
    while [ $# -gt 0 ]; do [ "$1" = -D ] && d="$2"; shift; done
    mkdir -p "$d" && cp "$GH_RESULTS" "$d/results.txt" ;;
  *) exit 1 ;;
esac
EOF
chmod +x "$tmp/bin/gh"

run() { # <mode> <results the stand-in serves>: sets rc, err, took
  rc=0; : > "$tmp/gh.log"; SECONDS=0
  (cd "$fx" && PATH="$tmp/bin:$PATH" GH_LOG="$tmp/gh.log" GH_MODE="$1" GH_RESULTS="$2" \
    STORY_RESULTS="$tmp/cache.txt" python3 "$tool" refresh) > "$tmp/out" 2> "$tmp/err" < /dev/null || rc=$?
  took=$SECONDS; err="$(cat "$tmp/err")"
}

# CHECK 1
# proves AC-6: the latest merged PR's locked-check results become the saved results
echo "old results" > "$tmp/cache.txt"
run ok "$tmp/ran.txt"
[ "$rc" = 0 ] || bad "AC-6: exit code $rc, wanted 0 ($err)"
cmp -s "$tmp/cache.txt" "$tmp/ran.txt" || bad "AC-6: the saved results are not the fetched ones"
grep -qE '^pr view 12( |$)' "$tmp/gh.log" || bad "AC-6: did not ask for PR 12, the number main's newest commit ends with"
grep -E '^run list ' "$tmp/gh.log" | grep -q abc123 || bad "AC-6: did not list the runs of that PR's last commit"
grep -qE '^run download 777 .*locked-check-results' "$tmp/gh.log" || bad "AC-6: did not download locked-check-results of run 777"

# CHECK 2
# proves AC-7: when the fetch fails, is slow, or ran no locked check, the saved results stay
keep="$(cat "$tmp/ran.txt")"
run ok "$tmp/text-only.txt"
[ "$rc" = 0 ] || bad "AC-7: a review that ran no locked check: exit code $rc, wanted 0"
[ "$(cat "$tmp/cache.txt")" = "$keep" ] || bad "AC-7: a review that ran no locked check replaced the saved results"
for mode in fail slow; do
  run "$mode" "$tmp/ran.txt"
  [ "$rc" = 3 ] || bad "AC-7: gh $mode: exit code $rc, wanted 3"
  [ "$(cat "$tmp/cache.txt")" = "$keep" ] || bad "AC-7: gh $mode: the saved results changed"
  [ "$(printf '%s\n' "$err" | grep -c .)" = 1 ] || bad "AC-7: gh $mode: standard error is not one line: '$err'"
  [ "$took" -le 8 ] || bad "AC-7: gh $mode: took $took seconds, wanted 8 at most"
done

[ "$fails" = 0 ] && echo "PASS: AC-6 and AC-7 hold"
[ "$fails" = 0 ]
