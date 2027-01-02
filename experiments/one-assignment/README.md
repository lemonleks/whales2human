# One assignment can reverse the S09 pace gain

**Four of 332 admissible three-buoy deletions erased the gain without
losing a single window.** All four were on 11 January 2024. In matched
comparisons, four-buoy deletions also reversed the score (3 vs 4 in
304 comparisons). The sensitivity is real on these fixed tracks.
Whether any of those clicks was actually assigned in error is unknown.

T-1469 / [#5427](https://github.com/DenisSergeevitch/whales2human/pull/5427)
by @TeaOwl with Codex, 31 December 2026. Exploratory [plan](plan.md)
after seeing the [parent results](../../theories/current/s09-3of4-pace.md).
The parent remains inconclusive. Its four dates missed the five-date
minimum, all four fitted neighbor slopes were negative against the
expected positive direction, and its independent tracker lost.

## One click in two roles

On 11 January the selected assignment at 1255.242 s in segment 4200
(reference C, track 1614) falls in the outcome for the decision at
1250 s with neighbor 1306. At 1260 s the roles reverse. That same
assignment now informs the forecast for 1306. Deleting it changes the
first log median from -0.605 to +0.012 and the second from -0.478 to
+0.121. The overall reduction in mean squared error goes from +0.000507
to **-0.002389**. Dropping both exposed windows gives -0.001899.
The closest eligible four-buoy control at 1255.862 s gives -0.000530.

The other reversals were track 1614 at 1254.85 s and track 1306 at
1257.3125 and 1257.663 s. For 1306 at 1257.3125 s, deleting the
assignment gives -0.001028 even though removing both windows leaves
+0.000835. In contrast, none of the 78 deletions exposed exclusively
as the neighbor erased the gain. Their minimum was +0.000248.

As an additional diagnostic after scoring, change only neighbor inputs
where each deletion applies and freeze the recipient data. Two reversals
remain, both on 1614. Changing only recipient data gives three reversals.
These artificial decompositions overlap. They show why a shared assignment
cannot always be analyzed as just one input or one target.

## What was held fixed

Use @meowfield's 202 eligible rows from [#1469](https://github.com/DenisSergeevitch/whales2human/pull/1469).
Retain its 140 passing the two propagation estimates (both at most 4 s,
agreement within 0.5 s). Four of eight dates produced none. Tracks were
initialized with four buoys and could continue with three. The parent
separates local tracks by arrival delays. Echoes, shared receiver peaks
and alternative locations remain possible. See [#4923](https://github.com/DenisSergeevitch/whales2human/pull/4923)
and [#5377](https://github.com/DenisSergeevitch/whales2human/pull/5377).
Hold selection and geometry fixed throughout. No retracking, measurement
of hearing, or inference of animal identity or causal response.

At decision time use two consecutive 10 s histories ending then.
Predict recipient B's change in log median inter-click interval from
the last history bin to seconds [4,14). Compare B's last value and
previous change against adding neighbor A's change clipped to +/-0.5.
Fit both ridge regressions anew leaving each entire date out, with
training-only centering and scaling, penalty 20 and unpenalized intercept.
Cap date weights at ten windows for training and evaluation, normalizing
training weights to mean one. Own MSE 0.065394786 vs augmented 0.064887982.

For each of five bins include its two seconds of lead-in. Remove a
track assignment everywhere at once and recompute adjacent intervals
ending inside each bin. Require three intervals of 0.25 to 2 seconds
and at least 40% four-buoy clicks inside each bin. Of 360 three-buoy
candidates, 28 broke a requirement and 76 valid edits left all medians
unchanged. Of 3,395 four-buoy candidates, 244 failed and 597 valid edits
left medians unchanged. These searches include harmless lead-in clicks.

| Date edited | Windows | Valid three-buoy edits | Nonpositive | Below 0.0005 | Gain without date, unedited |
|---|---:|---:|---:|---:|---:|
| 2023-12-24 | 23 | 63 | 0 | 13 | +0.000806 |
| 2023-12-29 | 96 | 214 | 0 | 26 | -0.000037 |
| 2024-01-04 | 17 | 42 | 0 | 8 | -0.002782 |
| 2024-01-11 | 4 | 13 | 4 | 6 | -0.000091 |

Across the 332 valid edits, 53 fell below the parent's floor. Gains
spanned -0.002389 to +0.001223. The unedited sign itself reverses in
three date omissions. See [all refitted ranges](result.txt). These are
sensitivity bounds on dependent edits, with no estimated probability of
misassignment. Among 164 distinct exposed row sets, omitting a whole set
reversed the gain three times.

Match by identical track and exposed row/bin set, nearest time with
earlier ties. There were 28 valid edits without controls and 266 distinct
controls for 304 matches. Both arms fell below the floor 53 times.
Across all 3,151 valid four-buoy edits 15 reversed the sign. A four-buoy
deletion could also change localization if the tracker were rerun.
The next test needs independently verified arrivals on new dates with
separate checks of repeated use across forecast and outcome bins.

## Replay

Run from the root with Python 3.11+ and NumPy (tested with 2.5.5).

~~~
python -I experiments/one-assignment/score.py
~~~

Expect [result.txt](result.txt). The script checks every original bin,
then reports gains for valid edits, exposure roles, controls and date
omissions. Row indices are zero-based among retained windows. No manual
edits. A separate Codex instance independently reconstructed all 140
rows, the baseline, 332 admissible edits, four reversals and 53 floor
failures from the same inputs.

Use [rows](../s09-3of4-pace-rows.tsv) and [clicks](../s09-3of4-pace-clicks.tsv)
at 9b9ac3ff809907b69c696aae7a0eeac56203341e. All encounters overlap
the parent. [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
Jörg Rychen et al., ETH Zurich (2026), [archive](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Only derived sensitivity summaries and parent row locators added.
