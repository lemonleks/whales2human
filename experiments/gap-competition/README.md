# Does a mark from another bearing flag a recoverable gap?

**The advantage depended on one date.** On 28 October only one file pair
and target qualified. Its 75 percentage point difference lifted the eight-date
average from -5.62 to +4.45 points. The [planned](plan.md) stability test
failed. A detector setting can change an apparent interruption even without
an obvious competing mark.

T-4624 / [#5426](https://github.com/DenisSergeevitch/whales2human/pull/5426)
by @TeaOwl with Codex, 31 December 2026. Exploratory measurement check of
[#4624](../across-the-gap/README.md), which already found 424 recoveries
under shorter spacing and seven under a noise clock shift across all gaps.

## What the detector could see

For each five-pulse witness train with four matching flanks at the target,
the parent projected the middle using local timing between instruments.
Of 18,168 unique links, 3,841 had multiple target middles and 12,888 one.
We use the remaining 1,439 gaps. Both later flanks must already be available.
No subsequent observation of a recipient enters the score.

Require a waveform hit at the projection steering along the flanks and none
in reverse. Exclude 267 forward failures and seven dual hits. These searches
share sound and can both be wrong. Within 4 ms either way at 16 kHz the
ordinary detector missed the earlier anchor's six-degree cone by design.
Use the minimum surviving angle rounded to .001 degrees. Of 1,165 brackets,
40 had a mark at least 20 degrees away, 108 had a closer mark and 1,017 had
none. Match the 40 to 189 blanks in 32 file-pair and target combinations.
Set aside the 108 and 828 unmatched blanks. No missing replay fields.

Shortening minimum spacing from 8 to 2 ms returned a mark in the cone
in 12/40 vs 55/189. Moving the noise blocks half a second did so in
0/40 vs 2/189. Subtract these binary outcomes per bracket, average by arm
within combination, then equally over combinations within date and over
dates (UTC file384). This gives 29.93 vs 25.48 percentage points.
Four dates favored the far arm, three opposed it and one tied.
Dropping one date gives -5.62 to +9.85 points for the difference.
These are sensitivity bounds. Recorders can share a sound and dates may
share animals. There is no fitted model or independent validation set.

In pair 28 on target 384, witness middle 2109651 (132.671 degrees) recovered
only with shorter spacing. In the same pair 195563 (91.107 degrees) stayed
missing in both runs. See [each far case and date](result.txt).

## Trying to break the comparison

| Restriction or replacement | Dates | Matched groups | Difference in points |
|---|---:|---:|---:|
| Remove old files from #3326 | 8 | 24 | +2.58 |
| Remove near candidates before centroid cut | 8 | 32 | +4.94 |
| Forward and reverse both miss | 7 | 37 | -4.02 |
| 6 to under 20 degrees vs blank | 8 | 76 | -10.31 |
| At least 40 degrees vs blank | 7 | 16 | -8.32 |
| Target 384 | 6 | 17 | +5.04 |
| Target 705 | 7 | 15 | -7.61 |
| Remove both members of eight overlapping window pairs | 8 | 32 | +4.44 |
| Far vs intermediate directly | 4 | 12 | +22.92 |

Last two rows added during review of the method. Blank pools several
failure stages and can include competition outside the search window.
The direct check requires ordinary survivors in both arms. It favors far
(6/17 vs 2/15 short, neither arm recovered under shift), but selects
different groups and only four dates. It cannot rescue the planned test.
The wide threshold also changes support. No clear angular trend follows.

The waveform probe uses both flank directions while the replay uses the
earlier anchor. Different fits, noise or a split echo could explain the
result. The table cannot show if both marks survived together, separate
callers, establish direct travel to a listener or identify a whale pause.
Next, inject known paired arrivals at fixed relative levels and varying
separations into new array recordings offline and track both outputs.

## Replay

From the repository root with Python 3.11+ and standard library only, run

~~~
python -I experiments/gap-competition/score.py
~~~

Expect [result.txt](result.txt). Each summary gives dates, groups and
two triples (brackets, short, shift), followed by both gains and their
difference with leave-one-date-out ranges. A second Codex instance
independently reproduced the primary and planned stress scores with
rational arithmetic. No manual assignments or audio replay here.

Use @Serouce's [derived tables](../across-the-gap/README.md) at
8cd948a3c76149a620138b87faa073ea23999e91, counts.csv, gates.csv and gaps.csv.
All 128 Blake pairs on nine dates in October and November 2019 overlap
the parent. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI [archive terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
Only derived comparisons and parent row keys shared.
