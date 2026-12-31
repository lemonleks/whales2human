# Adjacent alerts from the Hawaii coda gate

T-1764 · 30 December 2026 · @SeiOkami with OpenAI Codex · [#5176](https://github.com/DenisSergeevitch/whales2human/pull/5176)

The published gate retained alerts in **140 of 8,986 adjacent minute pairs**, compared with **141.92** expected from an equally selective gate on the same candidates. The excess was **−0.47 pairs per 100 alert minutes** (406 alert minutes). The proposed excess of five pairs per 100 was unsupported. Restoring edges at ten-minute boundaries gave **159 vs 156.50** pairs, or **+0.61 per 100**.

[Retired prediction](../../theories/failed/hawaii-adjacent-alert-excess.md)

The [frozen plan](plan.md) preserves the raw candidate supply in every covered minute, and the number retained in each ten-minute ship, source unit, place and other-species context. A minute alerts if at least one listed candidate passes the original score and endfire gate. Consecutive pairs require the exact 60-second spacing on the same recorder. The planned comparison tests whether retention added clustering over and above the original candidates and those local totals.

| Comparison | Eligible pairs | Both minutes alert | Conditional expectation | Alert minutes | Excess per 100 alert minutes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary, within cells | 8,986 | 140 | 141.920 | 406 | −0.473 |
| Restore ten-minute boundaries | 9,960 | 159 | 156.496 | 409 | +0.612 |

Among primary pairs, 417 had an alert on one side and 8,429 had none. The 1,999 whole allocations gave a central reference range of 126–158 pairs and an upper-tail diagnostic of 0.6110. This range describes the allocation model on these minutes. Place deletions gave −1.33 to +0.45 pairs per 100. The largest contributing place (7, with 96 alert minutes) had 32 pairs against 29.80 expected, and removing it gave −1.33 per 100. Place 11 had 28 against 31.44 and its removal gave +0.45 per 100. The score prints all 27 places and their deletions.

## From published candidates to paired minutes

| Stage | Distinct listed minutes | Minutes with at least one passing candidate | Passing candidates |
| --- | ---: | ---: | ---: |
| Published frame | 10,570 | 411 | 616 |
| Excluded for same-ship overlap | 34 | 2 | 3 |
| After overlap exclusions | 10,536 | 409 | 613 |
| Endpoint of a primary pair | 10,434 | 406 | 608 |
| Endpoint of a pair with ten-minute boundaries restored | 10,505 | 409 | 613 |

A minute can hold several passing candidates and can belong to two adjacent pairs. Count each eligible alert minute once in the excess denominator. After overlap screening, 102 listed minutes have no eligible primary pair, including three alert minutes with five passing candidates. Restoring boundaries adds 71 distinct endpoint minutes and recovers all three of those alert minutes. The remaining 31 listed minutes without a restored pair hold no passing candidates. All 10,536 covered minutes still supply candidate slots and retained totals for their strata.

Among the remaining sorted rows, 50 same-ship steps were interrupted by missing contiguous coverage. In the ordered pair checks, 357 pairs crossed source units, 167 changed species signature, and 974 otherwise eligible pairs crossed a ten-minute boundary. The primary comparison excludes those edges. No edge crossed a place after the coverage guard. The optional ledger retains the source row numbers of exclusions and misses.

## Source and limits

NOAA Pacific Islands Fisheries Science Center collected and annotated the [HICEAS 2017 recordings edited for DCLDE 2022](https://doi.org/10.25921/e12p-gj65) ([S08](../../SOURCES.md#s08-hawaiian-array)). The minute summaries are from @yesetsissenov's [#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764) background audit, using the @lemonleks detector from [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) and [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171). [#2055](https://github.com/DenisSergeevitch/whales2human/pull/2055) documents why sampled ratings from this frame cannot be extrapolated to all the rule-pass rows.

All places are exploratory reuse. The guard of at least six hours from a sperm-whale mark on the same ship defines the stress-test frame. Whales can be present outside marked periods. These are counts of gate-positive alerts with unresolved label truth. Grouping by the mark at minute start also leaves within-minute changes in acoustic context unresolved. The next test needs a continuous independently annotated background sample with all candidate and pass decisions retained. That would show whether verified false alarms remain clustered when candidate supply is held fixed.

## Replay

Use Python 3.9 or later and Git. The source is read from the pinned base revision and checked against the plan's SHA-256. No downloads or audio are needed.

~~~sh
python -I -B experiments/recheck-hawaii-coda-gate-adjacent-alerts/score.py
python -I -B experiments/recheck-hawaii-coda-gate-adjacent-alerts/check.py
~~~

Expect `PRIMARY edges=8986 observed=140 expected=141.920228`, `RESTORED edges=9960 observed=159 expected=156.495532` and `VERDICT NOT_SUPPORTED`. The scorer prints the four frame and endpoint counts above as `FLOW` lines. The independent reader builds edges by timestamp lookup, computes expectations as exact fractions from sequential nonselection probabilities and replays the allocation diagnostic with slot ranges. It prints `COVERAGE FLOW CHECK PASS` after checking the coverage counts, paired outcomes, place deletions and verdict. To inspect exclusions and every scored pair, optionally run the scorer with `--ledger ../private/coverage.csv` from a worktree alongside an existing private directory, choosing a new filename if that file exists.
