"""Insert export statements after the pinned fit, before nested tuning."""

from pathlib import Path

src = Path("followup.py").read_text()
# The parent explains one S19 logit with pandas. The exports only use
# the predictions, so omit that diagnostic just as extra.sh does.
start = 'if version == "S19":\n\n    import pandas as pd'
end = '\nx = np.array([v["x"] for v in r])'
assert src.count(start) == 1
left, right = src.split(start)
src = left + end + right.split(end, 1)[1]
assert "import pandas" not in src
marker = 'print(version, "episode", g[ep], 2 ** plus[ep])'
assert src.count(marker) == 1
export = r"""
for combo in [False, True]:
    suffix = "combo" if combo else "metro"
    with open(version+"-"+suffix+".csv","w") as stream:
        writer=csv.writer(stream, lineterminator="\n")
        cols=["combo_vs_M1","combo_vs_metro"] if combo else ["real_vs_metro"]
        writer.writerow(["subset","date","N","real_vs_M1","metro_vs_M1",*cols,"low","high"])
        for label,mask in [("all",d>=0),("omit",~ep)]:
            for j,date in enumerate(dates+["total"]):
                m=mask if date=="total" else mask&(d==j)
                extra=[(plus-b)[m].mean()] if combo else []
                writer.writerow([label,date,m.sum(),(c-b)[m].mean(),(h-b)[m].mean(),*extra,*ci((g if combo else c-h)[m],d[m])])
with open(version+"-pred.csv","w") as stream:
    writer=csv.writer(stream,lineterminator="\n")
    writer.writerow(["date","tag","A","B","t","y","p_metro","p_combo","bits"])
    for i,v in enumerate(r):
        writer.writerow([dates[d[i]],v["tag"],v["A"],v["B"],v["t"],v["y"],2**h[i],2**plus[i],g[i]])
"""
Path("export.py").write_text(src.split(marker)[0] + export)
