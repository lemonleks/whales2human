# Does slowing follow the last click?

T-3372 · [#3372](https://github.com/DenisSergeevitch/whales2human/pull/3372)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**The actual ending did not locate a dip in turning better under
the planned test.** There is a more serious limit. A true slowdown
lasting three seconds gives this two-second contrast a negative
sign even in a noiseless simulation. The observed negative sign
cannot be read as evidence for speeding up.

[Plan](../../experiments/end-swap/plan.md) · [Replay and original credits](../../experiments/end-swap/README.md)
· [Results by date and controls](../../experiments/end-swap/end_swap.txt)
· [Movement guide](listener-summary.md)

## Exchange the durations, keep the beginnings

[T-429](stillness.md) found less rotation 2–4 seconds from the
first click of a coda credited to another whale. A similar dip
preceded that coda. To separate the timing of the ending from
the timing of the start, take two calls on the same tag with
the same number of clicks. At the same two starts compare a dip
2–4 seconds after the actual last click with one after the
other call's duration.

Use the angle swept by the magnetic vector in the frame of the
tag over one second. A fixed reversal of a sensor axis preserves
that angle. Rotations around the field are invisible and tag
motion can contribute. This is a different measurement from
the original compass-based rotation.

Subtract the mirrored score before each start. Remove each call's
own baseline level, trend and responses based on the start or the
ending expected from the first interval and final click count.
For each date average the remaining contrasts over eligible pairs.
Divide the sum across dates by the corresponding total template
energy. A log dip of one unit matching the template would add one
to the score before clipping.

## Results and a counterexample

Two readers reproduced the T-429 roster, 302 and 297 calls and
3,010 earlier comparison moments. Three of the 599 calls failed
the positive gap rule, 596 survived and 551 had a partner at least
10 seconds away. The 14,593 pairs on 19 tags share calls, with
10,074 pairs on sw15_061 alone. Use the same 14 archival dates
in seven groups linked by wearer names. Only 13 dates supplied
nonzero information. These are reused [S19A](../../SOURCES.md#s19a-retagged-deployment)
records overlapping S01 and [S06](../../SOURCES.md#s06-depth-and-posture).
No independent test day.

| Timing contrast | Pairs | After | Before | Difference |
| --- | ---: | ---: | ---: | ---: |
| Durations exchanged | 14,593 | −0.1113 | +0.2529 | −0.3642 |
| Remove trend and start template | 14,593 | −0.1524 | +0.1490 | −0.3013 |
| Also remove tempo prediction, primary | 14,593 | −0.0131 | +0.0654 | −0.0785 |
| Same recording and bout | 933 | −0.2770 | +0.0042 | −0.2811 |
| No marked wearer start within 8 s | 6,796 | +0.0439 | +0.0514 | −0.0075 |

The main contrast retains 9.45% of the original squared template
length. 94 of 128 whole-group sign flips give at least the
observed numerator under the symmetry reference. Removing 2014
day 119 alone changes the result to +0.00116. A common shift of
+0.2 s also reverses the sign. Letting each tag choose one
offset within ±1 s gives −0.579 to +0.812. The primary answer
keeps the unshifted join. It misses the planned lead criteria.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the primary
difference is −0.0767, and removing day 119 still turns it (+0.0035).
With the joined codas cut apart too it is −0.0850, and −0.0052 without
that day. The planned lead criteria are missed as before.

## What could this test detect?

Circularly rotate whole movement profiles within each tag and
inject known changes, preserving pre and post together. These are
512 simulated backgrounds per setting. They cannot calibrate
missing calls, tag slips or real response rates.

| Dip added after the actual ending | Passes out of 512 |
| --- | ---: |
| None | 28 |
| 2 s, 0.3 log units, half the calls on average | 95 |
| 2 s, 0.3 log units, all calls | 188 |
| 2 s, 1.4 log units, all calls | 488 |
| 3 s, 1.4 log units, all calls | 0 |

The four chosen onset-only controls gave 22–39 passes. All cleared
the 10% guard. Yet an adversarial choice of first-click amplitudes
up to log(2), with one common onset shape per tag in the planned
family, can create +0.37160 with no ending effect.

The poor recovery of longer dips led to a
[post-score calculation](../../experiments/end-swap/shape_check.txt).
Remove noise, omit clipping and apply an identical unit log dip to
every call. Keep the center three seconds after its true end.
The measured gain is +0.02761 for a one-second dip, +1 for two
seconds and **−0.30809 for three**. Removing the timing rivals
leaves a contrast with negative as well as positive weights.
A wider dip reaches those negative weights. The small result
therefore challenges the chosen detector as well as the cue.

The [follow-up](https://github.com/DenisSergeevitch/whales2human/pull/3381)
asks whether protecting the direction across a range of widths
leaves enough comparisons. The present study used the full calls,
future wearer labels and a retrospective pool of donor durations.
Credit to a non-wearer does not show who heard a coda. Nothing
here rules out a response or demonstrates a message.
