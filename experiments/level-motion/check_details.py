"""Synthetic regression checks for the optional T02 report. No archive needed."""
import ast
from collections import Counter, namedtuple
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from statistics import mean


def load_reporting():
    source = Path(__file__).with_name("score.py")
    module = ast.parse(source.read_text(encoding="utf-8"))
    functions = {"fmt", "errors", "gain", "omissions", "report_details"}
    module.body = [node for node in module.body
                   if isinstance(node, ast.FunctionDef) and node.name in functions]
    scope = {"Counter": Counter, "mean": mean, "NAMES": range(10)}
    exec(compile(module, str(source), "exec"), scope)
    return scope["report_details"]


Case = namedtuple("Case", "scene name j i h change prior base target take predictions")


def sample(scene, index, target, take=True):
    return Case(scene, "Ali", index, index, index, 0, 1, 1, target, take, [1]*9)


def check():
    report = load_reporting()

    def show(cases):
        with redirect_stdout(StringIO()) as stream:
            report(cases)
        return stream.getvalue()

    rows = [sample(3, 1, 1), sample(3, 2, 1), sample(3, 3, 101, False), sample(8, 1, 5)]
    out = show(rows)
    # Two zero errors and one error of four average to two with equal scene weights.
    assert "spaced equal scenes " + "2.000000 "*9 + "-" in out
    assert "3 Ali 3 3 3 0" in out
    assert out.count("empty after omission 8") == 2
    assert "unavailable: empty scene" in show(rows[:-1])
    assert "spaced equal scenes " + " ".join(["2.000000"]*10) in show(rows + [sample(8, 2, 5)])
    print("Spaced scene checks passed")


if __name__ == "__main__":
    check()
