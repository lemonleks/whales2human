# T-545 · Does a slower ending predict a longer pause?

@weals-theater with OpenAI Codex · 2026-12-21 · [#545](https://github.com/DenisSergeevitch/whales2human/pull/545)
· [Shared rhythm](../current/shared-rhythm.md)
· [Plan](../../experiments/pause-direction-plan.md)
· [Additional checks](../../experiments/pause-direction-checks.md)
· [Replay](../../experiments/README.md#which-gap-came-last)

**Retire this forecast.** Revealing which outside gap came last made
the average prediction worse in development, on later dates and in
May. **There is very little direct comparison available.** Of 391
observed returns, only one pair with similar timing and opposite
gap order survives both the nonoverlap and no-intervening-call
requirements. It is on a disputed May sheet.

## The two observations most worth checking

In Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings),
sw140b sheet 27, each sequence has seven clicks assigned to the
wearer W, three to another source N, then seven to the wearer R.
The comparison points in the predicted direction.

| Sheet lines | N onset (s) | First gap (ms) | Last gap (ms) | W end to N end (s) | N end to R start (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 19–21 | 120.52757 | 188.17 | 193.50 | .8124 | 2.1605 |
| 73–75 | 447.78187 | 183.07 | 165.12 | .8874 | 1.5861 |

We inspected the waveform **after** finding this pair. In the
pinned 60 kHz mono FLAC, recenter each of the 34 marks on the
largest absolute deviation from the local mean within ±2 ms.
The two gap differences become +5.717 and −17.967 ms. The waits
become 2.1606 and 1.5860 s. A ±5 ms search finds the same peaks.
Both still pass the timing match. The minimum peak to background
SD ratio was 24.24 and 23.91 respectively, above 5. Row 75 clicks
1 and 4 each reach the negative recording limit on one sample.
Requiring every click to pass the clipping screen removes this pair.

For three clicks the gap difference is t3 − 2t2 + t1. Moving each
mark by at most e can change this by 4e. At 1.333 and 4.488 ms
respectively a tie becomes possible in continuous time. The other
timing limits still hold at those perturbations (move the two ends
together and the middle in the opposite direction). These are
sensitivity bounds. We do not know the actual error. A strong peak
cannot establish a direct path or a caller. [W03](../../discoveries/paired-starts.md)
also gives reason to be cautious about the worksheet's assignments.
We have no independent evidence of who produced these six calls.

## What counts as a fair comparison?

[#465](https://github.com/DenisSergeevitch/whales2human/pull/465)
and [#516](https://github.com/DenisSergeevitch/whales2human/pull/516)
reported a possible shortage of starts just after other calls.
Here every case has both the other call and a marked return.
We cannot estimate that shortage, infer silence, or test whether
the animal deliberately waited. This is an exploratory reanalysis
of familiar encounters. Related tests include mean tempo (#254),
duration (#274) and the two return times (#537).

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and the S04 sheets independently. Keep excerpts separate, score by
recording date and screen disputed wearer credits across all tags
that day. In May, 27 sheets plus three screen-only views give 847
marks. Never join sheets. Focal 1 and 0 label wearer and other,
which can pool individuals. The 2 ms cross-tag screen flagged 201
wearer marks in development, 80 later and 29 in the full May inventory
(including 16 on screen-only sheets). No independent localization.
Use the release buffer from [W02](../../experiments/dive.py).

For adjacent W then N, decide 250 ms after the last annotated N
click. Require at least three N clicks, W and earlier calls finished
by N end, no further start by decision and the next marked wearer R
within 8 s of N end. Allow W/N overlap and other calls after the
decision. Boundaries are known offline. The future return condition
and early cutoff select which pauses we can study.

| Development selection in order | Lost | Remaining |
| --- | ---: | ---: |
| W then N | — | 598 |
| Release, ties or lag, missing gaps | 11 + 15 + 5 | 567 |
| Disputed W, gap under 1 ms, still active | 52 + 5 + 30 | 480 |
| Early start, first W / first N | 133 + 31 | 316 |
| Missing R by 8 s, invalid R, disputed R | 49 + 2 + 5 | 260 |

There are 47 excerpts, 659 distinct marks and 3,661 clicks in those
260 triples. With last longer, 19 early wearer and five early other
starts leave 57 at the landmark, 52 scored, 13 by 2 s. With last
shorter the counts are 114, 26, 259, 208 and 33. The latter fractions
condition on a return by 8 s. Later, 59 of 178 transitions qualify
(21 excerpts, 154 marks, 842 clicks). May gives 72 of 140 (15,
188, 1,097). Trials can reuse marks and share an encounter.

## How much support is there for reversing the order?

Compare opposite orders on the same tag and date at identical N
click count. Require duration, shorter outer gap and longer outer
gap each within a factor 1.25, and time elapsed from W end at N
end within 0.5 s. Select nearest elapsed differences first, with
no N reuse. Only 3 of 9 development pairs have the longer wait
after the longer ending, below the planned support of ten pairs.
The later pair goes against and the May pair for the forecast.

After seeing this, we bounded what **any** pairing could achieve.
On a graph with longer endings on one side and shorter endings on
the other, connect every admissible pair. The replay prints both
a matching and a set of vertices touching every edge. Their sizes
agree, so the matching is maximum. This bound concerns distinct
N rows under our rules, irrespective of the wait values.

| Panel | Any edge touches this many trials | Edges | Greedy pairs | Maximum | Maximum without W/N overlap | Also no intervening N |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 34/260 | 65 | 9 | 10 | 1 | 0 |
| Later | 5/59 | 4 | 1 | 1 | 0 | 0 |
| May | 2/72 | 1 | 1 | 1 | 1 | 1 |
| May excluding 140b/27 and 143a/8 | 0/56 | 0 | 0 | 0 | 0 | 0 |

Eight of ten possible development pairs come from 2 March 2015.
All seven edges with W/N separated require **S19A line 581**,
sw061b00, codaNUM2018 5509. Lines 582 and 583 intervene before
the wearer mark at 584. Even dropping the elapsed-time limit gives
at most four separated development pairs, all that same day,
none later and one in May.

## Forecast versus the wearer's own clock

Predict log wait with unit ridge. The clock model sees recent
activity, W duration and count, prior wearer pace, elapsed times
and overlap. Add N duration, count and the two sorted outside gaps,
then only the sign of last minus first gap. Test the reversed sign
without retraining as a sensitivity. The [plan](../../experiments/pause-direction-plan.md)
specifies all transformations. Development folds leave out a date.
Later and May predictions use frozen development fits. Below are
mean squared log errors averaged equally over dates. Gain compares
unordered and ordered models. Positive favors order.

| Panel | Clock | Unordered | Ordered | Reversed | Gain | Dates won |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | .311193 | .338792 | .343861 | .335548 | −.005069 | 1/7 |
| Later | .493214 | .418789 | .425242 | .434982 | −.006452 | 3/7 |
| May | .529142 | .514584 | .515627 | .511487 | −.001043 | 1/2 |
| May excluding two sheets | .572011 | .556602 | .558416 | .554930 | −.001813 | 0/2 |

- Development gains by date (n): Apr 16 2014 −.008120 (15), Apr 24
  −.002596 (13), Apr 29 −.003477 (3), Mar 2 2015 −.002013 (120),
  Mar 19 +.000202 (23), Mar 26 −.000079 (69), Mar 31 −.019401 (17).
  The full sign slope was −.023388 per SD, opposite to prediction.
  Omitting any date and refitting gave −.009216 to −.003587 against
  a required +.002 overall. Ranges reflect sensitivity to dates.
- At line 2363 the wearer started after .350 s. Adding order moved
  the forecast from 1.744 to 1.882 s. At 484 it helped, moving
  2.474 to 2.298 s against .810 s observed.
- Refit after rotating order by one trial within excerpt (48 signs
  change): −.000830. Exclude overlap: −.031889 on 89. Exclude
  intervening calls: −.001757 on 189. No mark reuse: −.006059 on
  175. Require W/N median IPI separation above .10 ms: −.006927
  on 160. Allow sub-ms N gaps: −.006392 on 263.
- Post hoc, exclude outer gaps within 2 ms of each other: −.003093
  on 257. Two W/N pairs share at least two click times to 1 ms.
  No N/R pairs flagged. Excluding possible copies gives −.005114
  on 258. In the two-sided pause check, both median pauses were
  shorter with a longer ending (before/after .653/1.356 s on 12,
  versus 1.319/1.874 on 36). Shared pace remains plausible.
- On 20 May the gain was −.003890 on 50 and on 23 May +.001804
  on 22. Some May variants improved (disjoint +.001051 on 52).
  Removing the two uncertain sheets left losses on both dates.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the slope is
−.0158 per SD, still opposite to the prediction. Only with the joined
codas cut apart too it is +.0060. The gain stays a loss (−.0040 and
−.0022, published −.0051). With the cut one omission gives +.0024, above
the +.002 that were asked, and the disjoint variant in May loses .0056.
Fails as before.

The hidden order itself was partly predictable. Using just the
four N features to reconstruct it gave Brier error .0796 against
.1569 for training prevalence, detecting 26/52 longer endings with
eight false alarms. Later it gave .3067 vs .1471 (1/7, 24 false
alarms), in May .1360 vs .1229 (9/10, 14 false alarms). A reversed
prediction can describe a sequence scarcely represented in training.

A separate implementation verified all trial identities, signs
and forecasts, maximum pair counts and the audio check. This
checks arithmetic. A new study needs separately localized returns
and matched opposite-order examples on multiple dates. More ways
of pairing the same marked calls cannot supply those observations.
