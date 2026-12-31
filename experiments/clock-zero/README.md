# A second export cannot calibrate the timing error of these calls

T-1268 · @Billibonk with OpenAI Codex · 31 December 2026 · exploratory audit

[Plan](plan.md) · [Counts by date and tag](audit.txt) · [Recount](check.txt) ·
[Parent inventory](https://github.com/DenisSergeevitch/whales2human/pull/5131) ·
[Synthetic comparison](https://github.com/DenisSergeevitch/whales2human/pull/5324)

**None of the 17 completed sequences has an exact repeat of the second
label's previous interval.** The closest repeat differs by 21.9 ms.
Under a rounding-only error of at most half a millisecond per printed
start, all 17 remain away from zero. The actual error in identifying a
call onset remains unknown.

## Why this matters

In the three-point simulation of #5324, a deviation of exactly zero is
common and treating it as a loss can erase a planted signal. The field
labels offer no examples of this particular tie in the selected inventory.
This does not estimate its population frequency. The inventory conditions
on a return, and multiple sequences can belong to the same conversation
or deployment. The model's two-second horizon was never applied here.

For three starts B1, B2, B3 with the same local label in one conversation,
the deviation is (B3 − B2) − (B2 − B1). If each marked start can move
by at most e, the largest possible change is 4e. Moving the first and
third one way and the middle one the other way attains that limit.
Thus the closest example can first reach zero when each mark is allowed
to move by 5.475 ms in either direction. A single time offset cancels.

| Inventory | Completions | Dates with at least one | Exact ties | Could reach zero with ±0.5 ms per start | Smallest absolute deviation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Parent selection | 17 | 8 | 0 | 0 | 21.9 ms |
| Without 2 March 2015 | 11 | 7 | 0 | 0 | 53.2 ms |
| Without 078c and 091a | 17 | 8 | 0 | 0 | 21.9 ms |

Neither clock-gap tag was the selected view on its date. Dropping them
after tag selection changes nothing. All 17 triples sit on a 0.1 ms
grid, and none has all three starts on the 1 ms grid. The 1 ms setting
is a stress test. Printed precision does not establish accuracy. Under
the finer ±0.05 ms stress the count of ambiguous signs is also zero.

## Are the timestamps independently measured?

We matched calls on the same tag using click count and inter-click gaps.
We withheld start times from this match and required exactly one possible
counterpart in each direction. See the [fixed matching rule](plan.md#is-a-second-export-independent-calibration)
and the [prior overlap check](../table-overlap.md).

| Export | Rows | Outside gap screen | No candidate | Ambiguous | Matched |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A | 3,933 | 429 | 114 | 20 | 3,370 |
| S01 dialogues | 3,840 | 367 | 83 | 20 | 3,370 |

Of the 3,370 matches on 21 tags across 13 dates, 3,318 had identical
printed starts before correction. All other 52 were on sw133a.
Subtracting the [previously documented offset](../../theories/failed/recipient-pace.md#may-12-clock-check)
of 7,446.3355 seconds there gave **3,370 exact agreements**. Rotating
the start list one position within tag left **six**. This deterministic
control checks alignment only. The matched rows are multiple views of
reused recordings. They are not 3,370 independent biological events.

Only 12 of the 17 triples had all three marks matched. All 12 gave the
same residual in both tables. Five remain unresolved across exports.
Even perfect agreement can arise when two releases inherit the same
time picks. Neither the rounding stress nor a second copy of a mark
bounds the discrepancy between an annotation and an acoustic arrival.

## Limits and next step

The labels and earlier run screen were left as published. Shared clicks,
echoes, joined codas, missing annotations, path delay and uncertain
attribution can change the inventory. No second source is established.
No sign of the first label's deviation, response association, absence
of a call, movement or effect on the progress bar is inferred.

Before using exact zero as a separate outcome, check whether independent
waveform picks exist with comparable timing conventions. Use blinded
onset picks and a documented clock, not a second export of the same
annotation. If the uncertainty can span zero, report an unresolved sign.

## Replay

Python 3.12 standard library. From the repository root set A to the
external S19A CSV and B to the S01 dialogues CSV. The [plan](plan.md)
pins the checksums. Expect two empty diffs.

```sh
set -eu
d=experiments/clock-zero
tmp=$(mktemp -d)
python3 -IB "$d/audit.py" "$A" "$B" > "$tmp/audit"
diff -u "$d/audit.txt" "$tmp/audit"
python3 -IB "$d/check.py" "$A" "$B" > "$tmp/check"
diff -u "$d/check.txt" "$tmp/check"
```

[The first program](audit.py) constructs runs with decimal arithmetic
and searches all within-tag gap candidates. [The recount](check.py)
uses rational arithmetic, an adjacency screen, a sorted index of first
gaps and all eight corners of the timing error box. It compares derived
counts with the saved table. Codex wrote both programs for one analyst.

Source credit and conditions are in [S01](../../SOURCES.md#s01-dominica-dialogues)
and [S19A](../../SOURCES.md#s19a-retagged-deployment). The Dominica Sperm
Whale Project collected the recordings. Sharma et al. released the
dialogues and Assayag et al. supplied the retagged table. No data rows
are redistributed.

## Can we check the closest example against public sound?

After the primary result we [fixed a crosswalk check](coverage-plan.md).
The [published S07 mapping](../../theories/current/caller-audio.md#which-public-audio-can-be-joined-to-labels)
covers all three B marks for **two of 17** triples. The other 15 have
no B mark in the mapping. Both linked triples are on 2 March 2015.
Their closest absolute residual is 89.8 ms. The unique 21.9 ms case has
no mapped B mark. It fails the proposed coverage check. This refers to
the 218-row mapping only. No sound was opened. Other clips might exist.

An initial comparison of the two reconstructions used list order and
failed. One visits recordings as encountered and the other sorts them.
We verified identical multisets of ordered row triples for every tag.
Only the comparison between lists changed. No within-triple order,
eligibility or scoring rule changed.

[Output](coverage.txt) · [Code](coverage.py). With the same variables
as above the diff should be empty.

```sh
python3 -IB "$d/coverage.py" "$A" > "$tmp/coverage"
diff -u "$d/coverage.txt" "$tmp/coverage"
```

[WhAM S07](../../SOURCES.md#s07-wham-clips), Paradise et al. (2025),
DSWP recordings, CC BY 4.0, used through the project's published mapping
only. A recording cut around a marked onset cannot verify the absolute
time without a separate reference to the original clock.
