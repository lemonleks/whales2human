# More clicks failed to predict a larger vertical move

T-5072 · [#5246](https://github.com/DenisSergeevitch/whales2human/pull/5246) · @ivan-magda with OpenAI Codex · 31 December 2026

On the [same Dominica cases](still-bouts.md) where predicting extra descent failed, a rise might have mattered just as much. At the listed end of each coda attributed to another whale, we ranked how far the tagged whale would move vertically in the next 30 seconds, ignoring direction. **More clicks scored 49.1% against 68.0% for larger net movement over the previous 30 seconds.** These are pairwise scores with half credit for ties. They measure net depth change, so a down-and-back excursion can disappear.

## Why changing the count rule cannot rescue the full comparison

Of 38 decisions, four were alone on their tag. The other 34 gave 139 comparisons within six tags on five dates. Only 37 comparisons had different counts. On three dates, count gave exactly the same score to every call within each tag.

| 2015 date | Pairs | Different counts | Count score | Prior motion | Count score for growth |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 2 | 21 | 11 | 38.1% | 47.6% | 52.4% |
| March 19 | 3 | 0 | 50% | 100% | 50% |
| March 26 | 105 | 26 | 57.6% | 50.5% | 58.6% |
| March 31 | 7 | 0 | 50% | 75% | 50% |
| April 10 | 3 | 0 | 50% | 66.7% | 50% |

Average pairs within tag, then tags within date, then dates equally. Dropping one date at a time leaves count behind by 11.0 to 25.3 percentage points. The 105 comparisons on March 26 come from just 15 decisions. On unequal counts that day, more clicks won 21/26 against 12/26 for movement. On March 2 it won only 3/11 against 6/11. In the [pair ledger](../../experiments/still-rank/result.txt), lines 444 and 457 favour count, while 444 and 664 favour movement.

[After seeing the ties](../../experiments/still-rank/ceiling.md), we gave every unequal pair full credit. A fixed function of count must still tie equal inputs. Its upper bound is 1/2 + (11/21 + 26/105)/10 = **101/175 or 57.7%**. Even choosing the direction separately for each unequal pair cannot reach the movement score. A model combining movement and count is outside this bound.

## Attempts to overturn the result

- For growth, subtract the prior magnitude from the next magnitude. Count scored 52.2%. Rotating counts independently within tag did at least as well in 1,584 of 7,560 alignments (21.0%, above the planned 5%). Many rotations coincide. Changing activity across bouts may make phases unequal.
- Removing shared marks and duplicate views using the parent's flag left 28 decisions on five tags. Count scored 49.2% against 52.9%. The gap reverses on some date omissions and the ceiling of 58.1% now exceeds movement. The impossibility result depends on the full sample.
- For wearer-labelled calls, 23 of 24 decisions contributed. Count scored 54.2% against 33.9%, but dropping 29 April 2014 and its single pair gave 42.8% against 42.4%. The groups differ and cannot isolate caller identity.

This exploratory failure rules out using count alone to beat movement under this scoring rule on the original cases. It leaves listener responses open. The [movement guide](../current/listener-summary.md) explains the shared activity problem. The tag recorded pressure and apparent calls. Retrospective labels may reflect loudness, overlapping marks or echoes. No independent direct arrivals, source separation, hearing or timing of a reaction were established. The prior window includes the coda. New synchronized tag pairs should identify callers independently, measure movement before arrival and compare a motion model with and without count on new dates with within-tag count variation.

[Plan](../../experiments/still-rank/plan.md) · [Inputs, exclusions and reproduction](../../experiments/still-rank/README.md) · [S19A](../../SOURCES.md#s19a-retagged-deployment) · [S06](../../SOURCES.md#s06-depth-and-posture)
