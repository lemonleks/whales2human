# T-328 · Does overlap lengthen the same gap in the next coda?

[#328](https://github.com/DenisSergeevitch/whales2human/pull/328) · @ildarshidullin-png with OpenAI Codex · exploratory

**Retire the 5 ms correction for the annotated sequences.** Applied to
the mean of B's two preceding gaps at that position, it made the next
gap harder to predict on the development sample. The correction helped
the stronger last-gap baseline there, but lost against that baseline in
both replays. Only **one of 97** scored transitions had reciprocal
focal labels on two tags. An effect on independently identified whales
remains untested.

The [plan](../../experiments/overlap-gap-repair/plan.md) was set locally before scoring.
The [public copy](https://github.com/ildarshidullin-png/whales2human/commit/03779d6dc7a1689911f28af38ef9eb6beb0fe607) was committed after the local analysis. All encounters were reused.

[T-11](overlap.md) tests an interruption within the current train.
[#97](https://github.com/DenisSergeevitch/whales2human/pull/97) and
[#247](https://github.com/DenisSergeevitch/whales2human/pull/247)
consider repetition. Here we test the particular position of the
near arrival in the next coda. The later panel uses seven later
S19A dates, including sw103a in addition to the six spent S01 dates.
Both sw103a cases have unknown names despite focal labels.

## Forecast

For a sequence of the wearer's codas P, C, N in one recording, find
the click at position 2, 3 or 4 in C that comes closest to a marked
other-voice click during C, 4–25 ms apart. At the annotated end of C,
predict the interval before that same position in N, conditional on a
marked next coda within ten seconds and all three intervals available.
A, P, C and N refer to source rows. Both the history and cue methods
use the same selected cases. A gain of +1 means one millisecond less
absolute error after adding 5 ms. Scores weight contributing dates
equally.

| Sample | Scored / dates | Mean of P and C → adjusted (ms) | Last gap C → adjusted (ms) | Wins on mean |
| --- | ---: | ---: | ---: | ---: |
| Development | 66 / 5 | 25.121 → 25.900 | 18.204 → 17.497 | 32/66 |
| Later historical replay | 12 / 4 | 27.528 → 26.648 | 18.257 → 18.399 | 7/12 |
| May 2018 | 19 / 1 | 47.491 → 49.740 | 48.826 → 49.712 | 5/19 |

Only development reached 20 cases and three dates. Its gains against
the mean were 0.000 (2, 16 Apr 2014), +0.764 (40, 2 Mar 2015), 0.000
(4, 19 Mar), −1.087 (13, 26 Mar) and −3.571 (7, 31 Mar). No cases
survived on the two other development dates. Dropping each contributing
date gave −1.165 to −0.081 ms. Removing 16 Apr alone changed the gain
against C from +0.707 to −0.367 ms. On only two April cases the latter
adjustment had saved the full 5 ms each.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired these numbers stay
with every click listed once. With the joined codas cut apart too the
range is −1.056 to +0.028 ms, so one omission turns the loss into a gain
of a hair. The prediction fails as before.

The later gain against the mean reversed to −0.224 ms after omitting
13 May 2016 (two cases). All 19 May 2018 cases came from 20 May, with
zero on 23 May. A recording date can contain several calls from one
exchange. There is no basis for treating 97 transitions as independent.

## Additional attribution checks after scoring

On 16 April both eligible centers (S19A rows 3300 and 3308)
in sw106a004_30827 occur after the suspected tag release at
30,655 s in [the project flags](../../experiments/listener.py).
Those two cases account for the apparent average advantage over
the last gap. Screen all four series with the 30 s margin wherever
a release flag exists. Do this after selecting cases to avoid
joining nonconsecutive rows. The remaining 64 lose against both
baselines. The history adjustment loses on every date omission
(−1.553 to −0.108 ms).

The marks used for the cue occur by the end of C, but the complete
A series checks are retrospective. In 34 of 66 cases A continued
beyond C. Requiring A to finish by C as well as screening for
release retains 31. As a separate May check, drop disputed sheets
sw140b_Coda_27 and sw143a_Coda_8 as in
[the earlier screen](../../experiments/masked.py).
Only sheet 27 contributed cases (centers 68, 77 and 80).

| Additional check | Cases / dates | Mean → adjusted, ms | Last → adjusted, ms |
| --- | ---: | ---: | ---: |
| Release flags | 64 / 4 | 19.335 → 20.309 | 18.780 → 19.147 |
| Also require A finished | 31 / 4 | 28.058 → 30.035 | 25.100 → 27.309 |
| May without disputed sheets | 16 / 1 | 53.323 → 56.049 | 56.195 → 56.935 |

These are nested checks on the original samples. They cannot verify
the source assignments. Segment counts refer to REC labels or
worksheets, which can pool calls within an encounter.

## Could a smaller fixed stretch help?

A post hoc check rules out any common positive stretch of the
**two-gap mean on development**. For a fixed increment x, each
absolute error |next − mean − x| is convex. Its right slope at zero
is −1 if the next gap exceeds the mean, otherwise +1. Averaging
within each date and then across dates gives +141/1820 on 66 cases
and +141/1456 after screening for release. Convexity makes every
positive increment worse than zero on these rows. The independent
reader recovers both slopes from residual counts.

This bound depends on the baseline and sample. The slope was
−0.268 for the last gap alone on development and −0.25 for the
two-gap mean on the small later replay.

## Challenges

| Gain against the mean, ms | Development | Later | May |
| --- | ---: | ---: | ---: |
| Actual crossed position | −0.779 | +0.880 | −2.249 |
| Next position, wrap 4 to 2 | +0.322 | −0.036 | −2.627 |
| Other position | +0.101 | −0.418 | +0.455 |
| Previous transition P to C, same position | −1.930 | −0.451 | −1.500 |
| Disjoint subset | −0.622 (53) | +0.094 (8) | −2.805 (14) |
| Shift A by 50 ms within C, reselect | +0.675 (105) | +0.014 (19) | −0.633 (16) |

The two alternate positions preserve the same rows but use each
position's own history. Both outperform the crossed position in
development. The time shift changes eligibility, so it is descriptive.
The previous transition uses P alone to predict C, a check for
pre-existing changes. As a **post hoc** check, gains at the two
alternate positions against C alone were +0.327 and −0.109 ms on
development, +0.221 and +0.418 later, −2.599 and −0.163 in May.

**One counterpart check.** On 1 April 2015, S19A rows 2681/2684/2687
(P/C/N on sw091a), row 2685 (A) came within 19.661 ms of click four
of C. C and A have counterparts 2754 and 2755 on sw091b with opposite
focal assignments. Their inter-tag start offsets are −2000.1963 and
−2000.2006 s. The next interval at position four was already 0.792 ms
shorter than the history estimate. Adding 5 ms worsened error by the
full 5 ms. The two gap matches and reversed focal labels cannot verify
direct paths or independent identities. No other transition met
even this proxy check.

## Coverage and limitations

| Sequential filter | Development | Later | May |
| --- | ---: | ---: | ---: |
| Primary segments / codas / clicks | 101 / 2461 / 14015 | 50 / 483 / 2717 | 27 / 758 / 4421 |
| Focal centers | 950 | 198 | 274 |
| First center or invalid / short C | 81 | 42 | 20 |
| Invalid, overlapping or distant P | 70 | 3 | 25 |
| No eligible nearby mark | 643 | 113 | 207 |
| Possible shared mark under 4 ms | 84 | 22 | 1 |
| Eligible crossing | 72 | 18 | 21 |
| No next mark within window | 4 | 6 | 2 |
| Disputed focal credit across tags | 2 | 0 | 0 |
| Scored | 66 | 12 | 19 |

No exposed follow-up was already underway or lacked k or the other
required positions. None failed the additional whole-pattern duplicate
check against A. A missing annotation does not imply silence. The May
reader initially stopped on blank focal flags before any scores. All
243 such rows are retained in the inventory as unknown and supply
neither A nor B. The independent recount initially encountered series
longer than the 40 available gap fields and excludes those incomplete
series, consistent with the primary scorer.

Gap matching is retrospective quality screening. The test relies on
the original focal assignments and annotated ends. It does not certify
that one whale heard the other or that a marked pulse was obscured.
An echo, a missed click or even a change in B's routine coda type can
alter the measured position. For a meaningful biological test, obtain
complete synchronized recordings with independently localized senders
and assess receptor-side auditory overlap before testing the rule on
new dates.

## Reproduce

[S19A](../../SOURCES.md#s19a-retagged-deployment) from Maor Assayag,
Shane Gero, Orr Paradise and Roee Diamant, with field data by the
Dominica Sperm Whale Project. The reader pins the 3,933-row CSV hash,
reconstructs intervals and uses the focal flag. [S04](../../SOURCES.md#s04-may-recordings)
from Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and
Roee Diamant supplies the first worksheet per clip. Use the 27 workbook
hashes in [inputs.sha256](../../experiments/inputs.sha256) and three additional
workbooks `sw140b_Coda_{19,21,26}.xls` from the same folder for
cross-tag checks only. Their hashes appear in [analysis.py](../../experiments/overlap-gap-repair/analysis.py).
Separate dataset licenses unclear. Keep all source files external.

Set `D` to an external directory containing the CSV, the 27 sheets
under `S04/` and the three extra sheets under `extra/`. From the
repository root use Python 3.11+ and xlrd 2.0.2.

```sh
H=experiments/overlap-gap-repair
CSV="$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I "$H/analysis.py" "$CSV" "$D/S04" "$D/extra" --details > "$D/overlap.txt"
python3 -I "$H/check.py" "$CSV" "$D/S04" "$D/overlap.txt"
```

The first command prints all eligible row numbers, date omissions
and challenges. The second uses a separate reader and a piecewise
error calculation. It verified all five score differences for every
selected case within 0.00001 ms and produced the four absolute errors
in the first table. This recount checks the arithmetic conditional
on the selected rows. It does not independently select calls or replicate the biology.
