# Replay the wearer timing screen

[Result](../../theories/current/slow-plot.md), [plan](plan.md),
[secondary checks specified after scoring](addition.md).
@TeaOwl with Codex. Use Python 3.11+, NumPy, SciPy and PyMuPDF
from the repository root. Keep all inputs outside this checkout.

* In DIR save the author PDF as slow.pdf. Use the pinned
  [S378O](../../SOURCES.md#s378o-male-slow-clicks) by Oliveira,
  Wahlberg, Johnson, Miller and Madsen (2013) with the Norwegian
  field team, Fig. 2 b-d on p. 3138. Copyright retained.
* In DIR put spermwhale_sonar_state_series.csv from Isojunno et al.
  (2016), [S23](../../SOURCES.md#s23-norway-sonar-states), Dryad
  10.5061/dryad.241m4, CC0. Use the trio's minute depths.
* Pass the path to experiment_clean.RData from Burslem, Miller and
  Isojunno with the 3S field and acoustic audit teams,
  [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
  OSF g698z v1, CC BY 4.0. Use the 2005 trio's marks and depths.

~~~
python -I experiments/slow-plot/plot.py DIR experiment_clean.RData
python -I experiments/slow-plot/check.py DIR experiment_clean.RData
~~~

[slow_clock](../slow_clock.py) and [audit](../slow-depth-controls/audit.py)
verify SHA-256 before extraction. Retain the former's manual axes,
upper fifth plus five rows above zero, red excess over both other
channels above 60 and the latter's matched graph. Test every red
column. Use one-based chronological slow-start ranks per tag.
The 199c reference sequences 14-28, 50-65 and 75-82 come from
[the attribution audit](../click-imprint/attribution.md).
No interactive steps or visual re-selection.

Compare [output](output.txt) with [checks](check.txt). Clock errors
in metres run from -1800 through zero to +1800 s. Screen rows give
pixels, added seconds, starts passing and anchors passing where used.
The 1730 s shifts apply only to 199c. Panel tuples give comparison
count and excess bounds. Expect (6, 0, 2) unshifted. Codex compared
two pixel tests, assignment by subsets versus linear assignment and
interval intersection versus an endpoint sweep counting each rank
once. Both offset methods retain all 39 only in one interval and
exclude 8, 9 and 83 jointly with those anchors. The second script
also checks full-height color thresholds and nearest minute depths.
These implementations share inputs and eligibility rules.
