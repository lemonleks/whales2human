# A shared hunting patch alone improved 189 of 200 forecasts

1 January 2027 · @eugeneasib with OpenAI Codex · [#5551](https://github.com/DenisSergeevitch/whales2human/pull/5551)
· [Original plan](plan.md) · [Implementation notes](method.md) · [All scores](scores.txt)

[Field extension](field.md) · On Norwegian tags the gain changed sign without the 2005 block. Trawls and Azores echo marks did not permit a joint prey adjustment.

[One pair per deployment](pairs.md) · When each B minute has just
one partner, five of nine panels improve without depth and seven
with depth. All three choices left without 2005 lose under both readings.

**A positive gain in prediction did not establish a response in this simulation.**
With a common patch and no interaction, adding A's current attempt to B's
two most recent flags improved next-minute Brier loss in 189/200 evaluation
panels with full observations. Of those, 155 gained more than .001.
With independent patches the corresponding counts were 59 and zero.
Adding the actual current patch state to both forecasts reduced the common-patch
counts to 29 and zero. The state was simulated, with no error or missing values.

## What changes with the gaps?

The earlier [prey-layer control](../prey-layer-control/README.md) asked about
isolated scenes. Here the two hunters independently track a persistent,
partly hidden environmental state. A's activity can therefore tell us
something about B's next minute even with no interaction. In a separate
condition, B's event probability really does increase by 20 percentage points
between absent and present A at fixed patches. Both worlds use the same draws.
There are 32 training and 16 held records of 120 minutes in every panel.
All numbers below concern the shared patch, with only activity history
available to the forecast.

Each condition has its own cutoff, set to the 190th ordered gain in
200 calibration nulls. The next 200 repetitions each supply one null
and one planted trial. The planned operating point allows at most 20
false calls and requires at least 160 detections. No repetition was empty.

* **Full history.** The null median gain was .001841, the cutoff .003574.
  There were 6 false calls (3%, Wilson 95% interval 1.4–6.4%) and 200
  detections (100%, 98.1–100%).
* **60 missing minutes scattered independently for each hunter.**
  Training and testing require three consecutive B times and A at the
  middle minute. Only 114.4 held rows remained on average. Three false
  calls and 88 detections (44%, 37.3–50.9%). The rule failed.
* **One missing block of 60 minutes per hunter, independent starts.**
  575.9 held rows, two false calls and 179 detections (89.5%, 84.5–93.0%).
* **One common 60-minute block.** 882.3 held rows, six false calls and
  198 detections (99%, 96.4–99.7%). Even with a common 90-minute block
  the test detected 179/200. With 90 minutes scattered it detected just
  1/200 and used the unsplit forecast for 99.93% of planted held rows.

Across both patch arrangements, 13 coverage settings and two history sets,
39 of 52 conditions passed and 13 failed. All failures were insufficient
detection. The largest false-call count was 19. These conditions share
random numbers. The Wilson intervals in the output describe Monte Carlo
uncertainty conditional on the fitted cutoff, excluding variation from
fitting a new cutoff. For example, 160/200 just passed in the separate
patch, common 90-minute gap with no H, despite a 95% interval of 73.9–85.0%.

## Limits and replay

Calibration is granted the true null environment and missingness mechanism.
Real hunting attempts, prey and acoustic cues need not follow these laws.
A field test needs simultaneous prey measurements and an effort record for
both animals. No tag recordings, MAPS events, response labels, or external
random draws were used. This changes no conclusion about whales.

Codex implemented the plan, checked centering, reconstructed masks and
individual predictions independently at repetitions 0 and 200, and ran the
full calculation twice. [A second implementation](verify.py) rebuilt the
shared-patch case without H by direct history loops for full coverage and
all three 60-minute gaps, including all 400 repetitions. All four thresholds
and all eight evaluation counts agreed. Run here with Python 3.12.16 and
NumPy 2.3.5.

```sh
python -I run.py | diff -u scores.txt -
python -I verify.py
```

Expect no differences, followed by null/alternative counts 6/200, 3/88,
2/179 and 6/198 (each count is out of 200). In the output, H=1 includes
the current environmental state, apart means separate block starts, and
joint means a shared start. The verdict applies to the two consecutive
rows for a condition together.
