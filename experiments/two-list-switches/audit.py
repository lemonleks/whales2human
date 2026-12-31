"""T-4005. Exploratory comparison after the simulation. Run using -I."""
import runpy
from pathlib import Path
import numpy as np

lib = runpy.run_path(str(Path(__file__).with_name("finite.py")))
generate, moments, invert, summary = (lib[k] for k in
                                      ("generate", "moments", "invert", "summary"))
rng = np.random.Generator(np.random.PCG64(3974))
for n in (500, 5000, 50000):
    y = generate(rng, n, .25, .50, .60)
stats = moments(y)
rows = np.array([[.25, .50, .25], [.50, .25, .25]])
oracle = invert(stats, rows)
print("row size | abstain (SE) hit (SE) median absolute error | hit loss (SE)")
print("   exact", summary(oracle, 2/3))
audit = np.random.Generator(np.random.PCG64(4005))
for size in (25, 100, 400, 1600):
    study = np.array([audit.multinomial(size, row, 1000).T/size for row in rows])
    estimate = invert(stats, study)
    estimate[study[1, 0] <= study[0, 0]] = np.nan
    loss = ((np.abs(oracle-2/3) <= .1).astype(int) - (np.abs(estimate-2/3) <= .1))
    print(f"{size:8}", summary(estimate, 2/3),
          f"{loss.mean():.4f}({loss.std(ddof=1)/np.sqrt(1000):.4f})")

print("symmetric label errors | population estimate (nan = infeasible)")
for eps in (.1, .25):
    assumed = (1-eps)*rows + eps*rows[::-1]
    population = (rows.mean(0), [-.2*.25*.25**2], None, None)
    print(eps, invert(population, assumed))
