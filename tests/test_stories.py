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


if __name__ == "__main__":
    unittest.main()
