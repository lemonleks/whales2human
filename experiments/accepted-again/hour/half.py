"""After the score, no vote: how sure is "at least half of the published gain is left"?  python half.py (repository root not needed)"""
import numpy as np
import again
tables = {n: again.load(n) for n in again.SUMS}
for m in ("course", "depth", "pace"):
    sides = [again.Side(tables[n], m) for n in ("development", "test")]
    r = again.steps(*sides, *(tables[n][m][s.rows][:, None] for n, s in zip(("development", "test"), sides)))
    week = np.unique(np.asarray(sides[1].t["week"])[sides[1].scored], return_inverse=True)[1]; n = week.max() + 1
    w = np.random.default_rng(1).multinomial(n, np.full(n, 1 / n), size=10000)
    g = {k: 1 - (w @ np.bincount(week, r[k]["error"][:, 0], n)) / (w @ np.bincount(week, r[k]["square"][:, 0], n)) for k in ("G0", "G2")}
    share = again.gain(r["G2"]["error"], r["G2"]["square"])[0] / again.gain(r["G0"]["error"], r["G0"]["square"])[0]
    lost = np.percentile(g["G0"] - g["G2"], [2.5, 97.5]) * 100
    print(f"{m}: {share:.0%} of the gain is left; at least half in {(g['G2'] >= g['G0'] / 2).mean():.0%} of redraws of weeks; lost {lost[0]:+.1f} to {lost[1]:+.1f} points")

print("\nHow much can the hour of the day take out? c = mean of other days at the same hour, a = 1 takes all of it out")
for m in ("course", "depth", "pace"):
    dev, test = (again.Side(tables[n], m) for n in ("development", "test"))
    d1, t1 = (s.centred(tables[n][m][s.rows][:, None]) for n, s in zip(("development", "test"), (dev, test)))
    cd, ct = dev.C @ d1, test.C @ t1; has = test.has_extra
    d2, t2 = d1 - cd, t1 - ct; w = again.weight(dev.P @ d2, d2[dev.scored]); y = t2[test.scored]
    g = again.gain((y - w * (test.P @ t2)) ** 2, y ** 2)[0]
    r = again.steps(dev, test, *(tables[n][m][s.rows][:, None] for n, s in zip(("development", "test"), (dev, test))))
    whole = again.gain(r["G0"]["error"], r["G0"]["square"])[0]
    print(f"{m}: c against value, correlation {np.corrcoef(ct[has, 0], t1[has, 0])[0, 1]:+.2f}; fitted a {r['a'][0]:+.2f}; "
          f"with a = 1 the gain is {g:.1%}, {g / whole:.0%} of the published; {(~has[test.scored]).mean():.0%} of scored whales have no c")
