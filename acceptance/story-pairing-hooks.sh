#!/usr/bin/env bash
# Locked check for plans/story-pairing-plan.md, Slice 5.
# Run from the repository root: bash acceptance/story-pairing-hooks.sh
# It reads .claude/settings.json in the current folder and runs no hook.
set -u
python3 - <<'EOF'
import json, re, sys
fails = []
try:
    s = json.load(open(".claude/settings.json"))
except Exception as e:
    print(f"FAIL: .claude/settings.json cannot be read: {e}"); sys.exit(1)
hooks = s.get("hooks", {})
def commands(event, matcher=None):
    return [h.get("command", "") for group in hooks.get(event, [])
            if matcher is None or group.get("matcher") == matcher
            for h in group.get("hooks", [])]
def has(cmds, pattern):
    return any(re.search(pattern, c) for c in cmds)
tool = r'scripts/stories\.py"?\s+'

# CHECK 1
# proves AC-10: session start refreshes then lists owed promotions; Bash commands pass the gate
start = commands("SessionStart")
if not has(start, tool + "refresh"): fails.append("AC-10: no SessionStart command runs 'scripts/stories.py refresh'")
if not has(start, tool + "owed"): fails.append("AC-10: no SessionStart command runs 'scripts/stories.py owed'")
if not has(commands("PreToolUse", "Bash"), tool + "gate"): fails.append("AC-10: no PreToolUse command with matcher Bash runs 'scripts/stories.py gate'")

# REGRESSION 1
# guards AC-11: every entry that was there before is still there (passes before the work)
if not has(commands("PreToolUse", "Bash"), r"hooks/block-merge\.sh"): fails.append("AC-11: the block-merge hook is gone from PreToolUse, matcher Bash")
for event in ("UserPromptSubmit", "SessionStart", "PreModelSwitch", "PostModelSwitch"):
    if not has(commands(event), r"hooks/model_gate\.py"): fails.append(f"AC-11: the model gate is gone from {event}")
if s.get("permissions", {}).get("allow") != ["Bash(gh pr merge * --auto --squash)"]: fails.append("AC-11: permissions.allow changed")
if s.get("attribution") != {"commit": "", "pr": ""}: fails.append("AC-11: attribution changed")

for f in fails: print("FAIL: " + f)
if not fails: print("PASS: AC-10 and AC-11 hold")
sys.exit(1 if fails else 0)
EOF
