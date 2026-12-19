import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sample_app.report import render


class TestRender(unittest.TestCase):
    def test_render(self):
        self.assertEqual(render("T", ["a"]), "# T\n- a")


if __name__ == "__main__":
    unittest.main()
