"""Regression checks for T-5318. Only the saved summary and local source are needed."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def helper(filename, name):
    module = ast.parse((ROOT / filename).read_text(encoding="utf8"))
    node, = [n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == name]
    scope = {}
    exec(compile(ast.Module([node], []), filename, "exec"), scope)
    return scope[name]


def check():
    classify = helper("rematch.py", "classify")
    assert classify(1, [0]*4, 0, 0) == "FAIL"
    assert classify(0, [0]*4, 0, 0) == "INCONCLUSIVE"
    assert classify(1, [0]*3, 0, 0) == "INCONCLUSIVE"
    assert classify(1, [1]*4, 1, 1) == "PASS"
    assert classify(1, [1]*4, 1, 0) == "INCONCLUSIVE"
    panel_rows = helper("repeat.py", "panel_rows")
    text = (ROOT / "results.txt").read_text(encoding="utf8")
    for panel, size in [("new", 73), ("known", 69)]:
        rows = panel_rows(text, panel)
        assert len(rows) == size
        line = next(iter(rows.values()))
        token = "\n" + line + "\n"
        missing = text.replace(token, "\n")
        assert set(panel_rows(missing, panel)) != set(rows)
        duplicate = text.replace(token, token + line + "\n")
        try:
            panel_rows(duplicate, panel)
        except AssertionError:
            pass
        else:
            raise AssertionError("duplicate encounter accepted")
        print(panel, size, "missing and duplicate detected")


if __name__ == "__main__":
    check()
