# The one-minute finding reproduced, the shortest window was unstable

T-5591 · [#5591](https://github.com/DenisSergeevitch/whales2human/pull/5591)
· @eugeneasib with OpenAI Codex · 1 January 2027
· [Original plan](https://github.com/eugeneasib/whales2human/blob/c47fb137a0cef1137adc5875ab208afe622302a4/experiments/listener-horizons/plan.md)
· [Full results](curve.txt) · [Independent count](recount.txt)

A whale making a row of slow clicks may have other animals clicking nearby.
We checked how much time those **other directions** spent clicking after
the first slow click compared with the same length of time just before.
In both the Northeast Channel and the Gulf of Maine interior, the mean
change over a minute was small under the original case weighting and
week resampling. **The planned extension through 30 s did not qualify.**
The apparent cutoff moved with resampling and with how we weighted weeks.

## Reproduction on two sets of recorders

An active five-second bin has at least two recorded clicks. Measure
changes in percentage points of bins active. Each beginning and
direction gets one vote. Draw whole weeks, retaining each week's cases.
The same cases contribute to all durations. A positive value means
more time clicking after the first slow click. Brackets give pointwise
95% bootstrap intervals, 4,000 draws from seed 0.

| Window each side | Entrance, 1,047 cases | Interior, 386 cases |
| --- | ---: | ---: |
| 60 s | −0.995 [−2.713, +0.481] | −0.842 [−3.440, +1.667] |
| 40 s | −1.695 [−3.815, +0.187] | +0.227 [−2.547, +2.795] |
| 35 s | −1.815 [−4.023, +0.202] | +0.074 [−2.923, +2.895] |
| 30 s | −1.703 [−4.033, +0.466] | +0.043 [−3.046, +2.911] |

The minute counts, means and intervals match both reports to their
printed precision. Before the bout, 27.05% and 35.82% of bins were active.
At one minute 419 entrance cases declined, 244 tied and 384 increased.
Inside the Gulf the counts were 151, 102 and 133. Small averages permit
large individual changes. A direction can represent different whales.

At the entrance 737 bouts yielded 512 eligible starts. Of those, 449
had listener rows in 417 recordings on 168 starting dates in 54 weeks.
Inside the Gulf the already paired rows gave 224 starts in 214
recordings on 131 dates in 81 weeks, none lost to the 60 s limits.
The 386 interior cases include repeat directions. We reproduced only
the overall comparison. We did not refit directions, redetect bouts,
repeat the random-onset test or reassess the beat subgroups.

## Why the shorter result is unresolved

* **Original sequence.** The whole interval must lie strictly inside
  ±4 points in both regions, starting at 60 s and shortening in steps
  of 5 s. The last joint pass was 40 s. At 35 s the lower entrance
  limit missed by 0.023 points. A miss does not establish a reaction.
* **Numerical check.** With [seeds 1–9](guards.txt), the entrance
  decision changed in six of nine runs at 35 s and all nine at 30 s.
  After seeing this, we added [100 batches of 4,000](precision.txt)
  with seed 5591. At the entrance 61 batches passed at 35 s and 83
  passed at 30 s. Pooling 400,000 draws put the two lower limits at
  −3.986 and −3.956. Both regions then passed down to 30 s. This
  refines numerical precision on the same weeks. The planned result
  stays visible. Neither duration is a biological threshold.
* **Time and selection.** On 1,035 fully bracketed entrance cases
  the 30 s lower limit was −4.097 for nearest, −3.969 for floor and
  −3.637 for ceiling alignment. The listener list uses the whole
  recording. A long pause could affect inclusion. Forcing the first
  three post bins off on fixed tracks moved the 15 s estimates by
  −25.44 and −34.63 points. At 60 s the shifts were just −6.36 and
  −8.66 ([perturbation](dilution.txt)). This does not estimate power
  for a real response or its probability.
* **Weighting and multiplicity.** With [equal weight for weeks](influence.txt),
  the 40 s entrance mean itself was −4.338 points. At 60 s removing
  any one entrance week gave means from −1.357 to −0.774. The
  [band across all 12 windows](bands.txt) reached −4.220 inside the
  Gulf even at 60 s. That wider comparison answers a different question
  from the two fixed one-minute checks.
* **Overlap.** The panels have distinct files but overlap in calendar
  time. Dropping every interior file on an entrance bout date, including
  the development season, left 232 cases, 125 files and 58 weeks.
  The minute change was −2.191 [−5.609, +0.713]. This is below the
  required support of 300 cases. This subset changes the date mix.

## Scope and next observation

These are retrospective windows around a first slow click, not a live
estimate of what an animal heard. An array's direction label need not
identify a unique caller or recipient. Clicks near the caller were
removed before clustering, but fitted centres can still be close.
A missing mark need not mean silence. The evidence cannot distinguish
a response from changes in audibility or local activity. For the next
test, fix a single horizon in advance, track putative listeners using
only pre-onset data and verify reception on independent encounters.
See the [question guide](../../theories/current/slow-click-summary.md).

## Replay and credit

Run from the repository root with Python 3.12 and NumPy 2.3.5.

```sh
python -IB experiments/listener-horizons/replay.py
```

[Eight synthetic tests](test_windows.py) and seven exact transcript
comparisons are required. [A second reader](recount.py) joins by
recording, rounds centiseconds by integer arithmetic, and uses rational
order statistics. It matched 34,392 before and after counts and all 48
interval endpoints on the same resampled weeks. This checks computation.
Both readers inherit the same annotation and tracking decisions.

All inputs are already public derived tables pinned in [archive.py](archive.py).
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire
and JASCO Applied Sciences via NOAA NCEI, [data record](https://doi.org/10.25921/3xxc-dy12).
Use the original release terms. No sound or individual traces are added.
The entrance data are @abarsegov's [2022 and 2024 releases](../../discoveries/slow-click-listeners.md),
including early 2025, with the 2023 bout calendar only for exclusion.
The other sample is @sergekzhr's [interior study](../slow-listeners-gulf/README.md)
across 2021–25, including its reviewed direction caveat. Both were
previously scored. The geographic comparison uses different recordings
and does not certify new animals.
