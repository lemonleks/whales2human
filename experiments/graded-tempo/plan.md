# T-4219 · Can stronger shortening tell us when to correct the depth forecast?

2027-01-01 · @AlexandrYZ with OpenAI Codex · Exploratory forecast and a bound on one family of corrections

Closest is [#5419](../paired-bend/README.md) on exactly the same 57 windows on 16 and 24 April 2014 and 10 April 2015, where 56 codas shortened, and the distinguishing observation would be that **stronger proportional shortening selects useful one-metre corrections toward the credited caller across dates, beating both recent travel and a rule that ignores the gaps**.

[Earlier movement](../pre-coda-closure/README.md) already predicts nominal minute-scale closure. A common dive phase could account for both contraction and movement. Here a steep change in click spacing might mark when the other animal departs from its own trajectory. The [failed constant step](../../theories/failed/companion-tempo-step.md) and [replay](../paired-bend/check.txt) do not answer whether to skip weak changes. I saw the published counts, losses and examples including the sole widening case before planning. No unused encounters, listener check or estimate of an absent response. I checked LOG, SOURCES, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No reservation or outreach.

## Fixed sample

Use every nominal `case` in [#5419 result.txt](../paired-bend/result.txt) SHA-256 ca9cb7ecece1fe875459d6e734bff4cf0e2210d2770500158108c910f50cedaf. The archive returned errors for the MAT files. This tests published six-decimal metre losses, without rebuilding pressure. Join line (header 1) to [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al., DSWP, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. No redistribution. Verify Focal, date via tag, shape sign and loss identities. Stop on mismatch. Keep every other view including S01 and reannotations on its date. No partial dates.

Inherited [#4662 screens, masks and pins](../deep-coda-gap-attribution/plan.md) and [#5419 endpoints](../paired-bend/plan.md), in seconds on the tag clocks. Each A/B pair shares a fold, both directions included. [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 (CC BY 4.0) enters only via #5419.

| Test date | A and wear [start,end) | B and wear [start,end) | A minus B | Other two dates |
| --- | --- | --- | --- | --- |
| 2014-04-16 | sw14_106a 9925–30598 | sw14_106b 0–32117 | 12898 ±2 | train |
| 2014-04-24 | sw14_114a 3050–27988 | sw14_114b 0–23339 | 4286 ±2 | train |
| 2015-04-10 | sw15_100a 0–20510 | sw15_100b 0–33917 | 2751 ±5 | train |

Use nominal offsets only, no wall clocks (both 100 tags an hour early). The original screen took finite TsTo, Focal 1, integer 2–41 clicks with positive finite intervals, end at onset plus positive finite Duration else interval sum. It dropped the [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) lines enumerated in #4662 (joined and doubled calls), vetoed equal-count Focal pairs within 2 s with all corresponding gaps within 2 ms inclusive, and required mapped start and end on the other record. Both repaired 10 Hz pressure records must be finite and worn from end −90 through +60 s, using nearest samples (ties to even), both at least 5 m deep and at least 10 m apart at end. The parent found identical membership with end depths floored in time. Wear cuts exclude drifting tags including 106a. No angle, role number, IPI or missing-call inference.

At listed end take each tag's last sample at or before that time. C is the tag credited by Focal, R the other tag. Travel projects R's preceding 10 s change another 10 s. Recent doubles the preceding 5 s change instead. Toward adds 1 m to travel in the direction of C's present depth before flooring forecasts at zero. Target is R's depth 100 samples later. These are the travel, recent and toward absolute errors from #5419. The end, assignment and coverage are retrospective. Focal may reflect loudness, duplicates can escape and no direct path, drift bound, processing delay, masking, arrival or hearing is verified. No order or identified response claim.

## Decision and challenges

Compute x = 1 − last ICI / first ICI as an exact fraction of CSV decimals, zero for a single gap. For each held date fit on the remaining dates. Use toward for x ≥ k and travel otherwise. Try every distinct positive training x and infinity (never), minimizing mean absolute error averaged first within date then equally over training dates. Break ties toward the largest k. Use exact printed losses. Benchmark travel, recent, always toward, #5419 tempo and choosing between always toward and travel on the same training loss (tie travel). List all choices, changed calls and misses. No other tuning.

Also refit after rotating x forward by floor(n/2) positions in parent case order within each date, credited tag and sign of depth difference. This keeps local runs and depth side while disrupting correspondence. Singletons stay. Repeat the analysis separately on the parent's spaced cases (drop the listed spaced removals, earliest end on A then line, ≥21 s apart), and dropping either line of any S19A pair in [shared-clicks.csv](../../tools/shared-clicks.csv), SHA-256 6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2. Report omissions of each test date from the full out-of-fold scores without refitting.

Keep as an exploratory lead only if mean error beats every comparison including rotation on the full panel, and beats travel and recent after each omission and on both challenges. Require more than 0.000001 m advantage to clear display precision. A larger loss beyond that tolerance against either movement baseline fails the rule. Other misses, no changes or fewer than two dates leave specificity unresolved. Three dates and overlapping cases preclude population uncertainty estimates. A failure only concerns prediction on these rows.

## Could a smoother step work even in hindsight?

For every positive x allow an arbitrary nondecreasing correction h(x) in [0,1] m toward C, zero for x ≤ 0. No training here. On all rows together lower-bound achievable absolute error using the larger of zero, travel loss minus h, and toward loss minus (1−h). Clipping and absolute error are 1-Lipschitz. Minimize the date-weighted sum by dynamic programming on 0, 1 and all in-range intersections of these lines (including zero), enforcing a common value at tied x. A linear segment between successive knots can be minimized at an endpoint, moving tied blocks together. Allow 0.000001 m in comparing this optimistic bound to recent for rounding of both sides. A bound above recent rules out even this hindsight family here. A lower bound below recent shows no attainable gain by itself. Repeat on both challenges. Verify separately by integrating the best ordered suffix slope between knots, and independently recount held-date choices. Test synthetic wins, ties, and unchanged decisions under changed held-out losses.

Run from root with Python 3.11+ and the pinned external CSV.
```sh
python3 -IB experiments/graded-tempo/score.py "$RETAG_CSV"
python3 -IB experiments/graded-tempo/check.py "$RETAG_CSV"
```
