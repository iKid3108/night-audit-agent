"""Deterministic audit checks. Truth never depends on the LLM.

Each check returns findings: {rule, file, line, severity, message}.
Rules: EVAL001 eval/exec, SEC001 hardcoded secret pattern, EXC001 bare except,
SQL001 string-built SQL, TODO001 leftover TODO/FIXME, CPLX001 long function,
DEP001 unpinned dependency, TEST001 module without a matching test file.
"""
import ast
import re
from pathlib import Path

SECRET_RE = re.compile(r"(?i)(api[_-]?key|password|secret|token)\s*=\s*['\"][^'\"]{8,}['\"]")
SQL_RE = re.compile(r"(?i)(select|insert|update|delete)\b.*(%s|\.format\(|f['\"]|\+\s*\w)")


def _finding(rule, path, line, severity, message):
    return {"rule": rule, "file": str(path), "line": line,
            "severity": severity, "message": message}


def audit_file(path: Path):
    findings = []
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        return [_finding("SYN001", path, exc.lineno or 0, "high", f"syntax error: {exc.msg}")]
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id in ("eval", "exec"):
            findings.append(_finding("EVAL001", path, node.lineno, "high",
                                     f"use of {node.func.id}() on dynamic input"))
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(_finding("EXC001", path, node.lineno, "medium",
                                     "bare except swallows all errors"))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            span = (node.end_lineno or node.lineno) - node.lineno
            if span > 50:
                findings.append(_finding("CPLX001", path, node.lineno, "low",
                                         f"function {node.name} is {span} lines"))
    for i, line in enumerate(text.splitlines(), 1):
        if SECRET_RE.search(line):
            findings.append(_finding("SEC001", path, i, "high", "hardcoded secret pattern"))
        if SQL_RE.search(line):
            findings.append(_finding("SQL001", path, i, "high", "string-built SQL query"))
        if "TODO" in line or "FIXME" in line:
            findings.append(_finding("TODO001", path, i, "low", "leftover TODO/FIXME"))
    return findings


def audit_requirements(path: Path):
    findings = []
    if not path.exists():
        return findings
    for i, line in enumerate(path.read_text().splitlines(), 1):
        line = line.strip()
        if line and not line.startswith("#") and "==" not in line:
            findings.append(_finding("DEP001", path, i, "medium",
                                     f"unpinned dependency: {line}"))
    return findings


def audit_tree(root: Path, test_root: Path):
    findings = []
    for py in sorted(root.rglob("*.py")):
        findings.extend(audit_file(py))
        if py.name != "__init__.py":
            expected = test_root / f"test_{py.stem}.py"
            if not expected.exists():
                findings.append(_finding("TEST001", py, 0, "medium",
                                         f"no test file {expected.name}"))
    findings.extend(audit_requirements(root.parent / "requirements.txt"))
    return findings


def score(findings):
    weights = {"high": 10, "medium": 4, "low": 1}
    return sum(weights.get(f["severity"], 1) for f in findings)
