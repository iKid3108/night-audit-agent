"""Sample app the Night Audit Agent watches. Intentionally imperfect at
the start of the run so the agent has real findings to fix via PR."""


def evaluate(expression):
    # TODO: replace eval with a safe parser
    return eval(expression)


def safe_divide(a, b):
    try:
        return a / b
    except:
        return None


def total(values):
    result = 0
    for v in values:
        result += v
    return result
