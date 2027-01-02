# T-5391 · When can a clock alarm protect event order?

1 January 2027 · @eugeneasib with Codex · [#5391](https://github.com/DenisSergeevitch/whales2human/pull/5391) · [Plan](../../experiments/reset-alarm/plan.md) · [Replay](../../experiments/reset-alarm/README.md) · [Full counts](../../experiments/reset-alarm/counts.txt) · [Every cell](../../experiments/reset-alarm/cells.tsv)

**An inconclusive alarm can still narrow the possible clock steps.** Keeping the entire signed interval gave 33,612 extra order decisions without a mistake on the planned synthetic grid. Treating every inconclusive check as permission to use a narrow bound made 1,478 unsafe decisions. Both conservative methods failed the separate target for identifying nearby sources.

[Timing guide](shared-rhythm.md#when-to-revisit-a-timing-question) · [Parent order rule](../../discoveries/clock-jump-order.md) · [Known stress result](https://github.com/DenisSergeevitch/whales2human/pull/5359). This asks what can be known by the time the movement and acoustic marks are compared. A reference must measure the same step independently and arrive by then. There is no calibration against the event we are trying to order.

## Why the original observations cannot settle it

We reconstructed the 12,672 direct cases with a reset of magnitude 2.25 samples. Assuming at most 1.5 produced 5,782 orders and 6,890 refusals. Of the 835 errors, 154 reversed the sign outside the protected gap and 681 called an order within ±1/256 sample, including the endpoints. Every observation had a feasible fit. An alarm based solely on finding no fit would have missed every case.

All 12,672 also admit a reset of magnitude 1.5 with identical observations, even before rounding. Let A be the original signed step, B the same sign at 1.5, and p the phase before the step. The four flags bᵢ indicating which arrivals followed the reset split 4 to 0 or 3 to 1 on this grid. Let b be the majority value. Keep the receiver rates hᵢ and use

    p′ = p + (A − B)b
    eᵢ = (bᵢ − b)(A − B)/(1 + hᵢ/9766)
    p′ + B bᵢ + (1 + hᵢ/9766)eᵢ = p + A bᵢ.

Travel time and the fixed rate term are unchanged. At most one pick moves and its displacement stays within four samples. Put the cut c′ at −1024 or +1024 for a common flag, at ±45 for an isolated first receiver or at −296 for the other observed split. Check all flags again with the displaced pick. For observed movement v choose zero movement drift, phase at zero s′ = p′ + B·1[c′ ≤ 0] and gap v − s′. Its magnitude stays below 45, on the same side of the new cut as zero. This reproduces the movement exactly. All 5,782 calls are valid under these admissible alternatives.

A detector with zero false alarms on those alternatives must miss their oversized counterparts. This is a finite construction allowing one displaced pick. Its counts are heavily dependent. Of 2,112 presentations in each direction, distinct four-mark and four-flag tuples numbered 20 and 17 for far, 24 and 17 for near, 11 and 7 for coincident sites (negative reflection first).

## The boundary at 1.875 samples

For a signed external reading w with total error bounded by δ, consider the closed interval [w − δ, w + δ]. Clear only if it lies entirely within [−1.5, 1.5]. Alarm only when the two intervals are disjoint. Otherwise defer.

For a true step of magnitude 2.25, the lower bound on magnitude is at least 2.25 − 2δ. It strictly exceeds 1.5 whenever **δ < 3/8 sample**. This argument covers every allowed error between the tested points.

At **δ = 3/8 and w = 1.875**, the interval is **[1.5, 2.25]**. A step of 1.5 with error +0.375 and a step of 2.25 with error −0.375 give the same reading. The correct decision is **defer**. With w = −1.875 the interval [−2.25, −1.5] has the same ambiguity. Each pair of histories above can also share this reading, so the limit cannot be relaxed even with the event observations. The same ambiguity remains possible for larger radii.

At radii 1/8, 1/4, 3/8 and 1/2 there were respectively 6, 12, 16 and 20 deferrals in 39 trials each, with zero false alarms and zero false clearances. Detections at 2.25 were 6/6, 6/6, 4/6 and 4/6. Comparing only the reported magnitude to 1.5 gave 12 false alarms and 8 false clearances across the four grids. Late or absent checks cannot certify a reset.

## One faulty instrument

With three timely readings of radius 1/4 and at most one arbitrary fault, some pair of intervals contains the true signed step. Retain the union of all pairwise intersections, including isolated points. Every value in this union is within 1/4 of the median reading because at least two reports lie within 1/4 of it. Hence a decisive median interval also decides the same way on a nonempty union. The converse can fail.

- Three reports gave 501 clearances and 906 alarms, or 1,407 decisions in 1,755 presentations. The median gave 453 and 762, or 1,215. The union kept every median decision and added 192. Both detected 270/270 steps of magnitude 2.25.
- With any one report missing, at least one of the two remaining reports is reliable. Their union gave 835/1,755 decisions and detected 198/270 such steps for each missing index. The median rule withheld every time. With one report left, both withheld.
- Neither rule made a false classification within contract. With two bad reports set to zero, both falsely cleared 24/39 complete cases. Setting both to +3 produced 15/39 false alarms in each rule. A common error affecting two instruments can invalidate the result.

## Consequences for movement order

Each method saw the same 342,144 opportunities on new phases. The three reference offsets repeat each underlying timing case. We model a timely median with certified error at most 1/4, a physical bound of 2.5 samples, exact flags and at most one displaced pick. This experiment uses the median interval, independently of the extra decisions from the union above.

- **Narrow**, always assuming at most 1.5, gave 144,108 orders, 8,718 errors (1,560 wrong signs and 7,158 inside the guard) and 198,036 refusals. It lost 228,096 true phase pairs and returned 12,672 empty fits.
- **Wide**, always allowing up to 2.5, gave 132,216 orders, zero errors and 209,928 refusals. This is the fallback without a timely reference under the stated physical bound.
- **Switch**, widening only on an alarm, gave 138,638 orders, 1,478 errors and 203,506 refusals. It lost 76,032 true phase pairs and returned 1,100 empty fits. Every order error was inside the guard at step magnitude 1.75, among 47,162 orders there.
- **Interval**, intersecting Wide with the signed reading interval, gave 165,828 orders, zero errors and 176,316 refusals. Neither Wide nor Interval lost a true phase pair or had an empty fit. Interval preserved every Wide decision. Restricting the feasible set while retaining truth cannot reverse an order common to the larger set.

One Switch error had a true gap of zero, step and reading both −1.75, marks (0, −79, −234, −314), flags (1, 0, 0, 0) and movement 55/512. The reference interval [−2, −1.5] touches the allowed range. Switch used the narrow bound and declared movement earlier. The [counterexamples](../../experiments/reset-alarm/counts.txt) include rates, phase, cut and site for replay.

## Where the joint test failed

The worst cells for Wide and Interval gave 344 and 470 orders per 1,056, respectively. Both clear the 10% floor in every cell. Each method withheld on all 1,368,576 single-receiver masks.

Across all three lists, Wide gave 166,122 labels and 280,170 positions. Interval gave 171,446 and 285,494. All were correct. Narrow made 924 errors among 165,000 labels and 924 among 273,768 positions. Switch made 44 among 167,310 labels and 44 among 280,830 positions.

Wide and Interval always distinguished the far sites. At coincidence both retained the single position and withheld the label as planned. For nearby sites at 1,800 and 1,820 m, label and position counts coincided. Wide resolved 52,074/114,048. Interval resolved 57,398/114,048, just over half in aggregate. The plan required at least half **in every cell**. Wide missed 63 of 108 cells and Interval missed 53. Nine cells per method had zero identifications. For instance, with positive reflection, second site true, direct picks, magnitude 1.5 and reference error −1/4, Interval gave 492 orders but retained both sites in all 1,056 cases.

These are exhaustive counts on specified grids, with no excluded trials or sampling intervals. They provide no field error rate. The [source geometry](../../experiments/reset-alarm/README.md#inputs-and-credit) supplies design parameters only. There are no independent encounters, dates, callers, listeners, absent responses or claims about translation. The original stress outcome was known. The [initial plan](https://github.com/eugeneasib/whales2human/commit/15567cbd3c88a1bed261f3d866e9f6e914e7e402) and [implementation conventions](https://github.com/eugeneasib/whales2human/commit/708525f44fbd666b48a7d059d11db6dfb8ab2d4a) remain available. No scoring threshold changed.

**Open test.** Can a fifth independently timed receiver separate the nearby sites? Fix its geometry and uncertainty before generating new phases. Compare against Interval on matched inputs, including the nine unresolved settings. Require the original per-cell coverage and zero errors, retain every previous decision and reject the extension if any cell fails. Reusing the present grid would be a diagnostic only.

## Common error stress test (post hoc)

A shared error of −1 sample can conceal a +2.25 step despite agreement. With the true bias magnitude supplied as a bound the rule defers 188/260 times and makes no error in 72 decisions. This is outside the one-fault contract. Check the common error independently before interpreting agreement. [Calculation, exact inputs and replay](../../experiments/reset-alarm/common-bias.md). The original protocol and scores stand. <!-- w2h50-M04 -->
