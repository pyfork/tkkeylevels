import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import stories


class FindTest(unittest.TestCase):
    def test_whole_id_part_only(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("1-a01-x.md", "2-a011-y.md", "3-ba01-z.md"):
                (Path(d) / n).touch()
            import os
            os.environ["STORIES_ROOT"] = os.environ["STORIES_ACCEPTED"] = d
            self.assertEqual(stories.find("a01"), 0)
            self.assertEqual(stories.find("a09"), 1)

    def test_owed_without_results_is_silent_ok(self):
        import os
        with tempfile.TemporaryDirectory() as d:
            os.environ["STORIES_ROOT"] = os.environ["STORIES_ACCEPTED"] = d
            os.environ["STORY_RESULTS"] = str(Path(d) / "none.txt")
            self.assertEqual(stories.owed(), 0)

    def test_refresh_fails_closed_outside_a_repo(self):
        import os
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                self.assertEqual(stories.refresh(), 3)
            finally:
                os.chdir(old)

    def test_gate_ignores_other_commands_and_bad_input(self):
        import io
        from unittest import mock
        for text in ('{"tool_input":{"command":"git status"}}', '{"tool_input":{"command":"gh pr created"}}', "not json"):
            with mock.patch("sys.stdin", io.StringIO(text)):
                self.assertEqual(stories.gate(), 0)


if __name__ == "__main__":
    unittest.main()
