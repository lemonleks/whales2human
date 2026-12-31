"""Looked up after the score, decides nothing: false clicks of the other kinds at the control's loose cut, and at each network's own two cuts.  python -P after.py"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import read_mixed as M
V={(a,s):M.load(f"array_{a}{s}") for a in("control","mixed","second") for s in(1,2)}
for a in("mixed","second"):
    for k in("orca","sonar","shrimp"):r=M.ratio(V,a,k);print(f"{a} {k}: {r[0]:.2f} times the control ({r[1]:.2f} to {r[2]:.2f}), {r[3]} against {r[4]}")
for (a,s),v in V.items():print(a,s,{w:{k:round(float(x),2) for k,x in M.R.false(v["D"],v[g]).items()} for w,g in(("own loose cut","gl"),("own strict cut","gs")) if g in v})
