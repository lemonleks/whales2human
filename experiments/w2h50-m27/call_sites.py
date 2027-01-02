"""Inspect the actual pinned rehearsal without running it. No external input is assumed."""
import ast
import hashlib
from pathlib import Path


def main():
    pilot = Path(__file__).resolve().parents[1] / "inputs/public/tools/blinded_pilot.py"
    source = pilot.read_bytes()
    if hashlib.sha256(source).hexdigest() != "3e66166c57813a056d8b15f846b2b410738710c4f7b14db736d34de4eb2ca96a":
        raise ValueError("wrong pilot revision")
    tree = ast.parse(source)
    rehearsal, = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "pilot"]
    helper, = [f for f in rehearsal.body if isinstance(f, ast.FunctionDef) and f.name == "setup_failure"]
    keys = [k.arg for k in helper.args.kwonlyargs]
    assert keys == ["no_scoring", "no_access"]
    assert helper.args.kw_defaults == [None, None]  # AST markers for required keywords
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == helper.name]
    calls = [c for c in ast.walk(rehearsal) if isinstance(c, ast.Call) and c.func in uses]
    assert len(uses) == len(calls) == 2  # no other direct references or aliases
    actual = []
    for call in sorted(calls, key=lambda x: x.lineno):
        assert len(call.args) == 2 and [k.arg for k in call.keywords] == keys
        assert all(isinstance(k.value, ast.Constant) and type(k.value.value) is bool
                   for k in call.keywords)
        pair = tuple(k.value.value for k in call.keywords)
        actual.append((call.lineno, ast.literal_eval(call.args[0]), *pair))
        assert bool(all(pair)) == all(flag is True for flag in pair)
    assert actual == [(90, "Q7", True, True), (107, "Y2", True, False)]
    print(*actual, sep="\n")


if __name__ == "__main__":
    main()
