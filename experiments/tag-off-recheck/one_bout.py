"""What does the second program's cell 'moves more' after another whale's coda rest on: single stretches of codas, or the caller's depth?

    [MEND=1] PYTHONPATH=experiments/tag-off-recheck/cut python one_bout.py S06 clall.txt retag.csv

Runs experiments/listener-map/recount.py with one change at a time: the listener's rows of one stretch left out, or the forecast without
the caller's own depth and movement, or without only its being above 10 m. Made after @sergey-nechaev found the cell."""
import contextlib
import io
import re
import sys
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] / "listener-map" / "recount.py").read_text()
LINE = "            use &= ~np.isnan(own).any(1)\n"
CALLER = "D = np.c_[zb / 500, np.nan_to_num(v), zb < 10, (zb >= 10) & (up <= 12) & (np.nan_to_num(v) > .3), zb >= 200]"
assert SOURCE.count(LINE) == SOURCE.count(CALLER) == 1
# listener, seconds on the clock of the date
STRETCH = {"nothing left out": None, "061c, 7,900 to 8,300 s": ("061c", 7900, 8300), "061c, 13,700 to 14,000 s": ("061c", 13700, 14000),
           "061c, 15,500 to 17,600 s": ("061c", 15500, 17600), "061c, 18,900 to 19,200 s": ("061c", 18900, 19200),
           "091a and 091b, 8,000 to 8,300 s": ("091", 8000, 8300), "091a, 30,000 to 30,600 s": ("091a", 30000, 30600)}

RUNS = {k: (v, CALLER) for k, v in STRETCH.items()}
RUNS["forecast without the caller's depth"] = None, "D = np.zeros((n, 1))"
RUNS["forecast without 'caller above 10 m'"] = None, CALLER.replace("zb < 10, ", "")

for name, (s, caller) in RUNS.items():
    drop = LINE if s is None else LINE + f"            use &= ~(a.startswith({s[0]!r}) & (ga >= {s[1]}) & (ga <= {s[2]}))\n"
    space, out = {"__name__": "part"}, io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(SOURCE.replace(LINE, drop).replace(CALLER, caller), "recount.py", "exec"), space)
        space["main"](*sys.argv[1:4])
    text = out.getvalue()
    cell = re.search(r"moves more: .*other coda ([^;\n]*)", text)[1]
    print(f"{name}: {cell}; {re.search(r'largest.*', text)[0]}", flush=True)
