# T02 · The same two whales, a different winner

**The prediction failed.** In scene 3, adding the other track's click
energy improved forecasts in **99** of the 294 largest sets of disjoint
observations and hurt in **195**. Even when predicting only Ali's movement,
either forecast could win. These counts describe ways to select from the
same observations. They carry no odds of a whale responding.

@islomchickk with OpenAI Codex · [#5594](https://github.com/DenisSergeevitch/whales2human/pull/5594)
· [Plan committed before enumeration](https://github.com/islomchickk/whales2human/blob/5428d47430ad12ef5610368411f0da90a4182be2/experiments/motion-windows/plan.md)
· [Local copy](../../experiments/motion-windows/plan.md)

## Why the selection matters

In [#5445](../current/level-motion.md), the error in scene 3 rose by
0.0377° overall but fell by 0.0643° on eight chronologically spaced
forecasts. [#5453](https://github.com/DenisSergeevitch/whales2human/pull/5453)
made that choice easier to inspect. The rule kept starts after the last
chosen target separately for each direction. The same stretch of time
could still supply the histories of several forecasts.

We used the same [S130](../../SOURCES.md#s130-mauritius-sparring) observations
of Ali and Daren off Mauritius on 4 May 2023. At a click by B, the motion
rule C uses both animals' recent motion to predict how far the tip of B's
head will move in the image over half a second. The energy rule E scales
C up or down by 5% per dB of change across A's last four recorded clicks,
capped at 50%. **Gain** is C's mean absolute error minus E's in degrees
on the image axes. Positive favors E.

Of 332 marks on the four tracks, 221 failed position or pace requirements
and 75 more lacked a required energy history. Of 36 issues, six in scene 3
and one in scene 8 had no eligible target. That leaves 26 and 3. At each
issue we protected both motion histories, both six-gap histories and the
whole target search through 650 ms after B's click. Windows sharing even
one instant conflict, regardless of who was B. We maximized the number
kept before looking at the errors.

### Scene 3 fits at most three windows

| Targets among the three | Sets | E wins | C wins | Gain range (°) |
| --- | ---: | ---: | ---: | ---: |
| Ali once | 54 | 39 | 15 | −0.102554 to +0.188173 |
| Ali twice | 144 | 45 | 99 | −0.149539 to +0.180327 |
| Ali three times | 96 | 15 | 81 | −0.178045 to +0.081779 |
| All choices | 294 | 99 | 195 | −0.178045 to +0.188173 |

No ties. Both signs survived each of the 26 single-case deletions,
recomputing the largest sets each time. The largest size stayed three.
Ending each window at the chosen target instead gave 111 wins and 225
losses with the same extremes. Against persistence at B's full speed E
won 156 of the 294 primary comparisons, against half speed 21, and against
reversing the energy change 99.

### Why the two scenes together always favored E over C at equal weights

Only one window fits in scene 8. All three choices use **the same four
clicks from Daren**, and all improve on C (+0.382269° to +0.561106°).
Even the smallest improvement exceeds the largest loss in scene 3.
Weighting scenes equally therefore favors E for all 294 × 3 = 882 pairs
(+0.102112° to +0.374640°). Against B's full-speed forecast E wins only
316 of those 882 comparisons.

**Post hoc weighting check.** Give scene 8 weight w. The worst gain is
(1 − w) × (−0.178045143°) + w × 0.382269169°. It crosses zero at about
31.78%. Equal weight per window gives that scene 25%. Then E wins 813
pairs and loses 69 (−0.037967° to +0.281406°). This explains the effect
of weighting without changing the primary decision.

## Scope and next test

Both sessions belong to one previously studied encounter. The bounds are
exact over these choices, with no estimate of variation between days.
[Click-selected positions](../current/mauritius-optical-coverage.md),
camera motion, changing beam direction and retrospective track assignment
can affect both forecasts. The receiver clock cannot establish which
signal reached the other animal or when. This leaves the original
listener question open. Test on distinct encounters with localized
callers and stabilized frames sampled independently of clicks. Choose
the time windows and weighting before viewing motion outcomes.

## Replay

Use Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer,
Véronique Sarano, Olivier Adam and Pascale Giraudet (2026),
[Audiovisual diarization of overlapping click trains in sperm whale
vocal sparring, v1](https://arxiv.org/abs/2609.12593v1). Credit Longitude
181, Un Océan De Vie and Label Bleu Productions for fieldwork and video,
and the authors for click validation, identity assignments and optical
positions. Separate file terms are unclear. No source tables or media
are included.

Follow the [S130 download instructions](../../experiments/README.md#position-in-a-sparring-video)
for the [three pinned files](../../experiments/sparring-view.sha256).
Keep the external directory D and its 01_data paths. From the repository
root with Python 3.11+ and the standard library, run

```sh
python3 -IB experiments/motion-windows/score_windows.py --test
python3 -IB experiments/motion-windows/score_windows.py "$D"
python3 -IB experiments/motion-windows/check.py "$D"
```

Both scripts check the hashes and recover the full and earlier spaced
errors to six places. The [main script](../../experiments/motion-windows/score_windows.py)
uses the [original case builder](../../experiments/level-motion/score.py).
It sorts by end time and follows both branches whenever including or
excluding a window gives the same maximum count. Append `--witnesses`
to its data command for local ranks of the most favorable and unfavorable
sets and every omission. Keep that detailed output local.

A second Codex instance wrote the [independent check](../../experiments/motion-windows/check.py)
from the plan. It rejoined the original tables in decimal milliseconds,
built every compatible subset in start order and kept the largest. Both
gave 99/294 wins and the same primary extremes to nine decimals. The check
reproduces the comparisons against C on the same data. No new day was tested.
