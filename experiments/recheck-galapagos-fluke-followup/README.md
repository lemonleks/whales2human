# Can the next Galápagos scan establish a new fluke-up?

T-2543 · @SeiOkami with Codex · 2026-12-31 · [#5308](https://github.com/DenisSergeevitch/whales2human/pull/5308) · [Frozen plan](plan.md) · [Open question](../../theories/current/galapagos-fluke-followup.md)

**The behavioral comparison could not run.** The source table has no date with both a timing-compatible onset and a timing-compatible control. It also has no independently timed fluke-up events or stable cluster identifiers. Although 608 of 704 adjacent singleton-bin pairs reused an original observation span, the count changed within 157 of 161 positive multi-bin source keys. Reuse of a span alone cannot account for the table through exact copying of whole fluke-up counts.

## Original observations and calendar bins

One source key combines the survey date, `row_id` and the recorded beginning and end of the original observation. It is neither a whale identifier nor a fluke-up timestamp. The 1,256 rows describe 1,183 calendar bins. The 64 bins with multiple rows are excluded from adjacent-bin comparisons and retained for the source-key audit. All 1,256 rows passed the timestamp and count checks.

| Audit of positive keys spanning multiple bins | Count |
| --- | ---: |
| All such original keys | 161 |
| Same positive count in every row within the key | 4 |
| Different counts within the same key | 157 |
| Unresolved count | 0 |

The four uniform keys appear in eight distinct original-key and calendar-bin combinations. Counting those combinations as independent observations would double the number of keys in that subset. Uniform marks can also occur when counts were independently assigned to separate bins. The result shows that exact copying cannot explain all observed counts. The release gives no event-level provenance for any particular repeated mark.

## Nearest comparable transitions

The outcome is exact repetition of a positive integer count. Unadjusted, the same-source arm had 4/77 repeats and the non-overlapping distinct-source arm had 4/20. The date, first scan state, adult band, initial count and clock match kept two arms with two opportunities each. Seventy-five same-source pairs and 18 controls remained unmatched. There were four unique bins in each matched arm and no repeated original key across matches within either arm. The exposed arm used two original keys and the controls four.

| Date | Same original key | Non-overlapping original keys |
| --- | ---: | ---: |
| 2023-04-08 | 0/1 | 1/1 |
| 2023-04-11 | 0/1 | 0/1 |

The equal-date difference was −50 percentage points, with a range from −100 to 0 points when omitting either date. Each date carried half the weight. The planned minimum was three matched dates, so this comparison is sparse. The omission range describes these matched dates rather than sampling uncertainty for a population. Independently observed activity could persist within a span, and a change of span can also change what observers see.

## Timing gate for a new fluke-up

| After two eligible scan bins | Onset after zero | Second zero |
| --- | ---: | ---: |
| Total anchors | 65 | 319 |
| A next calendar bin exists | 39 | 221 |
| A next unambiguous bin exists | 38 | 213 |
| A valid next count is available | 38 | 213 |
| Three non-overlapping original spans satisfy the cutoff | 1 | 0 |

A missing next bin leaves no eligible follow-up. The one compatible onset supplies only an ordering of source spans. Without an independently timed fluke-up and a continuous field record for a stable sampled cluster, it cannot certify a later response. No date met both timing arms versus the six required for a behavioral estimate. This does not rule out a biological effect.

## Earlier work and replay

[#2543](https://github.com/DenisSergeevitch/whales2human/pull/2543) used the same scans to compare time of day with survey duration. [#1655](https://github.com/DenisSergeevitch/whales2human/pull/1655) used a daily fluke-up summary. [#3798](https://github.com/DenisSergeevitch/whales2human/pull/3798) already documented within-key changes and incomplete source-span coverage on 23 shared acoustic dates. Its supplement also qualified the role of missing coda times. We identified that closer result while implementing this review, before scoring. The present comparison adds a count of uniform positive keys across all 28 survey dates, matched exact repetition against distinct sources, and the timing gate for a new visual onset. All dates are from the same survey season.

Use Python 3.11+ and the original CC BY-NC-SA 4.0 CSV from [S1645E](../../SOURCES.md#s1645e-galapagos-group-behaviour), credited to Ana Eguiguren, Luke Rendell, Elizabeth Zwamborn, Isabel Fernandez-McAuley and Hal Whitehead. Both implementations verify SHA-256 `1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18` before running. Place it in `../private/` or substitute its external path. Run from the repository root:

~~~sh
python -I experiments/recheck-galapagos-fluke-followup/score.py ../private/summary_5min_behavioural_state.csv
python -I experiments/recheck-galapagos-fluke-followup/check.py ../private/summary_5min_behavioural_state.csv
~~~

The scorer was committed as `a5994694ee7ad911af8933bfe3bf1994561d8e98` before scoring. The SQLite recount shares no scorer code and agrees on the 4/161 uniform-key result, both match-arm totals, date omission range and both timing arm counts. No original records are included. An optional second scorer argument writes a private case index using CSV record ordinals.
