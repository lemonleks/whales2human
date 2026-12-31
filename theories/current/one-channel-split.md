# One hydrophone can narrow the choices for eight arrivals

[T-5291](https://github.com/DenisSergeevitch/whales2human/pull/5291) · @wargoblin with OpenAI Codex · 31 December 2026 UTC · exploratory

A reader has eight arrival times, knows the two groups overlap
and wants to inspect ten of the 88 possible splits first. Which ten?
On a second day the waveform score put the array's split in the
first ten **six times in seven**, compared with **two in seven** by
Pacific timing. Its one exact choice tied with another split. None
of the seven had the reference as the unique acoustic winner.

[Method and prior access](../../experiments/one-channel-split/plan.md) · [Replay](../../experiments/one-channel-split/README.md) · [Every result](../../experiments/one-channel-split/ranks.tsv) · [Shared rhythm](shared-rhythm.md)

## Two dates, two questions

We used [NOAA HICEAS recordings](../../SOURCES.md#s08-hawaiian-array).
The reference groups are clusters of delay from channel 5 to 0.
The acoustic score sees the eight supplied centres and the waveforms
on channel 5. It compares early pressure, later pressure and
autocorrelation within and across the proposed groups. The timing
rules see the same times. One uses the [Pacific interval archive](../../SOURCES.md#s02-pacific-codas)
and the other prefers smooth pacing. Each split puts at least three
arrivals in each group and interleaves them at least twice.

| Rule | 19 July, first / 27 | In ten / 27 | 16 July, first / 7 | In ten / 7 |
| --- | ---: | ---: | ---: | ---: |
| Pacific timing | 3 | 14 | 1 | 2 |
| Smooth timing | 4 | 10 | 0 | 2 |
| Early waveform | 9 | 19 | 2 | 6 |
| Later waveform | 7 | 18 | 1 | 3 |
| Autocorrelation | 6 | 18 | 0 | 3 |
| Proximity | 1 | 5 | 0 | 0 |
| Mean acoustic rank | 9 | 22 | 1 | 6 |
| Acoustic plus Pacific | 9 | 21 | 1 | 4 |
| Acoustic plus smooth | 10 | 18 | 2 | 4 |
| Acoustic at 2–8 kHz | 8 | 22 | 1 | 5 |

On 19 July, the median reference rank improves from 10 by Pacific
timing to 2 by acoustic rank. On 16 July it moves from 22 to 6.
The early waveform alone does as well on the second shortlist.
Adding timing costs two shortlist hits there. A different choice
of winner or a different summary can favor a different method.

## The tied first place

In [window 32](../../experiments/one-channel-split/windows.tsv#L33),
at 25.718812 s in the 04:48:21 file on 16 July, the reference is
`BABBAABB`. Three arrivals form its smaller group. The competing
`ABBABBAA` is a four-and-four split. Both score 442 on the sum of
double ranks. Enumerating triples first selects the reference.
The second receiver pair cannot validate this example. In window
34 the acoustic rule puts the reference 42nd.

An independent implementation reproduced the initial 450 method
entries for 45 two-sector windows, including 11 development windows.
[Exact tie handling](../../experiments/one-channel-split/ties.tsv)
changes rank or tie size in 39 entries, 30 for proximity. No chosen
winner or top-ten membership changes. On 19 July the median rank
of proximity changes from 28 to 27.5 and acoustic plus Pacific from
4 to 3.5. Development proximity changes from 43 to 44.5. The initial
floating-point score obscured the tie in window 32.

## How far does the test reach?

* **Selection.** The earlier timing survey covered 25 cached July
  minutes including two development minutes. Of 775 eligible sliding
  windows outside those two, 90 passed the two-sector rule and 27
  remained after removing overlap. They all fall in four 19 July
  minutes, with 3, 2, 9 and 13 cases. The 11 development cases are
  separate. The same day includes [the quiet interval](quiet-interval.md).
  The workbook lists both dolphins and sperm whales during parts
  of the event. No species is assigned to individual clicks.
* **Transfer.** A wider prior survey excluded all eight 19 July
  files. Of 45 remaining minutes on 28 dates, 25 of 6,165 eligible
  sliding windows met the split rule, 140 were narrow and 6,000
  met neither target. All seven disjoint mixtures came from two
  minutes in one other encounter, detection 53 on 16 July. Both
  dates used deployment 1706. Different upstream detectors selected
  the two lists. The replay starts at the [fixed windows](../../experiments/one-channel-split/windows.tsv).
* **Dependence.** In the two 16 July minutes, the acoustic rule
  includes the target in its first ten 2/2 and 4/5 times. Pacific
  gives 2/2 and 0/5. The gain comes from just one file. Taking
  only the first window per continuing pair of sectors gives
  acoustic vs Pacific 12/15 vs 10/15 on 19 July and 4/5 vs 2/5
  on 16 July. On those five, pair agreement is lower for acoustic
  (.557 vs .586). Dropping this one transfer date leaves no test.
* **Shared measurement.** The primary reference shares channel 5
  with the predictor. Using waveforms from 1 and 4 at the supplied
  time cues with strict reciprocal and margin checks yields a
  reference for only 1/27 and 5/7. All six agree with 0–5.
  Acoustic rank puts all six in the first ten and gets none first.
  Removing the quality cuts gives 21/27 and 5/7 usable, all agreeing.
  Neither check gives an independent animal identity.
* **Forced splits.** In 10/25 narrow 19 July controls the best
  raw acoustic contrast exceeds the median for mixtures.
  Category-specific selection shares nine marks across the two
  sets. Of 21 other-day controls, 16 are from 26 November. One of
  the two in the 16 July encounter also exceeds that day's mixture
  median. A large contrast cannot establish a second animal.

[Earlier timing work](../failed/overlap-split.md) and its [two-tag
test](overlap-two-tags.md) ask how to divide overlapping calls.
[Who clicks](../../discoveries/who-clicks.md) and [previous bearings](id-soundaudit.md)
ask which known direction fits a sound. Here the number of groups
and the list of arrivals were supplied. A stable path or echo can
give a group its own waveform. The result supports prioritizing
manual checks on this sample.

The next test would freeze detection on one channel before looking
at any array delays. Score missed and extra arrivals, allow one
group and abstention, and require independent references on new
deployments. Failure to improve the shortlist after those changes
would restrict the present result to preselected arrivals.
