# When better history leaves less for a fast opening to predict

**The planned rule failed to separate the two explanations reliably.**
On eight artificial days with a 30 percentage point risk difference and
exact prior activity, it passed in **115/400** trials with a direct effect
and **10/400** with shared activity alone. We required at least 320 and at
most 20. The second requirement held. The first failed even with a large
effect. No field data were tested.

[Plan](plan.md) · [F05](../../theories/failed/fast-listener.md) ·
[T01](../../theories/current/dive-intention.md) · [Earlier simulation](../listener-sensitivity.md)

## Why the hidden comparison cannot decide

At the fifth click we ask if the wearer will be at least 3 m deeper
20 seconds later. Each synthetic day has a baseline risk b. F denotes
a fast opening and H denotes a binary activity already present before it.
In the direct model the risk is b + dF. In the shared model it is
b + d(H − .1)/.8. In both, the probability of H is .9 for fast and
.1 for slow. Thus averaging over H in the shared model gives exactly
b + dF too. The two worlds share the same simulated openings, outcomes
and seven irrelevant history variables. They give identical decisions
when H is hidden. That equality is a construction check.

For example, at b=.08 and d=.30, the shared model has movement risks
.0425 and .4175 in the two activity states regardless of tempo.
Averaging these risks yields .08 for slow and .38 for fast, exactly
like the direct model. Sampling H conditional on Y in the code couples
the two simulated datasets. The same joint distribution can be generated
by drawing the state vector first, then the day's fixed-count tempo
vector conditional on those states, then movements. A forecast only
receives the pre-call state or proxy. A field study could never infer
this input from later movement.

## Eight days, 74 windows, 18 fast

Each cell gives passes over all 400 trials with 95% Wilson intervals
in percent. Columns are paired. The final column counts trials in
which only the direct or only the shared model passed.

| Added risk | Prior activity | Direct | Shared | Direct only / shared only |
| --- | --- | --- | --- | --- |
| 0 | All three readings separately | 0 (0–0.95%) | 0 (0–0.95%) | 0 / 0 |
| .10 | Hidden | 25 (4.27–9.06%) | 25 (4.27–9.06%) | 0 / 0 |
| .10 | 20% flipped | 24 (4.06–8.77%) | 19 (3.06–7.30%) | 5 / 0 |
| .10 | Exact | 11 (1.54–4.86%) | 3 (0.26–2.18%) | 8 / 0 |
| .30 | Hidden | 233 (53.36–62.98%) | 233 (53.36–62.98%) | 0 / 0 |
| .30 | 20% flipped | 204 (46.11–55.87%) | 155 (34.10–43.61%) | 56 / 7 |
| .30 | Exact | 115 (24.53–33.37%) | 10 (1.36–4.54%) | 105 / 0 |

At zero, .10 and .30 respectively, 14, 3 and 0 trials lacked support.
On four days at .30 with exact state, 53 direct and 17 shared passed
with 19 unsupported. Removing the largest day (13 windows) left 45 and
20 passes with 65 unsupported. No numerical failures. [All counts](results.csv)
use mode 0 for hidden, 1 for noisy and 2 for exact. These intervals
measure Monte Carlo uncertainty within the scenarios. Shared activity
can genuinely improve prediction through tempo if measured poorly.
Calling that a direct effect would be an attribution error.

## Why the .01 threshold matters

For a randomly selected window with day known, the ideal reduction in
mean squared probability error is the average conditional variance of
the risk explained by F after observing history. In the direct model
that is d² times the remaining variance of F. The following calculations
average the four day types equally. The verifier sums the joint cells
and checks a separate conditional-variance formula.

| Activity | Direct .10 | Shared .10 | Direct .30 | Shared .30 |
| --- | ---: | ---: | ---: | ---: |
| Hidden | .0016954 | .0016954 | .0152582 | .0152582 |
| 20% flipped | .0013799 | .0009543 | .0124195 | .0085888 |
| Exact | .0007359 | 0 | .0066232 | 0 |

**Additional bound derived after simulation.** Even changing the fast
fraction cannot lift the ideal exact-state direct gain to .01 here.
Predict F by .1 when H=0 and .9 when H=1. For either true F the expected
squared error is .9 × .1² + .1 × .9² = .09. The best prediction given H
can only reduce that error. So the direct gain is at most .09 × .30²
= **.0081** for any fast fraction under this state relationship.
This bounds the population comparison of optimal predictors. A fitted
model on a small sample can exceed it through sampling variation or a
poor baseline. Improving history makes less new information available
from tempo even when the direct effect remains fixed.

## Scope and next test

[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) and
[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) underlie the
published F05 window counts. We used only those counts from March 2,
19, 26 and 31 2015. The second cycle represents hypothetical new days.
No repeated recordings, simulated tags or independent whale evidence
enter this calculation. No change to #5601 or the discovery table.

This tests a forecast conditional on eligibility. It does not calibrate
sensor loss, prior motion dynamics, clocks, repeated individuals or
selection. Unlike [#4801](../../theories/current/one-outcome-rhythm.md),
the two tempos can occur within each prior state. Before considering a
field study, test a fixed within-state risk contrast on synthetic paired
days with measured state error and enough examples of both tempos in each
state. Keep the original .01 rule visible. Do not select a lower threshold
on these draws.

## Reproduce from the repository root

Tested with Apple Clang 17 and Python 3.13.1. No external packages or
recordings. The simulator stops at the 50th rotation tie or exceedance
since the add-one tail must then exceed .05. Ridge on centered raw
columns uses a penalty of five times each training variance, equivalent
to fitting standardized columns. The independent Python fit standardizes
explicitly and solves with a separate intercept.

```sh
cd experiments/f05-state
clang++ -std=c++17 -O3 simulate.cpp -o simulate
./simulate > replay.csv
diff -u results.csv replay.csv
./simulate trace | python3 -I verify.py
```

Expect no differences and first-fit Brier scores .0883927216161175
and .0787083846122796 followed by population gains and intervals.
