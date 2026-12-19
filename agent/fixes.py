"""Deterministic template fixes the agent proposes as a PR.
Each fix is a pure text transform, verified by re-running the audit."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SAFE_EVALUATE = '''"""Sample app the Night Audit Agent watches."""

import ast
import operator

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv}


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    raise ValueError("unsupported expression")


def evaluate(expression):
    """Safe arithmetic evaluator (replaces eval)."""
    return _eval_node(ast.parse(expression, mode="eval"))


def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None


def total(values):
    result = 0
    for v in values:
        result += v
    return result
'''

TEST_REPORT = '''import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sample_app.report import render


class TestRender(unittest.TestCase):
    def test_render(self):
        self.assertEqual(render("T", ["a"]), "# T\\n- a")


if __name__ == "__main__":
    unittest.main()
'''

TEST_CALCULATOR = '''import sys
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
'''


def apply_fixes():
    (ROOT / "sample_app/calculator.py").write_text(SAFE_EVALUATE)
    (ROOT / "tests/test_report.py").write_text(TEST_REPORT)
    (ROOT / "tests/test_calculator.py").write_text(TEST_CALCULATOR)
    (ROOT / "requirements.txt").write_text("requests==2.32.3\n")
    return ["EVAL001 safe parser", "EXC001 specific except", "TODO001 removed",
            "TEST001 test_report added", "DEP001 requests pinned"]


if __name__ == "__main__":
    print("\n".join(apply_fixes()))
