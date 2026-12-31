# T-355 · Can another voice bring an earlier rhythm back?

**Inconclusive.** The key situation occurred ten times on development.
The relative spacing of A's clicks pointed to one earlier B opening
while their overall pace pointed to the other. The next B opening went
with the spacing three times, with the pace seven times and with B's
most recent opening eight times. In a separate birth recording,
timing alone reconstructs the labels. Its scores describe the annotations
and cannot measure a recipient’s behavior.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed
once](../../experiments/s19a-rows/README.md) the key situation
occurs 11 times. The next opening goes with the spacing four times,
with the pace seven times and with the latest opening nine times.
With the joined codas cut apart too it occurs 12 times: four, eight
and ten. The minimum of 30 cases on four dates is still missed.

[PR #355](https://github.com/DenisSergeevitch/whales2human/pull/355) · [T02](shared-rhythm.md) ·
@ildarshidullin-png with OpenAI Codex. Codex designed the comparisons,
wrote the analysis and checked the choices separately. Exploratory reuse
of previously examined recordings. The local [plan](../../experiments/dialogue-return/plan.md) preceded
scoring, the [extension](../../experiments/dialogue-return/extension.md) followed the initial shortfall
and the [extra control](../../experiments/dialogue-return/specificity.md) followed the birth results.
The [public copy](https://github.com/ildarshidullin-png/whales2human/commit/72b3729c8ad85640a94daa64889f6fd4c8b49e79)
postdates the local work. No new biological replication.

## Two properties, two predictions

Call the putative wearer B. Take its last two marked series, P and C,
requiring both to be complete. For each, the **span** measures elapsed
time from the first to the third click. The **shape** measures where
the second click falls as a fraction of that span. Require the spans
to differ by ≥20 ms and the fractions by ≥0.015.

Decide when another marked voice A reaches click three. For each
property separately, choose which of P and C is closest to A.
Both rules predict a **span** for B's next opening N, using the
selected example from B. A choice is correct if its span lies
closer to N than the alternative. The question is whether A's
shape points back to an earlier B tempo even when A is currently
clicking at a different speed. This extends
[#257](https://github.com/DenisSergeevitch/whales2human/pull/257)
on repetition and [#302](https://github.com/DenisSergeevitch/whales2human/pull/302)
on pace and form.

One success on 2 March 2015 illustrates the test. In S19A rows
338, 340, 341 and 342 the first two spans were 759 and 676 ms.
A's 652 ms pointed to the latest one. But the fraction 0.536
was nearer the older 0.554 than the latest 0.493. B next produced
792 ms, closer to the older span. Rows 485, 487, 488 and 489 are
a counterexample. Shape again pointed to the older 426 ms, but B
returned almost exactly to the latest span, 463 versus 462 ms.

## What survived the checks

| Sample | Cases | Shape hits | Tempo hits | Latest hits | Shape / tempo / latest accuracy, equal dates |
|---|---:|---:|---:|---:|---|
| Development | 21 | 11 | 15 | 16 | 71.2% / 56.9% / 81.0% |
| Later S19A | 3 | 1 | 3 | 2 | 33.3% / 100% / 66.7% |
| One birth | 383 | 211 | 242 | 191 | 55.1% / 63.2% / 49.9% |

The equal-date ranking differs from the pooled count. Development
shape / tempo / latest hits were 8 / 12 / 13 on 2 March (17 cases),
2 / 3 / 2 on 19 March (3), and 1 / 0 / 1 on 26 March (1).
Omitting 26 March flips the shape advantage over tempo from
+14.4 to −28.4 percentage points. Removing any one contributing date
never gives shape an advantage over repeating the latest. Rotating
A's shape one position within REC ties actual shape on the primary
metric. On 19 movable cases each scores 9 hits. Keeping 17 disjoint
cases still puts latest ahead (92.9% versus 66.7%, equal dates).

On the **ten disagreements**, shape selected older on seven and
was correct once. When it selected latest it was correct twice in
three. All three later cases came from different dates (1 April,
7 April 2015 and 12 April 2016). Both later disagreements favored
tempo and latest. The minimum was 30 cases on four dates with 12
disagreements on three. No development A passed the second-tag proxy. No
development disagreement survived requiring all four series to
be adjacent. None of the 21 had a close match to either B shape
and either B span simultaneously under the added proximity check.

| Mean absolute span error in ms, equal dates | Shape | Tempo | Latest | Older | Habit | Rotated shape | A directly | Midpoint |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Development | 60.68 | 55.76 | 50.48 | 98.08 | 76.84 | 57.04 | 283.49 | 72.10 |
| Later | 99.73 | 74.32 | 92.88 | 99.73 | 74.32 | 99.73 | 198.75 | 90.83 |
| Birth | 127.35 | 113.38 | 137.75 | 134.74 | 109.79 | 129.77 | 133.30 | 118.34 |

## A timing check in the birth recording

All 17 S05 segments cover a single encounter on 8 July 2023.
After scoring we reproduced the [T-88 correction](../failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test).
With times rounded to nanoseconds and touching endpoints counted as
overlap, the timing rule reconstructs all 5,731 `SegmentWhale` labels.
A and B here refer only to distinct numbers. The original “habit”
control is a median across openings with the same number. We withdraw
the interpretation of that median as one animal’s history in S05.
The S19A tag results and all scores are unchanged.

On 129 disagreements, **tempo scored 80 against shape's 49**.
Yet choosing the span closest to the median of up to five recent
valid openings with B’s label gave 79 hits, with smaller absolute error (103.67
versus 105.20 ms). Repeating the latest gave 59. Counts in the two
directions were 27 shape versus 37 tempo when shape selected older,
and 22 versus 43 when shape selected latest.

Across all 383 the tempo choice beat habit 242 to 237. On 143
head-to-head disagreements the split was 74 to 69. The lead remained
0.5–4.2 percentage points on omitting each recording segment, but
requiring 250 ms before the next B mark left an exact tie at 212/342.
A one-place tempo rotation gave 227, with 235.09 expected across
all nonzero cyclic positions within each segment. This diagnostic
uses later utterances and gives no significance test. Only one
quadruple met the extra adjacency check. On 53 close matches, shape
scored 25, tempo 31 and habit 32. On 235 disjoint cases the respective
accuracies were 55.3%, 60.9% and 60.0%. These scores cannot test
whether one whale influenced another.

## Coverage, roles and uncertainty

| Sequential filter | Development | Later | Birth |
|---|---:|---:|---:|
| REC segments / series / marked clicks | 99 / 2423 / 13938 | 50 / 483 / 2717 | 17 / 5731 / 31367 |
| Candidate C | 848 | 198 | 5731 |
| Insufficient history | 72 | 36 | 110 |
| Spacing | 62 | 4 | 551 |
| Prior quality | 137 | 35 | 588 |
| Insufficient contrast | 452 | 109 | 1855 |
| No qualifying A | 32 | 5 | 582 |
| B already starting | 59 | 6 | 1505 |
| Ambiguous A | 4 | 0 | 51 |
| No observed timely return | 8 | 0 | 72 |
| Return quality | 1 | 0 | 32 |
| Shared prefix | 0 | 0 | 2 |
| Scored | 21 | 3 | 383 |

Of seven dates per S19A panel, three each had cases, in five and
three REC segments respectively. A post hoc order check found a new
start between A's third click and N on 4/21, 0/3 and 272/383 cases.
A's marked series itself extended to or beyond N's start in 1, 1
and 49 cases respectively. The target is B’s next opening when
measurable, often in a crowd. The adjacency check additionally
requires P and N starts within 10 seconds either side of C's start.

Use the [frozen filters](../../experiments/dialogue-return/plan.md), including the cross-tag credit,
pulse and suspected release screens. The habit comparator uses the
latest up to five complete B openings through C, skipping openings
with disputed credit or pulse conflicts. Ties in control choices favor
C. The 250 ms guard cannot bound travel time without locations.
Roles can pool animals. As [T-129](role-free.md) illustrates,
timing-dependent role assignment can itself bias timing comparisons. No matching duration or similarity establishes
a direct sound path or reception. Follow-up and quality screening are
retrospective. These are conditional choices given a marked return.
Silence, intention and memory cannot be inferred. For a stronger test
seek independently localized consecutive exchanges from multiple
encounters in which shape and tempo genuinely conflict. Compare to B's
own history and a time-shifted local context before interpreting any
association as conversational.

## Reproduce

From the repository root set `S19` and `S05` to the external retagged
`dswp-2014-2016-retagged-maor-2025.csv` and `Haifa_annotations.csv` paths. Tested with Python 3.14.7 standard library. The main script
verifies the SHA-256 digests.

```sh
D=experiments/dialogue-return
python3 -I experiments/birth_labels.py "$S05"
python3 -I "$D/return.py" "$S19" --birth "$S05"
python3 -I "$D/return.py" "$S19" --birth "$S05" --details |
  python3 -I "$D/check.py" "$S19" "$S05"
```

[Main calculation](../../experiments/dialogue-return/return.py) prints all omission scores and, with
`--details`, P, C, A, N source rows including the header. Each case
then reports disagreement, whether N, shape and tempo favor older,
hits for shape, tempo and latest, and cross-tag support.
[Recount](../../experiments/dialogue-return/check.py) rereads the source rows and checks the choices
by midpoint signs. All 407 selected cases agreed, as did the shifted
birth counts. The recount shares selected row numbers and does not
independently verify selection.

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant (2026), Dominica Sperm Whale Project. Use the
  pinned retagged CSV, start, intervals, roles, tags and REC only.
  No separate dataset license assumed.
- [S05](../../SOURCES.md#s05-birth-encounter), Aluma et al., Project
  CETI, Dominica Sperm Whale Project and Haifa annotators. Original
  Haifa CSV, 17 recording segments, local labels and intervals.
  Article CC BY-NC-ND 4.0. No third-party data redistributed.
