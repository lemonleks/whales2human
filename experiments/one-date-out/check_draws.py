"""Are six even cuts enough? For the two slowdown pages only, by a reviewing agent (T-2824). The cuts are the study's own (less.py, same names
and seeds, only more of them). The score of the pages is the reviewer's own code (check.py).

  python3 -I check_draws.py INPUTS 500
"""
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import less  # noqa: E402

inputs, many = Path(sys.argv[1]), int(sys.argv[2])
s01, s19 = (less.read((inputs / f).read_bytes())[1] for f in (less.S01, less.S19))
codas = less.join(s01, s19)
for name, views, place, positive in (("S01, discoveries/closing", [check.view(r, r["REC"][:6]) for r in s01], 3, False),
                                     ("S19A, discoveries/closing-retagged", [check.view(r, r["Tag"]) for r in s19], 4, True)):
    yes, sizes = [], []
    for k in range(1, many + 1):
        gone = {c[place] for c in less.pick(codas, f"even-061-{k}")}
        x = check.closing([v for j, v in enumerate(views) if v and j not in gone], positive)
        yes.append(check.says(x))
        sizes.append(x[1])
    p = sum(yes) / many
    print(f"{name}: even cuts as large as 2 March that keep the yes: {sum(yes[:6])} of the first 6, {sum(yes[:26])} of the first 26, {sum(yes)} of {many} = {p:.0%}. "
          f"'Rests' needs 5 of 6 = 83%. Middle number of matched forecasts {sorted(sizes)[many // 2]} (30 needed)")
    print(f"  a finding with this share gets 5 or 6 yes of 6 by luck in {sum(comb(6, i) * p ** i * (1 - p) ** (6 - i) for i in (5, 6)):.0%} of tries")
