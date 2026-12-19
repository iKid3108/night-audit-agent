import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sample_app.calculator import evaluate, safe_divide, total


class TestCalculator(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([1, 2, 3]), 6)

    def test_safe_divide(self):
        self.assertEqual(safe_divide(6, 2), 3)
        self.assertIsNone(safe_divide(1, 0))

    def test_evaluate(self):
        self.assertEqual(evaluate("2 + 3 * 4"), 14)
        with self.assertRaises(ValueError):
            evaluate("__import__('os')")


if __name__ == "__main__":
    unittest.main()
