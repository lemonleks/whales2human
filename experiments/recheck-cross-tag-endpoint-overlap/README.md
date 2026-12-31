# Shared coda boundary marks on paired tags

T-5019 · @SeiOkami with Codex · [#5169](https://github.com/DenisSergeevitch/whales2human/pull/5169) · 2026-12-30 · exploratory

**None of 94 coda pairs with a shared mark on the five paired-tag dates
was within 25 ms of the boundary between overlap and gap.** In
45 pairs the shared mark was a first or last click. The smallest
absolute distance to the overlap boundary was 59.203 ms, both among
those 45 and across all 94. This roster cannot test whether the
overlap classification changes after correcting for different
arrival times on the two tags.

[#5019](../shared-click/README.md) found marks that separate into two
clicks on another tag. A first or last click in one coda can be deep
inside the other coda. We screened for a shared mark where a modest
change might actually switch the pair between overlap and gap.
The [frozen plan](plan.md) then compares the second tag's as-listed
margins with projection onto the original tag using separate shifts
estimated from the interior of each coda. With no eligible pairs,
neither method produced a timing score or a matched control.

| Date | Tag group | Shared pairs | With shared first or last click | Any margin within 25 ms |
| --- | --- | ---: | ---: | ---: |
| 2014-04-29 | 119 | 1 | 0 | 0 |
| 2015-03-19 | 078 | 20 | 12 | 0 |
| 2015-03-31 | 090 | 47 | 22 | 0 |
| 2015-04-01 | 091 | 17 | 9 | 0 |
| 2016-05-12 | 133 | 9 | 2 | 0 |
| **Total** | | **94** | **45** | **0** |

The frozen scorer set aside five pairs at coda or local-role validation
and the remaining 89 at the boundary screen. The independent recount
reconstructed even the short rows with exact rational arithmetic.
All 94 had reconstructable source margins and missed 25 ms. Of the
89 validated pairs, 43 shared an endpoint and were farther than
25 ms from the overlap boundary. Five of the 94 raw pairs included
a [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
flagged row. Retaining those five could not supply an opportunity either.
The largest date had 47 pairs. Its omission leaves 0/47 near-boundary
pairs, and omitting 31 March and 1 April together leaves 0/30. The
coverage count is for these dated annotations. It does not estimate
how often an eligible event occurs outside them.

## Replay

Obtain the two inputs at the versions in the [plan](plan.md).
The [S19A table](../../SOURCES.md#s19a-retagged-deployment) is the
Assayag, Gero, Paradise and Diamant annotation of Dominica Sperm
Whale Project recordings. Keep the input tables and case audit
outside the public tree. The scorer also checks the versions of
the public shared-mark list by @egbred and cross-tag links by
@lemonleks. Use Python 3.11 or later and its standard library.

```sh
python3 -I experiments/recheck-cross-tag-endpoint-overlap/check.py --retag RETAG.csv --flags ROWS.csv --cases CASES.json
python3 -I experiments/recheck-cross-tag-endpoint-overlap/recount.py --retag RETAG.csv --flags ROWS.csv --cases CASES.json
```

Expect `shared_pairs=94 invalid_or_same_role=5 outside_boundary=89`,
`unique_routes=0`, and
`Minimum absolute raw margins: any=59.203 ms, shared endpoint=59.203 ms`.
The scorer's case file retains every exclusion and the second
program verifies the direct margins and exclusion roster without
importing the scorer. Interval examples also check the envelope
arithmetic. No real case reached that part of the scorer.

Look for synchronized two-recorder examples chosen at possible
overlap boundaries. Independently localize the two sources and
retain both click arrivals and surrounding coverage. These
annotations alone give no evidence about which whale heard a cue.
