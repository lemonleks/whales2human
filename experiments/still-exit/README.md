# First sustained depth change after a listed coda

[Result](../../theories/failed/still-exit.md), [plan](plan.md),
[weight challenge](addition.md). Python 3.11+, NumPy and SciPy with
milp. From the repository root, with inputs outside the tree, run

~~~
python -I experiments/still-exit/exit_time.py DATA
python -I experiments/still-exit/check.py DATA
~~~

Use [the original pins](../still-listener-coda/plan.md#who-qualifies).
Place the retagged CSV in DATA/S19A and the ten prh10 MAT files
listed in the plan in DATA/S06. The Dominica Sperm Whale Project
collected the recordings. [Assayag, Gero, Paradise and Diamant,
S19A](../../SOURCES.md#s19a-retagged-deployment) reannotated codas
(2026, separate data terms unclear, local use). [Jacobs et al.,
S06](../../SOURCES.md#s06-depth-and-posture) supply pressure (2024
v2, CC BY 4.0). Credit @stanislavliepa for the [fixed decisions](../still-bouts/result.txt)
and @Anarh2404 for the [tempo comparison](../still-tempo/README.md).
Use the repository's [pressure repairs](../../tools/s06.py),
[attachment limits](../behaviour-labels/deployments.csv) and
[suspect rows](../s19a-rows/rows.csv). No manual choices.

[Output](result.txt) gives tag, CSV line, click count, first index
after the decision sample (301 if none), direction (+1 deeper)
and return inside two metres. Flip rows give lines and twice the
credit for travel, rate, ordered and reversed. Disjoint fields
give maximum count then twice the least and greatest net gains in
correct pairs against rate. The 38 decisions give 20 crossings,
70 informative comparisons and 12 disjoint pairs at most.

[Checks](check.txt) share the reader, forecasts and pressure paths.
A run counter checks sliding windows. Signed products check rankings.
A binary program with one constraint per call checks both limits of
the subset recursion. The blend sweep evaluates every pair directly
and separately accumulates changes in threshold order. Weight displays
are rounded. Scores use the exact rational values of the computed
binary64 endpoints. No gain over rate is attainable in this family.
