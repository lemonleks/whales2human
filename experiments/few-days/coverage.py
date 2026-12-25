"""How often does a 95% band from n redrawn days hold the truth, as usually made and moved outward? Made-up days, no whale data. Half a minute."""
import numpy as np
from scipy.stats import norm, t as student

rng, WORLDS, DRAWS = np.random.default_rng(20261225), 4000, 1000
kinds = {"normal": lambda s: rng.normal(size=s), "lopsided (exponential)": lambda s: rng.exponential(size=s) - 1,
         "uneven (one day in five spreads 4 times as wide)": lambda s: rng.normal(size=s) * np.where(rng.random(s) < .2, 4, 1)}
print("95% band holds the truth in % of 4,000 worlds, usual / moved outward; t interval")
for name, make in kinds.items():
    print(name)
    for n in (4, 5, 6, 7, 9, 12, 15, 20, 30):
        x = make((WORLDS, n))
        b = np.sort(np.stack([w[rng.integers(n, size=(DRAWS, n))].mean(1) for w in x]), 1)
        out = []
        for p in (.025, float(norm.cdf((n / (n - 1)) ** .5 * student.ppf(.025, n - 1)))):
            lo, hi = np.quantile(b, (p, 1 - p), axis=1)
            out.append(100 * ((lo <= 0) & (hi >= 0)).mean())
        h = student.ppf(.975, n - 1) * x.std(1, ddof=1) / n ** .5
        print(f"  n {n:2d}: {out[0]:.1f} / {out[1]:.1f}; {100 * (abs(x.mean(1)) <= h).mean():.1f}; the ends move to the {100 * p:.3f}% point")

# after review: days of which a few are far larger than the rest. The t interval alone, 40,000 worlds
rng = np.random.default_rng(1)
print("a few days far larger than the rest (lognormal, spread 1), t interval")
for n in (5, 9, 14, 20, 50):
    x = np.exp(rng.standard_normal((40000, n)))
    h = student.ppf(.975, n - 1) * x.std(1, ddof=1) / n ** .5
    print(f"  n {n:2d}: {100 * (abs(x.mean(1) - np.exp(.5)) <= h).mean():.1f}")
