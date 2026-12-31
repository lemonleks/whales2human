# Who entered second, or who started most recently?

[Forecast plan](forecast-plan.md) · [Endpoint question](README.md) · [Click check](clicks.md) · [Related mark odds](../../theories/current/mark-odds.md)

**Only two of 52 openings separate the two forecasts. Both are on 19 March 2015 and both next classes are ambiguous on the other recorder.** Halving the odds that the joining class will start the next coda helps on reference labels. That gain fails the planned test when we carry through the uncertainty about who started next.

## What was available at issue

Use the original 52 openings, including their supplied roles and first two source lines. At one second after the opener, predict the class of the first distinct start in the following 15 seconds, conditional on a start. W is the wearer of the reference tag. C pools **all** other annotated sources. The classifier sees starts and supplied labels up to that second. Its inputs exclude the time of the next coda, later clicks in unfinished calls and the second recorder. Deleting and replacing future starts gave identical predictions in all 104 checks. Both opening selection and label assignment are retrospective. This test assumes them supplied.

The clock uses the recent start times of each active voice, learned return rates and a rate for a new arrival. The two adjustments halve either the joining class's odds or the most recent class's odds, without refitting. Training uses the 13 reference views, holding 31 March and 1 April together. Each held-out block gets a fit from all other blocks and a challenge fit using only earlier blocks. Both issued all 52 forecasts. The score gives each of the four dates equal weight, then each opening equal weight within its date. Positive gain means a reduction in log loss, in bits per prediction.

| Training and outcome | Gain over start clock | Gain over recency |
| --- | ---: | ---: |
| Other blocks, reference | +0.08084 | +0.10538 |
| Other blocks, second recorder | −0.22154 to +0.13441 | −0.39462 to +0.10538 |
| Earlier blocks, reference | +0.05777 | +0.11191 |
| Earlier blocks, second recorder | −0.24461 to +0.11134 | −0.38809 to +0.11191 |

For the first row the clock, order and recency losses are 0.70471, 0.62387 and 0.72925 bits. The second recorder rows exclude the already linked joiner under ±401 ms. The same candidate outcome is used by both forecasts being compared. Ten cases allow either class, including uncertain coverage of a next start. The bounds span all 1,024 binary completions per fit. These are sensitivity limits, with no frequencies assigned to the alternatives.

## A single case can reverse the result

On 19 March both openings (reference lines 1352 and 1368) start C, W, C by the cutoff. The W joiner and the most recent C lead to different forecasts. Both reference outcomes favor C. The alternate candidates at lines 1481 and 1485 each permit either class under the [original credit checks](../recheck-joint-start-next-recorder/README.md). Omit this date and both adjustments give exactly the same probabilities on all 50 remaining cases. Even there the gain over the clock can be as low as −0.01360 bits in the first fit and −0.04786 in the earlier-only fit.

**Post-score illustration.** Keep 51 reference classes and change just one of these two uncertain outcomes to W. Either choice takes the first gain from +0.08084 to −0.04416 and its advantage over recency from +0.10538 to −0.14462. The earlier-only gain falls from +0.05777 to −0.06723. Each of these cases gets one eighth of the total weight, and its change costs one bit against the clock. This is a counterexample to robustness. It does not show a mistaken annotation. [All single changes](single-credit.csv) are included.

## Could a smaller reduction help?

For the worst allowed completion, the gain in natural units is concave in the common log-odds reduction. Its derivative at zero is −0.15069 for the first fit and −0.17629 for the second. **No positive common reduction guarantees a gain at equal date weight.** Weighting all 52 cases equally instead gives a small positive derivative (+0.00875) in the first fit and a break-even reduction near 0.07501, far short of the planned log(2). The stricter link and no-decoy checks also permit losses. The evidence cannot separate the proposed turn rule from recency. A useful next test needs new dates with known, distinct callers, reliable next starts and several intervening calls that put these rules in disagreement.

[Training blocks](fits.csv) · [Probabilities of C](issued.csv) · [All date and endpoint checks](forecast.csv) · [Run and verify](README.md#reproduction)

The verification script shares the source parsing and training records with the analysis. It separately builds rates, integrates the competing hazards, computes gains directly from probability ratios and enumerates all completions for the primary endpoint. No new encounters or independent biological replication.
