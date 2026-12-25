"""Runs three older programs unchanged but for the kind: calls of five clicks under 0.55 s become a kind of their own.

Usage: python3 -I experiments/setting-dive/split_rerun.py PROGRAM.py its arguments        PROGRAM: joint_switch.py, call_memory.py or memory-or-dive/score.py
Each of the three checks the SHA-256 of its table itself (hashlib.sha256) and refuses another file."""
import pathlib
import runpy
import sys

here = pathlib.Path(__file__).parents[1]
program = here / sys.argv[1]
text = program.read_text(encoding="utf-8")
sys.path[:0] = [str(here), str(program.parent)]


def quick(gaps, name):
    return f"{name}q" if len(gaps) == 4 and sum(gaps) < .55 else name


if "from agreement_scale import" in text:
    import agreement_scale as home
    old = home.kind
    home.kind = lambda gaps, rule="plan": quick(gaps, old(gaps, rule))
    sys.argv = sys.argv[1:]
    runpy.run_path(str(program), run_name="__main__")
else:
    main = '\nif __name__ == "__main__":'
    assert text.count(main) == 1 and text.count("\ndef kind(") == 1
    text = text.replace(main, '''
_kind = kind


def kind(g):
    name = _kind(g)
    return f"{name}q" if len(g) == 4 and sum(g) < .55 else name

''' + main)
    sys.argv = sys.argv[1:]
    exec(compile(text, str(program), "exec"), {"__name__": "__main__", "__file__": str(program)})
