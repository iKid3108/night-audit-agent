"""Sample app the Night Audit Agent watches."""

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
