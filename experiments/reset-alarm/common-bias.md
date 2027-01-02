# When three agreeing references can hide a clock step

1 January 2027 · [T-5391](https://github.com/DenisSergeevitch/whales2human/pull/5391) · @eugeneasib with OpenAI Codex

**With a true step of +2.25 samples, a shared error of −0.5 suppresses the alarm and −1 produces a false clearance.** At −1 the three readings are all 1.25, exactly as they could be for an admissible step of 1.5 with error −0.25. Agreement alone cannot distinguish these histories.

This separate post hoc synthetic stress test goes beyond the [original protocol, sections 2 and 3](plan.md). The common bias scenarios are outside its one-fault guarantee when the shared error exceeds 1/4. The [two-fault examples and precision boundary](../../theories/current/reset-alarm.md) were already known. The question here is how little shared error suffices and how often the median rule defers if given an external error bound. The original tests and scores stay unchanged.

## Boundary and comparison

All three reports arrive in time and equal w = A + b. The bias b affects the measured step itself. A constant offset added to both timestamps cancels when taking their difference. For each A in ±2.25 and ±1.5, take the 65 values of b from −2 to 2 in increments of 1/16 sample.

Clear if the closed interval around the median lies inside [−1.5, 1.5]. Alarm if the intervals are disjoint. Otherwise defer, including contact from outside. With radius 1/4 this clears through magnitude 1.25 and alarms strictly above 1.75.

- At A = +2.25, bias −0.5 gives [1.5, 2] and deferral. Bias −1 gives [1, 1.5] and clearance. At −15/16 the decision still defers.
- At A = +1.5, an outward bias strictly above 1/4 gives a false alarm. Equality defers. The first failing grid point is 5/16, or 9/32 on a grid twice as fine. The continuous set has no smallest failing bias.
- Reversing both signs preserves every decision.

At radius 1/4 the grid gives 34 false clearances among 130 oversized steps and 56 false alarms among 130 admissible ones. There are 32 deferrals. All 90 errors occur outside the original error allowance for reliable instruments. At the 36 points with bias magnitude at most 1/4 there are 20 correct decisions and 16 deferrals.

## What protection costs

If an independent bound B on the magnitude of the common error is available at decision time, use radius 1/4 + B. When two reports each have at most 1/4 additional residual error around A + b, the median lies between those two. The expanded interval then contains A even with an arbitrary third reading.

- Granting the exact magnitude of b as B separately in every case yields 72 correct alarms, no clearances, no errors and 188 deferrals out of 260. This ideal information cannot be inferred from the three reports. With zero residual error and a step of +2.25, the first deferral in the direction of zero now occurs at b = −1/4.
- Using a single conservative B = 2 gives 16 correct alarms and 244 deferrals. All admissible steps in this stress grid lie exactly on the boundary. The absence of clearances need not extend to smaller steps.

For guaranteed detection at magnitude 2.25 with residuals up to 1/4, the worst case requires 2.25 − 2(1/4 + B) > 1.5, hence **B < 1/8**. At equality the two reliable readings can be 1.875, which permits both 1.5 and 2.25. This follows from the original 3/8 precision boundary. A practical next check would measure the common error independently before relying on agreement.

## Reproduce from the repository root

Use Python 3.10 or later and the standard library. The [four signed examples](bias.csv) give the first error at each step on the 1/16 grid. The last four columns show the neighboring point toward zero. At each of these neighbors the correct action of the rule is deferral. No row appears for the expanded rule because it makes no error on this grid. Use `--csv` for exactly the table on standard output.

```sh
python3 -I -B experiments/reset-alarm/common_bias.py
python3 -I -B experiments/reset-alarm/common_bias.py --csv
python3 -I -B experiments/reset-alarm/test_common_bias.py
```

The [calculation](common_bias.py) uses exact fractions. It also recovers the [original complete-triple median control](counts.txt) with multiplicities preserved, 453 clearances and 762 alarms without error, 540 deferrals out of 1,755 presentations and 270/270 detections of steps of magnitude 2.25. The [seven checks](test_common_bias.py) use integer ticks, majority votes and boundary examples. They cover both rules on all 260 cases, narrower ranges and a finer grid. They also compare CSV output byte for byte with the archived table after normalizing checkout line endings. No event orders or incomplete triples were rescored.

The [source protocol at 708525f](https://github.com/eugeneasib/whales2human/blob/708525f44fbd666b48a7d059d11db6dfb8ab2d4a/experiments/reset-alarm/plan.md) and [the same protocol at 816e1da](https://github.com/eugeneasib/whales2human/blob/816e1da1be04d0bede15ae631921dc976ac0bb8c/experiments/reset-alarm/plan.md) have identical contents, Git blob `383b9464113bcf5550cc1c24ac004c7f5422aa26`. This equivalence applies to `plan.md` only. Source by @eugeneasib (2026), repository MIT terms. OpenAI Codex implemented, checked and documented this calculation. No external data or recordings entered this extension. The dependent grid counts estimate no field error rate.
