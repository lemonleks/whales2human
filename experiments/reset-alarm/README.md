# T-5391 · Replay the clock alarm tests

[Results and limits](../../theories/current/reset-alarm.md) · [Plan](plan.md) · [Full counts](counts.txt) · [Order cells](cells.tsv) · [PR #5391](https://github.com/DenisSergeevitch/whales2human/pull/5391)

Use a checkout of this PR, Python 3.11 or later and the standard library. Run from the repository root with assertions on. No network, downloaded data, fitting, random draws or manual selection. Tested with Python 3.12.

```sh
python3 -I -B experiments/reset-alarm/alarm.py
```

This prints [counts.txt](counts.txt). Expect 835 errors among 5,782 original order calls, 12,672 exact matches to admissible inputs, both ambiguous readings at radius 3/8, 1,407 versus 1,215 decisions with three timely reports and 165,828 Interval orders with zero errors. The last section includes the failed coverage tests and individual mistakes. The program succeeds when the experiment reproduces, even though its joint target failed.

## Recount

The following POSIX commands compare every row in a temporary directory. The six counts of distinct acoustic inputs from the independent calculation go to standard error. All three comparisons should be silent and exit successfully.

```sh
set -eu
d=experiments/reset-alarm
out=$(mktemp -d)
python3 -I -B "$d/alarm.py" > "$out/counts.txt"
python3 -I -B "$d/alarm.py" --cells > "$out/cells.tsv"
python3 -I -B "$d/alarm.py" --audit > "$out/first.txt"
python3 -I -B "$d/check_order.py" > "$out/second.txt"
cmp "$out/counts.txt" "$d/counts.txt"
cmp "$out/cells.tsv" "$d/cells.tsv"
cmp "$out/first.txt" "$out/second.txt"
```

For a split by reset sign use `python3 -I -B experiments/reset-alarm/alarm.py --signed`. For tests 2 and 3 alone run `python3 -I -B experiments/reset-alarm/monitor.py`. A copy with converted line endings needs LF for byte comparisons.

[alarm.py](alarm.py) checks the two parent Git blob IDs in the [plan](plan.md) before importing the timing routines. It normalizes checkout endings and reconstructs the final CRLF of the pinned midpoint file. It compares squared distances and projects intervals for the two phases. [check_order.py](check_order.py) instead brackets travel times with integer square roots and enumerates vertices of feasible phase regions. It imports neither the first calculation nor the parent. Both construct smaller-step histories independently. [monitor.py](monitor.py) checks its interval unions by counting covering reports at all endpoints and between successive endpoints, including the decision boundaries. It checks missed reports and out-of-contract failures separately.

The 1,308 audit rows agreed byte for byte. SHA-256 with LF endings was `79e483d6a6c0f4a693b29d1505ce9a0cb16843478bfaf6e248f598f8433c7446`. Each row includes the key, 16 counts from `N` through `lost_position` and a digest over 1,056 decisions. Each decision contributes five bytes in order. Add one to each of order (−1 earlier, 0 withheld, +1 later), label and position (−1 withheld, otherwise zero-based, first index at coincidence). Append the indicator of lost truth and the number of excluded labels. Iterate over receiver rate sign, movement rate sign and step sign (negative first), then cut, phase and gap in [plan](plan.md) order, negative before positive within each nonzero gap magnitude.

## Reading the counts

- Test 1 has 12 cells. Test 4 has 324 per method. Each fixes the site list, common reflection `ray`, true label, signed offset in samples on the fourth receiver, step magnitude `mag4/4`, reference error `eta4/4` and rule. In test 1 the zero reference error is a placeholder for no instrument. Each cell has 1,056 opportunities, 528 for either reset sign. Each repeated observation keeps its original weight.
- Order errors split into wrong signs outside the guard and any call inside the closed guard, including a tie. Refusals count opportunities with no decision. Rates are errors among decisions, undefined (`NA`) at zero calls. A label selects a list entry. A position selects a physical site. Two entries may name the same site.
- `lost_truth` counts failures to retain the generating phase pair at the true site under a common suspect and an allowed signed jump. `excluded` counts rejected labels out of twice N. `empty` counts cases with no fit, `dual` cases retaining two different positions. `angle_deg` gives the largest angular separation retained. It is descriptive and never used to score.
- `masked` counts refusals under each of four single-receiver omissions, out of four times N. The final three loss counts compare against calls made by Wide that changed or disappeared in test 4. In test 1 no such comparison applies.
- In the alarm counts, each digit names a report received in time. False alarms and false clearances have their own columns. Correct calls, the two types of error and the two types of deferral sum to the row total. Hits at 2.25 include either sign.

## Inputs and credit

The only external parameters reused are the spacing and nominal 9,766 Hz rate of [S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays), Y.-T. Lin, WHOI, BOEM and NOAA NCEI (2023), via [T-5048](https://github.com/eugeneasib/whales2human/blob/06a53a1ce037fc633b1015f46be2b1172fcf1519/experiments/two-inner-arrivals/exact.md) and [T-5119](../clock-jump-order/README.md#inputs-and-credit). [Archive metadata](https://doi.org/10.25921/5zsb-7z22) are public with citation requested and no warranty. S5119R, Ying-Tsong Lin (2021), is historical context only. No article data or recordings are redistributed. The two scripts come from the [parent stress experiment](https://github.com/eugeneasib/whales2human/tree/f95e1c068b1015ed442dd92aba81fe38591c4087/experiments/clock-jump-order). All events and faults are constructed.

@eugeneasib with OpenAI Codex, 1 January 2027. Codex wrote the implementations, ran the comparisons and prepared the interpretation. The separate calculations check arithmetic within the same model. They provide no independent field observations or external review.

## Common error stress test (post hoc)

A shared error of −1 sample can conceal a +2.25 step despite agreement. With the true bias magnitude supplied as a bound the rule defers 188/260 times and makes no error in 72 decisions. This is outside the one-fault contract. Check the common error independently before interpreting agreement. [Calculation, exact inputs and replay](common-bias.md). The original protocol and scores stand. <!-- w2h50-M04 -->
