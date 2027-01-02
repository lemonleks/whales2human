# Can both call orders be compared during one submergence?

**Only one tag on one date supplies disjoint comparisons in both orders.
Even there the two orders always come from different submergences.**
On 26 March 2015, every one of 6,812 ways to choose two such pairs
includes a return to within 1.18 m of the surface. These are overlapping
choices on one record.

T-5072 · [#5532](https://github.com/DenisSergeevitch/whales2human/pull/5532)
· @uson1x with OpenAI Codex · 1 January 2027 · exploratory audit on reused
Dominica tags. [First commit](https://github.com/uson1x/whales2human/blob/d3b3c34eb58cf1bf5ba1331ff0571893e1bbe363/experiments/still-dive-order/plan.md)
· [plan](plan.md) · [results](result.txt) · [recount](check.txt) ·
[movement guide](../../theories/current/listener-summary.md)

## Why order matters

Take a tag that stayed within a two-metre band for 30 seconds. At the end
of a coda, project the last 30 seconds of depth change forward another 30.
A positive residual means the tag ended deeper than projected, even if
it rose. Compare two codas on that tag. **R** is the residual after the
one labelled as another whale's (0) minus that after the one labelled as
the wearer's (1).

We recovered [#5159's 15 pairs](../../theories/failed/still-bouts.md)
and **+2.677 m**. In 12 pairs the other label came first. Only **3 of 15**
had continuous coverage at depths of at least 10 m between the two ends.
In all three the other label came first. Their R values were +12.390,
+1.219 and −0.283 m (lines 664/691, 1561/1575 and 1991/2022). Eleven
pairs had an intervening shallower reading on a covered interval. One
crossed a masked interval on sw078a and also had valid shallower readings.

If we require the tag to stay submerged until the later call, an early
rise can disqualify the first call. The second call faces no such
restriction. Can we see both orders on the same tag?

## How many comparisons fit?

Start again with all 232 other and 96 wearer ends with still history
and follow-up. Pair opposite labels whose depths at coda end differ by at most 20 m.
Separate **every** selected end on a tag by at least 60 s. A balanced
selection has equally many pairs of each order on each tag. Maximize
pair counts separately per tag. We let counts and total mismatches vary,
so these are different selections from [#5300](../../theories/failed/still-matches.md).

| Requirement | Maximum pairs | Dates | Balanced pairs | Balanced dates |
| --- | ---: | ---: | ---: | ---: |
| Allow different submergences | 15 | 5 | 12 | 3 |
| Each pair within one submergence | 10 | 5 | 6 | 1 |
| Also stay at least 10 m deep through both outcomes | 8 | 4 | 4 | 1 |
| Instead remove flagged marks and views | 9 | 4 | 6 | 1 |

**The planned four-date benchmark was unreachable even without a bridge.**
The useful comparison is the drop from three dates to one. On 2 March
all 21 same-submergence candidates had label 0 first. On 31 March there
were 28 with 0 first and 11 with 1 first, but none of the 308 combinations
met spacing. Only sw085a on 26 March supplied disjoint opposite orders.
Removing that date leaves none.

## What can change sign?

Each range spans **all maximum selections** under that row's rules. It
measures sensitivity to matching, not sampling uncertainty. Average
within tag, then within date, then across dates. The three balanced rows
below all use only 26 March.

| Comparison | Pairs | Mean R (m) |
| --- | ---: | ---: |
| Same submergence, order free | 10 | +1.193 to +5.656 |
| Omit 2 March from that row | 9 | −1.573 to +3.431 |
| Same submergence, balanced | 6 | +0.509 to +3.199 |
| Balanced through both outcomes | 4 | **−0.256 to +2.623** |
| Balanced after flagged ends removed | 6 | +0.737 to +3.134 |

For the six balanced pairs the earlier minus later residual averaged
+2.047 to +4.738 m. [Post-score checks](diagnostic.md) split R by order.
With 0 first the range was +4.505 to +5.988 m, with 1 first −3.487 to
+0.410 m. These extrema can come from different selections.

Every one of the 774,960 balanced six-pair selections needs lines
**1779/1805** (+8.746 m). The tag goes shallower than 10 m within 30 s
after 1805. Forbid only that pair and the maximum balanced size falls
to four, with R from −2.838 to +3.154 m. Requiring both follow-ups to
stay submerged also permits both signs. For example, 1537/1551,
1586/1580, 1696/1719 and 1920/1901 give −0.256 m.

The [independent count](check.txt) found 34 × 374 possible pair choices
before cross-pair spacing on sw085a. All 6,812 surviving spans spent
**at least 391.8 s in total** shallower than 10 m. A brief threshold
crossing alone cannot explain the separation.

## Limits and next test

This is retrospective selection on pressure, including the earlier
outcome. Balancing order still leaves different dive stages, elapsed times
and shared activity. [Caller labels](../../theories/current/caller-label-summary.md)
can track loudness. No direct path, caller identity, listener hearing
or precise arrival was verified. The original two-metre forecast still
lost 36 of 38 cases. This audit cannot rule out a response.

On new synchronized tags, choose comparisons from pre-arrival movement
and dive stage with independently assigned callers. Keep the next 30 s
even if the whale surfaces or there is no later call. Verify coverage
in both orders across encounters before testing a listener effect.

## Repeat

From the repository root with Python 3.11.9, NumPy 2.2.2 and SciPy 1.13.1
as tested, set `D` to the [external data directory](../still-bouts/README.md#inputs).
Use the [23 file hashes](../still-matches/inputs.sha256) and
[repository pins](../still-matches/repo.sha256). No manual selections.

```sh
set -eo pipefail
s=experiments/still-dive-order
python3 -IB "$s/test.py"
python3 -IB "$s/score.py" "$D" | diff -u "$s/result.txt" -
python3 -IB "$s/check.py" "$D" | diff -u "$s/check.txt" -
```

Expect three tests and empty diffs in the tested environment. Tied
witnesses may differ across solvers. Compare capacities and extrema.
[score.py](score.py) uses @khakhulin's [pool](../still-matches/pool.py)
and binary optimization with one selected endpoint per half-open 60 s window. In [result.txt](result.txt), `candidate` counts overlapping
choices by order, `max` and `witness` give 0/1 CSV lines (header 1),
witness sums are integer micrometres, and `range` gives bounds in metres.
`any` allows different dives, `same` uses the bridge, `extended` adds
follow-up, `clear` removes flagged ends, and `free` leaves order unrestricted.

[check.py](check.py) uses [the separate raw reader](../still-matches/audit.py)
and counts interruptions to assign submergences. It verifies the saved
witnesses. For bridged pairs it counts selections by taking or skipping
each pair and removing conflicts, retaining exact bounds by order counts.
Without the bridge it checks the [spacing ceiling](../still-bouts/challenge.md)
and explicit witnesses. Codex implemented both paths. This repeats
arithmetic on the same recordings.

The Dominica Sperm Whale Project collected the records. We used
[Assayag, Gero, Paradise and Diamant's S19A](../../SOURCES.md#s19a-retagged-deployment)
2026 reannotation at aab40e2 (separate data terms unclear, link only)
and [Jacobs et al.'s S06](../../SOURCES.md#s06-depth-and-posture)
2024 v2 pressure and sample rates (CC BY 4.0).
Credit @a-sido and @stanislavliepa for the screens, @TeaOwl for the
[10 m comparison](../still-reference/README.md), @sergey-nechaev and
contributors for [attachment](../behaviour-labels/deployments.csv),
[pressure faults](../../tools/s06.md) and
[S5064R](../../SOURCES.md#s5064r-s19a-repair-list).
[Shared clicks](../../tools/shared-clicks.csv) and
[duplicate views](../../tools/coda-pairs.md) flag additional exclusions.
All 22 tag views over 14 dates are listed in [result.txt](result.txt).
No source rows, recordings or new independent encounters are included.
