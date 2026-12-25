"""After the fact: does the verdict of T-1560 (no more likeness within 5 s than in the episode) hold with quick calls of five clicks as a kind of their own?

Usage: python3 -I experiments/setting-dive/reply_check.py sperm-whale-dialogues.csv        Uses agreement_scale.py."""
import importlib.util
import pathlib
import sys

spec = importlib.util.spec_from_file_location("scale", pathlib.Path(__file__).parents[1] / "agreement_scale.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
rows = A.load(sys.argv[1])
lay = A.Layout(rows)
main = [r["gaps"] for r in rows if r["kind"] == "5LLss"]
print(f"{len(rows)} calls; named 5LLss {len(main)}, of these under 0.55 s {sum(sum(g) < .55 for g in main)}")
for name, cut in (("as in T-1560", 0), ("quick calls of five apart, under 0.55 s", .55), ("under 0.50 s", .5), ("under 0.65 s", .65)):
    k = [r["kind"] + ("q" if len(r["gaps"]) == 4 and sum(r["gaps"]) < cut else "") for r in rows]
    v = lay.score(k)
    m, o = A.summary(v)
    w = lay.switches(k)
    g = w[:, 0] - w[:, 1]
    s = o["moment over episode"]
    print(f"{name}: moment {m[0]:.3f} episode {m[1]:.3f} day {m[2]:.3f} other days {m[3]:.3f}; moment over episode {s[0]:+.3f} [{s[1]:+.3f}, {s[2]:+.3f}] {s[3]}/{len(v)} dates; share {o['share'][0]:.2f} [{o['share'][1]:.2f}, {o['share'][2]:.2f}] {A.verdict(o)}; switching {g.mean():+.3f}, p {A.flip_p(g):.2f}, {w[:, 2].sum():.0f} calls")
