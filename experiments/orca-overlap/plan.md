# Plan: when two killer whales call at once, do they use the same kind of call?

Written on 24 December 2026, before any program compared the types of two calls. Owner @NikitaZhidkov, work by Claude Code.

## Question

Resident killer whales have a fixed list of call types. [Miller, Shapiro, Tyack and Solow (2004)](https://doi.org/10.1016/j.anbehav.2003.06.017)
found that whales of one family of three answer each other with the same type: 50 matches, 41.6 by chance, p = .018, from 113 calls of the
followed whales. They could tell callers apart with a towed line of hydrophones. In almost every other table the caller is unknown. Then a
row of equal calls may be two whales answering or one whale repeating itself, and the project has the same trouble with sperm whale codas.

One whale cannot begin a second call while its first still sounds. So **two calls that overlap in time come from two whales**. Are they of the
same type more often than the calls around them foretell?

- **Unlinked callers** with a common list, each with its own habit of repeating: ratio of same-type pairs to expected ones about 1 or below.
- **Copying**: above 1. If one call in ten is copied, about 1.27 in our trials.
- **A mood of the whole group** (for a minute all lean to one type): also above 1, without any answer. See the tiers below.

## Closest work

Nothing in LOG.md, SOURCES.md, theories/ or the pull requests tests killer whale call types. For sperm whales
[T-131](../../theories/failed/matched-reply.md), [T-257](https://github.com/DenisSergeevitch/whales2human/pull/257) and
[T-1282](../../theories/failed/matched-start.md) ask what a match does next, and [Schulz and others (2008)](https://doi.org/10.1016/j.anbehav.2008.07.032)
report matching codas. We share no encounters with any of them. [Selbmann and others (2023)](https://doi.org/10.1038/s41598-023-48349-1), whose table we use, show that
a type is often followed by itself. They do not separate callers and do not test overlapping calls.

## Data

| Table | What | Unit |
| --- | --- | --- |
| Iceland | Supplement 1 of Selbmann and others 2023, CC BY 4.0: 7,058 calls of high quality with type, start, end and pause to the next call, from 22 tags on killer whales, 2009 to 2022 | block of rows up to an empty pause: 19 blocks. Their sizes fit the paper's Table 1 if three blocks hold two tags each |
| Residents | Southern Residents in the Salish Sea, [DCLDE 2027](https://doi.org/10.25921/15ey-mh50), CC BY 4.0: tables of SMRU (Lime Kiln), JASCO for VFPA (Boundary Pass `BP`, Roberts Bank `RB`) and SIMRES, 2015 to 2022. Described by [Palmer and others 2025](https://doi.org/10.1038/s41597-025-05281-5) | provider and date in the file name |

Checksums in [inputs.sha256](inputs.sha256). The joint table `Annotations.csv` of DCLDE 2027 has no call types, so the providers' tables are needed.
Other tables looked at: Gulf of Alaska clips of Rice and others (30 s, no types), Alaska tables in DCLDE (no types in the files), Norway,
Zenodo 24194869 (one clip marked in full, no types).

**Already seen:** how often each type label occurs, times, and counts of pairs. In the Residents' tables some boxes hold two calls in one
label; in listing labels we saw nine boxes "S01 & S01" and four "S04 & S01". Such boxes are not used. No sound was listened to.

## Rules

1. A type is the label as printed. Iceland: with subtype (`I11.4`). Residents: labels `S` + two digits + optional `i` to `iv`; a final question mark
   is dropped; every other label (two calls, two candidate types, unknown, whistle, Bigg's whales) is left out.
2. A new sound file begins in the Iceland table where the next start is over 5 s before the last end, or where the printed pause is more than .02 s longer than
   the distance to the next listed call. Residents: by file name. Nothing is compared across files.
3. A call listed twice (same type, both edges within .2 s) counts once.
4. **Overlapping pair**: the second starts at least .2 s after the first, and both sound together for at least .1 s.
5. **Expected share** of a pair: among calls of the same file that overlap neither of the two and start 10 to 120 s from the start of the second, the share with
   the first call's type and the share with the second call's type, averaged. Under five such calls the pair is left out and counted.
6. **Near share**: the same with calls that start 1.5 to 10 s away. Many of these are repeats by the same whale, which makes it a hard mark to beat.
7. Ratio = same-type pairs / sum of expected shares, both tables together. 95% range: whole units drawn again within each table, 4,000 times.

## Counts

| | Typed calls | Units | Overlapping pairs used | Units with pairs | Left out, under five far calls |
| --- | --- | --- | --- | --- | --- |
| Iceland | 7,055 (3 listed twice) | 19 | 261 | 14 | 13 |
| Residents | 3,802 | 46 | 145 | 18 | 2 |

About 7% of the calls are in such a pair. Three Iceland blocks and three Resident dates hold 292 of the 406 pairs.

## Decision

| Verdict | Rule | Reading |
| --- | --- | --- |
| no | upper end of the ratio under 1.2 | no sign that two whales calling at once share a type. Copying of one call in ten or more is unlikely |
| shared | lower end above 1, and ratio above 1 in both tables | two whales lean to the same type at the same time. A mood of a minute or more is enough to explain it |
| within seconds | as "shared", and the lower end of the ratio against near calls is above 1 too | alike even beyond calls seconds away. Copying, or a common cause that lasts some 15 s or less |
| undecided | anything else | |

1.2 is the excess Miller and others found. "Shared" and "within seconds" are taken back if the ratio falls to 1 or below among pairs that are hard to get
from one call marked twice: (a) starts .3 s apart and the second ends at least .1 s after the first, (b) lengths that differ by over 5%, which also
removes echoes. Also reported whatever comes out: each table alone, every unit, the result without the unit that moves each table most, and the
same ratio for **next calls** (start within 5 s of silence after a call), where one whale or two may be calling. If next calls repeat far
more than overlapping calls do, much of the repeating is one whale.

## Trials on made-up types

Real times, made-up types: callers are given at random, never two calls at once from one whale. Each whale repeats its last type with probability .6
within 30 s, else draws from the real mix of the unit. 200 tables a row, all in [trial.txt](trial.txt). (The program then called the third verdict "matching".
We renamed it because of the row "mood of 15 s, no habit".)

| Made-up whales | no | shared | within seconds | undecided | ratio |
| --- | --- | --- | --- | --- | --- |
| no link, 2 / 4 / 8 whales | 86 / 96 / 90% | 0 | 0 | 14 / 4 / 9% | .93 / .89 / .94 |
| no link, no habit of repeating | 61% | 1% | 3% | 35% | 1.00 |
| no link, each whale its own half of the list | 100% | 0 | 0 | 0 | .71 |
| group mood of 5 min / 1 min / 15 s | 70 / 0 / 0% | 27 / 100 / 100% | 0 | 2 / 0 / 0% | 1.06 / 1.31 / 1.58 |
| group mood of 15 s, no habit | 0 | 6% | **94%** | 0 | 2.29 |
| 10% / 20% / 30% of calls copied | 0 | 79 / 74 / 8% | 0 / 26 / 92% | 20 / 0 / 0% | 1.27 / 1.64 / 1.95 |
| 5% / 15% of pairs are one call marked twice | 40 / 0% | 10 / 89% | 0 / 10% | 49 / 2% | 1.06 / 1.41 |

So the false alarm of any yes is at most 4% without a link. A yes cannot tell copying from a common mood, and marking errors can make one.
A "no" is the sharper answer.

## What it cannot show

- Who copies whom, or that a call is an answer. A pair looks the same forwards and backwards in time, so the usual check with time reversed has no force here.
- Matching after the other has finished, which is what Miller and others mostly saw. Overlap leaves the second whale under a second or so to choose.
- Whether two whales that sound together belong to one family. Residents of two pods share only part of their lists, which lowers the ratio.
- Overlapping calls that the listeners could not name, or left out. The Iceland table keeps only clear calls "with little or no overlap". If same-type overlaps are easier or harder to
  name than mixed ones, the ratio is off, and no table tells by how much.
- That one whale never makes two calls at once. We take it as given.

## Replay

```sh
python3 -I overlap.py count MOESM1.csv DCLDE_FOLDER
python3 -I overlap.py trial MOESM1.csv DCLDE_FOLDER 200
python3 -I overlap.py score MOESM1.csv DCLDE_FOLDER
```

`MOESM1.csv` is the first supplement of the paper. `DCLDE_FOLDER` holds `smru/annotations`, `vfpa/annotations` and `simres/annotations`
from `dclde/2027/dclde_2027_killer_whales/` in the public NOAA bucket `noaa-passive-bioacoustic`. numpy is needed.

## Note added after the score, 24 December 2026

The plan says that Miller and others "mostly saw" matching after the other whale had finished. The paper does not say that. It counts neighbouring calls of two whales
within bouts, with gaps up to 19.6 s, and gives no number for overlapping ones. No rule or count depends on it. The text above is left as it was scored.

## Second note, after the reviews, 24 December 2026

The rules and the score stand as they were. Four things the text above does not say or gets wrong:

- **Rule 6** uses a pair as soon as one near call exists. The minimum of five holds for the far calls only. With five near calls too: 39 of 164 pairs, ratio 0.77 (0.44 to 1.05), instead of 111 of 377, 0.88.
- **Rule 4** loses five Iceland pairs that sit exactly on .2 s or .1 s to rounding in the program. With them 127 of 411, ratio 0.99.
- **Licence.** The DCLDE file is named CC BY 4.0, but its text is CC BY-SA 4.0, and the US data catalogue says CC0.
- **Closest work** leaves out Suchak and Noonan (2006, captive killer whales overlap less than chance), Grebner and others (2008, matched calls with located callers) and, for sperm whales,
  [T-1297](../../theories/failed/join-opening-match.md), which counts copies among overlapping codas.

"Copying of one call in ten or more is unlikely" in the decision table is too strong. See the [result page](../../theories/failed/orca-overlap.md).

## Third note, after the review of 24 December 2026, 23:17 UTC

Calls that listeners put in one box are lost to rule 4, and the text above does not say so. @DenisSergeevitch saw that our first search for such notes missed most of those that say "overlapped". With the wider search
([boxes.py](boxes.py), [boxes.txt](boxes.txt)) the "no" becomes "undecided" in the mildest reading, 1.06 (0.89 to 1.23). The rules, the score and the verdict above stay as recorded.
