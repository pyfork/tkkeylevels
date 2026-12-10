#!/usr/bin/env python3
# Builder-Fable5.2-agent, 2026-12-07
"""Model gate: computes the verdict the written rule asks for, so the agent does not judge its own model.

UserPromptSubmit hook. A prompt that starts with `assess:`, `design:`, `plan:` or `build:` names a state.
The state's model and minimum effort are read from the table in .claude/README-model-gate.md. The verdict is computed
here and injected for the agent as context; the prompt itself always goes through (the agent must see it to
make the session offer). A prompt with no state word is left untouched.

SessionStart and PreModelSwitch/PostModelSwitch events only record the model, because UserPromptSubmit
may not carry it. The owner's reply `2` (or "do it here") after a STOP records an override for that state,
so the stop happens once per state per session, never forever.
"""
import json
import os
import re
import sys
import tempfile

STATES = ("assess", "design", "plan", "build")
MODELS = ("haiku", "sonnet", "opus", "fable")
EFFORTS = ("low", "medium", "high", "xhigh", "max")
# shortcut: pinned ids stand in for "latest of each"; the check compares family only, bump these when a model ships.
LATEST = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5", "fable": "claude-fable-5-2"}


def family(model):
    m = (model or "").lower()
    if "mythos" in m:
        return "mythos"  # shares Fable's weights but is not Fable: no row names it, so it stops everywhere
    for f in MODELS:
        if f in m:
            return f
    return None


def effort_of(value):
    if isinstance(value, dict):  # the docs summary showed an object with `level`; accept both shapes
        value = value.get("level")
    v = (value if isinstance(value, str) else "").strip().lower()
    return v if v in EFFORTS else None


def read_table(text):
    """The gate table in README-model-gate.md: `| assess | Sonnet (latest) | medium |` rows."""
    table = {}
    for line in text.splitlines():
        cells = [c.strip().lower() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[0] in STATES:
            fam = family(cells[1])
            eff = effort_of(cells[2])
            if fam and eff:
                table[cells[0]] = (fam, eff)
    return table if len(table) == len(STATES) else None


def verdict(state, row, model, effort):
    """PASS, STOP (below the row), or ASK (model or effort unknown)."""
    need_model, need_effort = row
    have_model, have_effort = family(model), effort_of(effort)
    if have_model is None or have_effort is None:
        return "ASK"
    # the model must BE the row's model (a higher one stops too); effort is a minimum
    ok = have_model == need_model and EFFORTS.index(have_effort) >= EFFORTS.index(need_effort)
    return "PASS" if ok else "STOP"


def state_of(prompt):
    m = re.match(r"\s*(assess|design|plan|build)\s*:", prompt or "", re.I)
    return m.group(1).lower() if m else None


def is_override(prompt):
    p = (prompt or "").strip().lower()
    return p == "2" or bool(re.match(r"2\b", p)) or "do it here" in p


def gate_line(state, row, model, effort, label):
    need_model, need_effort = row
    return f"Gate: {state} runs on {need_model.capitalize()} at {need_effort} or above; I am {model or 'unknown'} at {effort or 'unknown'}: {label}"


def stop_text(state, row, model, effort):
    need_model, need_effort = row
    return (
        f"GATE {'STOP' if effort_of(effort) and family(model) else 'UNKNOWN'} (computed by the hook; do not recompute). "
        f"Write this as the first line of your reply: `{gate_line(state, row, model, effort, 'STOP')}`. "
        f"Do none of the task: no draft, no outline, no reading of the story or code. "
        f"Offer a new session on exactly {LATEST[need_model]} at effort {need_effort}, never above the row: "
        f"a sibling (fork) if the work leans on this conversation, a fresh one otherwise. "
        f"A sibling inherits this session's model and effort, so set both on it to the row before it does any work "
        f"(start_session, then set_session_model and set_session_effort; the app asks the owner to approve a raise). "
        f"End with these two lines, each as its own blockquote line:\n"
        f"> 1 proceed (start the session on {LATEST[need_model]} at {need_effort})\n"
        f"> 2 do it here (stay on {model or 'this model'} at {effort or 'this effort'})"
    )


def ask_text(state, row, model, effort):
    need_model, need_effort = row
    return (
        f"GATE UNKNOWN (computed by the hook): {state} needs {need_model.capitalize()} at {need_effort}, but the hook could not read "
        f"{'the model' if not family(model) else 'the effort'} (model={model or 'unknown'}, effort={effort or 'unknown'}). "
        f"Write as the first line of your reply: `{gate_line(state, row, model, effort, 'STOP')}`. Read your settings "
        f"(get_session with self) to fill the gap; if you still cannot, do none of the task and ask the owner to confirm, "
        f"ending with:\n> 1 proceed (start a session on {LATEST[need_model]} at {need_effort})\n> 2 do it here (stay on this model and effort)"
    )


def state_file(session_id):
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", session_id or "nosession")
    return os.path.join(tempfile.gettempdir(), f"model-gate-{safe}.json")


def load(session_id):
    try:
        with open(state_file(session_id)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save(session_id, data):
    try:
        with open(state_file(session_id), "w") as f:
            json.dump(data, f)
    except OSError:
        pass  # the gate still works; it only forgets the model and the overrides


def context(text):
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}


def decide(event, table, env, saved):
    """Returns (output JSON or None, new saved state). No I/O, so the test can call it."""
    name = event.get("hook_event_name", "")
    saved = dict(saved)
    new_model = event.get("model") or event.get("to_model")
    if name in ("SessionStart", "PostModelSwitch", "PreModelSwitch") and new_model:
        saved["model"] = new_model
        return None, saved
    if name != "UserPromptSubmit":
        return None, saved
    prompt = event.get("prompt", "")
    state = state_of(prompt)
    model = event.get("model") or saved.get("model")
    raw_effort = event.get("effort") or env.get("CLAUDE_EFFORT")
    effort = effort_of(raw_effort) or (raw_effort if isinstance(raw_effort, str) else None)  # a plain string for the gate line
    if saved.get("pending") and is_override(prompt):
        pend = saved.pop("pending")
        saved.setdefault("overridden", []).append(pend)
        return context(
            f"GATE OVERRIDDEN by the owner's own reply: {pend} goes ahead on {model or 'this model'} at {effort or 'this effort'}. "
            f"Write `Gate: overridden by the owner ({pend} on {model or 'unknown'} at {effort or 'unknown'})` as the first line and do the work."
        ), saved
    if state is None:
        return None, saved
    if table is None:
        return context("GATE UNREADABLE: the table in .claude/README-model-gate.md could not be parsed, so the hook did not check. Read the table and apply the gate rule by hand."), saved
    row = table[state]
    if state in saved.get("overridden", []):
        return context(f"GATE: {state} was overridden by the owner earlier in this session; do not stop again. Write `Gate: overridden by the owner ({state} on {model or 'unknown'} at {effort or 'unknown'})` first."), saved
    v = verdict(state, row, model, effort)
    if v == "PASS":
        saved.pop("pending", None)
        return context(f"GATE PASS (computed by the hook). Write `{gate_line(state, row, model, effort, 'PASS')}` as the first line of your reply, then do the task."), saved
    saved["pending"] = state
    return context(stop_text(state, row, model, effort) if v == "STOP" else ask_text(state, row, model, effort)), saved


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0  # not our input: never block the owner over a hook fault
    root = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or os.getcwd()
    try:
        with open(os.path.join(root, ".claude", "README-model-gate.md")) as f:
            table = read_table(f.read())
    except OSError:
        table = None
    sid = event.get("session_id")
    out, saved = decide(event, table, os.environ, load(sid))
    save(sid, saved)
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
