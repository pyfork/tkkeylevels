# Builder-Fable5.2-agent, 2026-12-07
import json
import os
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True  # no __pycache__ beside the hook: every file here is a tracked guard file
sys.path.insert(0, os.path.dirname(__file__))
import model_gate as g

HERE = os.path.dirname(os.path.abspath(__file__))
GATE_FILE = os.path.join(HERE, "..", "README-model-gate.md")
TABLE = {"assess": ("sonnet", "medium"), "design": ("opus", "medium"), "plan": ("fable", "low"), "build": ("sonnet", "high")}


def prompt(text, model=None, effort=None, **kw):
    return dict({"hook_event_name": "UserPromptSubmit", "prompt": text, "model": model, "effort": effort, "session_id": "t"}, **kw)


def run(event, saved=None, env=None):
    out, new = g.decide(event, TABLE, env or {}, saved or {})
    return (out["hookSpecificOutput"]["additionalContext"] if out else None), new


class Compare(unittest.TestCase):
    def test_every_state_pass_and_stop(self):
        # (state, model, effort, expected)
        # Model must equal the row's (higher stops too); effort is a minimum (higher passes).
        cases = [
            ("assess", "claude-sonnet-5-5", "medium", "PASS"), ("assess", "claude-haiku-5-5", "high", "STOP"),
            ("assess", "claude-sonnet-5-5", "low", "STOP"), ("assess", "claude-fable-5-2", "max", "STOP"),
            ("assess", "claude-sonnet-5-5", "max", "PASS"), ("assess", "claude-opus-5-5", "medium", "STOP"),
            ("design", "claude-opus-5-5", "medium", "PASS"), ("design", "claude-sonnet-5-5", "max", "STOP"),
            ("design", "claude-fable-5-2", "medium", "STOP"), ("design", "claude-opus-5-5", "low", "STOP"),
            ("design", "claude-opus-5-5", "xhigh", "PASS"),
            ("plan", "claude-fable-5-2", "low", "PASS"), ("plan", "claude-opus-5-5", "max", "STOP"),
            ("plan", "claude-haiku-5-5", "high", "STOP"), ("plan", "claude-mythos-5-2", "low", "STOP"),
            ("plan", "claude-fable-5-2", "max", "PASS"),
            ("build", "claude-sonnet-5-5", "high", "PASS"), ("build", "claude-sonnet-5-5", "medium", "STOP"),
            ("build", "claude-fable-5-2", "low", "STOP"), ("build", "claude-fable-5-2", "max", "STOP"),
            ("build", "claude-opus-5-5", "xhigh", "STOP"), ("build", "claude-sonnet-5-5", "xhigh", "PASS"),
            ("build", "claude-haiku-5-5", "max", "STOP"),
        ]
        for state, model, effort, want in cases:
            with self.subTest(state=state, model=model, effort=effort):
                self.assertEqual(g.verdict(state, TABLE[state], model, effort), want)

    def test_unknown_asks(self):
        for model, effort in [(None, "high"), ("claude-sonnet-5-5", None), ("claude-sonnet-5-5", "turbo"), ("gpt-9", "high"), (None, None)]:
            with self.subTest(model=model, effort=effort):
                self.assertEqual(g.verdict("build", TABLE["build"], model, effort), "ASK")

    def test_higher_model_stops_in_the_hook(self):
        ctx, _ = run(prompt("build: x", "claude-fable-5-2", "max"))
        self.assertIn("GATE STOP", ctx)

    def test_table_comes_from_the_gate_file(self):
        with open(GATE_FILE) as f:
            self.assertEqual(g.read_table(f.read()), TABLE)

    def test_broken_table_is_none(self):
        self.assertIsNone(g.read_table("| assess | Sonnet | medium |\n"))


class Hook(unittest.TestCase):
    def test_no_state_word_is_untouched(self):
        for text in ["what is left?", "builder: x", "please build: this", "plan something"]:
            with self.subTest(text=text):
                self.assertIsNone(run(prompt(text, "claude-haiku-5-5", "low"))[0])

    def test_state_word_forms(self):
        for text in ["build: x", "  Build : x", "ASSESS:y"]:
            self.assertIsNotNone(run(prompt(text, "claude-haiku-5-5", "low"))[0], text)

    def test_stop_offers_exact_row_session_and_both_choices(self):
        ctx, saved = run(prompt("build: add x", "claude-fable-5-2", "low"))
        self.assertIn("GATE STOP", ctx)
        self.assertIn("claude-sonnet-5-5 at effort high", ctx)  # exactly the row's model and effort
        self.assertNotIn("claude-fable-5-2 at effort", ctx)
        self.assertIn("runs on Sonnet at high or above", ctx)
        self.assertIn("> 1 proceed", ctx)
        self.assertIn("> 2 do it here", ctx)
        self.assertEqual(saved["pending"], "build")

    def test_pass_gives_the_pass_line(self):
        ctx, saved = run(prompt("build: add x", "claude-sonnet-5-5", "high"))
        self.assertIn("GATE PASS", ctx)
        self.assertNotIn("pending", saved)

    def test_model_from_session_start_when_the_prompt_lacks_it(self):
        _, saved = g.decide({"hook_event_name": "SessionStart", "model": "claude-haiku-5-5"}, TABLE, {}, {})
        ctx, _ = run(prompt("plan: x", None, None), saved, {"CLAUDE_EFFORT": "low"})
        self.assertIn("GATE STOP", ctx)

    def test_model_switch_updates_the_model(self):
        _, saved = g.decide({"hook_event_name": "SessionStart", "model": "claude-haiku-5-5"}, TABLE, {}, {})
        _, saved = g.decide({"hook_event_name": "PostModelSwitch", "to_model": "claude-fable-5-2"}, TABLE, {}, saved)
        ctx, _ = run(prompt("plan: x", None, None), saved, {"CLAUDE_EFFORT": "low"})
        self.assertIn("GATE PASS", ctx)

    def test_effort_from_env_when_the_prompt_lacks_it(self):
        ctx, _ = run(prompt("build: x", "claude-sonnet-5-5", None), env={"CLAUDE_EFFORT": "medium"})
        self.assertIn("GATE STOP", ctx)

    def test_effort_as_an_object_with_a_level(self):
        ctx, _ = run(prompt("build: x", "claude-fable-5-2", {"level": "low"}))
        self.assertIn("GATE STOP", ctx)
        self.assertIn("at low:", ctx)
        self.assertNotIn("{", ctx.split("`")[1])  # the gate line shows a plain word, not the object
        ctx, _ = run(prompt("build: x", "claude-sonnet-5-5", {"level": "high"}))
        self.assertIn("GATE PASS", ctx)

    def test_unknown_effort_does_not_pass(self):
        ctx, _ = run(prompt("build: x", "claude-sonnet-5-5", None))
        self.assertIn("GATE UNKNOWN", ctx)
        self.assertNotIn("GATE PASS", ctx)

    def test_override_once_then_no_second_stop(self):
        _, saved = run(prompt("build: x", "claude-fable-5-2", "low"))
        ctx, saved = run(prompt("2", "claude-fable-5-2", "low"), saved)
        self.assertIn("GATE OVERRIDDEN", ctx)
        ctx, saved = run(prompt("build: next thing", "claude-fable-5-2", "low"), saved)
        self.assertIn("do not stop again", ctx)
        # another state still gates
        ctx, _ = run(prompt("design: y", "claude-sonnet-5-5", "medium"), saved)
        self.assertIn("GATE STOP", ctx)

    def test_two_without_a_pending_stop_is_not_an_override(self):
        self.assertIsNone(run(prompt("2", "claude-fable-5-2", "low"))[0])

    def test_one_is_not_an_override(self):
        _, saved = run(prompt("build: x", "claude-fable-5-2", "low"))
        ctx, saved = run(prompt("1", "claude-fable-5-2", "low"), saved)
        self.assertIsNone(ctx)
        self.assertEqual(saved["pending"], "build")

    def test_unreadable_table_says_so_and_does_not_pass_silently(self):
        out, _ = g.decide(prompt("build: x", "claude-sonnet-5-5", "high"), None, {}, {})
        self.assertIn("GATE UNREADABLE", out["hookSpecificOutput"]["additionalContext"])


class Process(unittest.TestCase):
    """The real script, over stdin, with the real gate file."""

    def go(self, event, env=None):
        p = subprocess.run([sys.executable, os.path.join(HERE, "model_gate.py")], input=json.dumps(event), capture_output=True, text=True,
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=os.path.join(HERE, "..", ".."), **(env or {})))
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout) if p.stdout.strip() else None

    def test_stop_json_shape(self):
        out = self.go(prompt("build: x", "claude-fable-5-2", "low", session_id="proc-test-1"))
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "UserPromptSubmit")
        self.assertIn("GATE STOP", out["hookSpecificOutput"]["additionalContext"])

    def test_garbage_input_never_blocks(self):
        p = subprocess.run([sys.executable, os.path.join(HERE, "model_gate.py")], input="not json", capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
