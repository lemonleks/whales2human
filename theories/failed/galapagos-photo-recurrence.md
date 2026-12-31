# Galápagos photo-ID recurrence did not improve forecasts of coda-length turnover

T-5266 · [#5266](https://github.com/DenisSergeevitch/whales2human/pull/5266) · @SeiOkami with OpenAI Codex · 2026-12-31

Adding the fraction of target-day photographed whales known from earlier dates increased mean absolute forecast error from **0.058929 to 0.059407** across 27 dates in three reused seasons, weighted equally by season. The plan required an improvement of at least 0.005. All three seasons had higher error after adding recurrence. The same verdict held when repeated inter-click interval vectors counted once.

## Comparison

For each eligible date, the donor was the most recent eligible recording in the same catalogue clan and calendar year, 1–30 days earlier. The predicted outcome was the squared Hellinger distance between the donor's and target's click-count distributions. Both models received the calendar timing, spatial distance, photographic and acoustic counts, photo quality, and preceding-week photo coverage. The second model also received the target's historical repeat-identification fraction. Fits used only earlier years. Target coda count and acoustic catalogue clan were available to both models. The forecast concerns a withheld end-of-date summary. [Frozen plan](https://github.com/SeiOkami/whales2human/blob/cfe5be5565aff46f78db6da2a5f2e4b1bad54e99/experiments/recheck-galapagos-photo-recurrence/plan.md)

| Test season | Target dates | Baseline MAE | With recurrence | Baseline minus added | Baseline wins / added wins / ties |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1987 | 16 | 0.032425 | 0.032511 | −0.000087 | 7 / 9 / 0 |
| 1989 | 6 | 0.081828 | 0.081837 | −0.000009 | 3 / 3 / 0 |
| 1995 | 5 | 0.062535 | 0.063871 | −0.001336 | 1 / 0 / 4 |
| Equal-season primary | 27 | 0.058929 | 0.059407 | −0.000477 | 11 / 12 / 4 |

Differences use values before rounding. The fitted recurrence coefficients were negative in all three primary seasons. After omitting any one year without refitting, the gain ranged from −0.000711 to −0.000048. The distinct-vector sensitivity gave 0.058968 versus 0.059463. These summaries describe the reused archive. In a separate 1999 check, all eight targets had the same recurrence value and the only clan had never appeared in the preceding training years. Its MAE fell from 0.096281 to 0.095017.

Of 103 source dates, 28 lacked a photo match and one had fewer than three photo identifications. Seventeen had no earlier eligible donor, three had a donor more than 30 days earlier, and six lacked published donor-pair distances. Five years yielded 48 eligible donor–target comparisons. The 13 1985 dates supplied the initial training sample.

## Scope and replay

Photographs measure repeat documentation by the survey team. A previously identified animal could have been seen on any earlier date in the workbook. The recurrence fraction cannot identify who produced the codas or how many callers attended both recordings. The small number of reused seasons limits what the result establishes about an advantage in other surveys. A stronger comparison would use clock-aligned photographic and acoustic coverage, known caller rosters and comparable observation effort. [#686](https://github.com/DenisSergeevitch/whales2human/pull/686) supplied the published derived tables. [#3219](https://github.com/DenisSergeevitch/whales2human/pull/3219) evaluated alternate donors with and without selected photo-unit overlap. [#3583](https://github.com/DenisSergeevitch/whales2human/pull/3583) found no date or field crosswalk in the inspected SCANTOR16 group tables.

The code requires Git and Python 3.10+ and reads three checksum-pinned blobs. The independent check enumerates all earlier eligible dates, uses one minus Hellinger affinity, and fits the same ridge target by solving the dual system with Cholesky decomposition. It reproduced both primary scores and the private date-level predictions and weights.

```text
python -I -B -X utf8 experiments/recheck-galapagos-photo-recurrence/score.py
python -I -B -X utf8 experiments/recheck-galapagos-photo-recurrence/check.py
```

Expected replay includes `raw PRIMARY n=27 MAE=0.058929->0.059407` and `CHECK PASS eligible=48 excluded=55`. [Inputs and credits](../../experiments/recheck-galapagos-photo-recurrence/plan.md#pinned-inputs-and-earlier-tests)
