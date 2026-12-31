# How far would the middle click have to move?

T02 · [#3391](https://github.com/DenisSergeevitch/whales2human/pull/3391) ·
26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

[Plan](plan.md) · [Scores, exclusions and misses](output.txt) ·
[Independent calculation](check.txt) · [Shared rhythm](../../theories/current/shared-rhythm.md)

**One millisecond per opening could not save the forecast.** At
A’s third marked click, would the next listed voice be B or C? [#2102](../who-next/README.md) favored the one whose first two
gaps went in the same order as A's. We recovered 40 hits in 87 choices
against 57 for simply picking the more recent voice. On all 182 scores
including 95 unchanged probabilities, adding the cue raised equal-group
Brier loss from 0.175442 to 0.185942. Reversing the cue gave 0.186515.

Could imprecise placement of click two explain the loss? In a hindsight
test we let each mark move its middle click earlier or later while
keeping the first and third clicks fixed. We gave the scorer the
answers and let it choose the most favorable shifts. At 1 ms, 31 of 182 votes
could change, including changes to or from abstaining. Even its
best possible gain was **−0.007910**, short of the planned +0.005.
That radius tests the scale of the original 2 ms gap-difference screen.
It is a hypothetical error budget.

| View | Scores / groups | Gain as marked | Worst to best at 1 ms | First radius reaching +0.005 | Best gain 1 µs below → at radius |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 | 182 / 8 | −0.010500 | −0.029982 to −0.007910 | 1,638 µs | −0.000504 → +0.006311 |
| S01 without 061b | 34 / 7 | −0.010282 | −0.031663 to −0.008077 | 1,638 µs | −0.000133 → +0.007655 |
| S19A | 175 / 7 | −0.033111 | −0.034193 to −0.030225 | 3,825 µs | +0.001881 → +0.007229 |
| S19A without 061b | 31 / 6 | −0.037436 | −0.037436 to −0.034976 | 3,901 µs | +0.004336 → +0.011683 |

The best S01 gain at 1 ms ranged from −0.030422 to +0.001094
over single-group omissions. Moving every middle click earlier or
later by 1 ms gave −0.010753 or −0.027167. Allowing different
corrections to the very same mark in different choices gave −0.007336.
On S19A's 061b alone that shortcut changed the sign of the best
gain from −0.001722 to +0.003000. These ranges measure sensitivity.
They give no sampling confidence or evidence that these errors occurred.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the shortcut
changes the gain from −0.0030 to +0.0016. With the joined codas cut
apart too it is −0.0067 to −0.0021, with no change of sign.

## Two choices can turn on one mark

The following examples were traced **after scoring**. On 10 April
2015 only S01 row 3015 in the scored triples gains a new possible
sign at 1,638 µs. Its gap difference is −3,275 µs. Moving click two
later by 1,638 µs adds twice that shift to the difference, making it
+1 µs. As A it now favors B instead of C. As the recent B at row
3016 it enables a second vote for B. Both actual next labels were B.
The jump in the upper bound also uses favorable choices elsewhere.
This single change alone would add 0.006815 to the original gain,
leaving it negative.

Conversely, 24 April 2016 contributed only two S01 scores. Both
successful votes (3368 and 3369) depended on row 3366 as the older
voice. Moving its second click later by just 130 µs silences both
votes. S19A has no scores on that date. Different coverage and
weighting can matter even when the underlying encounters overlap.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired S19A has the same
two scores on 24 April 2016. The two tables now agree: as marked the
gain in S19A is −0.0104 instead of −0.0331 (S01 −0.0105), and the first
radius that reaches +0.005 is 1,638 µs instead of 3,825 µs, as in S01.
The answer above stays.

## What was checked

The [frozen method](plan.md) retains the caller's recent followers
and both alternatives' activity in the same 30 s history. From 3,083
S01 starts, 307 issued a forecast. The immediate next start was missing
within eight seconds on 16, too early on 16, a repeat on 69 and another
role on 24. S19A gave 298 issues from 3,051 starts and excluded 16,
16, 66 and 25 respectively. Neither export had a tied next start. The scored triples used
322 distinct S01 openings (966 annotated click positions) and 310 S19A
openings (930 positions). Some positions may share acoustic peaks.
In [output](output.txt), +1 favors B, −1 favors C and 0 keeps history.
Misses give A, B, C and outcome row numbers with header 1. The first
three loss columns give history, updated and reversed error. Remaining
columns give gains, with positive values better.

[The scorer](audit.py) reuses the original selection and history.
For each opening, endpoint shifts give the extreme attainable signs.
Equality also requires the midpoint to be an integer microsecond.
For each triple, keep the best accumulated gain for each combination
of signs still needed later. Two histories agreeing on those signs
have exactly the same future options. This gives exact extrema with
one sign per row. Larger radii retain every earlier option, so binary
search locates the first crossing of the numerical gate.

[The check](check.py) uses [the separate rational CSV reconstruction](../who-next/verify.py)
and its tests that remove later marks at each forecast. It enumerates
integer click positions, then all joint signs in each connected set
of variable rows. It checks both extrema by group at 1 ms and on
both sides of each reported crossing. An initial list comparison
failed because one reader sorts RECs and one visits them in file
order. Matching triples with odds and outcomes irrespective of
iteration order resolved it. No choice or score changed. Codex
designed and ran both calculations on the same files.

## Coverage and replay

Shane Gero and the Dominica Sperm Whale Project collected and originally
annotated the recordings. [Sharma et al. 2024, Project CETI, S01](../../SOURCES.md#s01-dominica-dialogues)
at 7228c8e (Zenodo copy CC BY 4.0) and [Assayag et al. 2026, S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2 (separate data terms unclear) cover overlapping encounters.
See the [date and deployment list](plan.md#fixed-forecasts) and
[versions and hashes](../who-next/inputs.tsv). All dates were previously used.
Only derived scores and row locators are included.

We conditioned on a qualifying next mark. The 100 ms delay is on
one recorder's annotation clock with zero added offset. No waveform
sample rate, drift, filtering, masking, direct path or travel time
was established here. An onset at the third click blocks issue.
Retrospective roles and segmentation can use later information.
Shared clicks, echoes or mixed voices, particularly on 061b, could
change who qualifies. Movement, range and exposure were unavailable.
No inference about hearing, silence or absent responses follows.
For a fresh test, independently locate all three whales, time arrivals,
record earlier movement and cover every outcome. Have blinded readers
re-mark complete openings, including the endpoints.

From the repository root with Bash, curl and Python 3.11+ standard library,
use a new external directory or skip the first three lines if the named
files are already there. Both commands verify both hashes before scoring.

```bash
D="$(mktemp -d)"
while read -r sha name url; do curl -fsSL "$url" -o "$D/$name" || exit 1
done < experiments/who-next/inputs.tsv
set -o pipefail
python3 -I -B experiments/trio-middle/audit.py "$D" | diff -u experiments/trio-middle/output.txt -
python3 -I -B experiments/trio-middle/check.py "$D" | diff -u experiments/trio-middle/check.txt -
```

Expect two empty diffs.
