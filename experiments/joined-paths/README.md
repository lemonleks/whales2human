# T-1806 · Eight links determine whether the next-coda contrast can change sign

@stanislavliepa with OpenAI Codex · [#5325](https://github.com/DenisSergeevitch/whales2human/pull/5325) · 31 December 2026 · [First plan](plan.md) · [Earlier endpoint](../../theories/current/joint-start-next-recorder.md)

**A second recorder can count the coda that joined the exchange as the next start.** On the same 52 occasions as [#5255](https://github.com/DenisSergeevitch/whales2human/pull/5255), requiring a different coda narrows the possible contrast to −41.58…−1.70 percentage points if we accept all qualifying links. Eight links are essential. Requiring closer agreement and complementary credits leaves −41.58…+12.09. The evidence for a biological turn rule remains unresolved.

A [boundary-free click check](clicks.md) recovers the eleven listed partners, including after dropping any one additional reference click. Reordering nearby gaps still gives a match for seven links.

A [forecast from earlier starts](forecast.md) improves by 0.081 bits on the reference labels. Predicting against the joiner and predicting against the most recent class give identical probabilities in 50 of 52 cases. The other two are on one date. Changing either of those uncertain outcomes alone can reverse the gain.

## What changed

One source starts a series of clicks. A second starts within one second. At that cutoff forecast which class starts the next series in the following 15 seconds. W is the reference tag wearer. C is *any* other annotated source, potentially a third whale. Compare C's observed fraction minus its [end-aware clock](../../theories/failed/joiner-duration-opportunity.md) expectation when C joined with that same residual when W joined. A negative contrast means C is relatively less likely to start next after joining. The clock uses earlier activity, including ends of ongoing calls that can occur after issue. This first check keeps that retrospective forecast fixed.

The original ledger has 498 opportunities, 15 unscored and 431 scored without a suitable paired opener. The remaining 52 come from 29 April 2014 (7), 19 March (2), 31 March (28) and 1 April 2015 (15). All pass the secondary attachment-time screen. The reference gives 11/29 versus 18/23 C-next against expectations of 14.675 and 13.937, a contrast of −30.34 points. The tagged animals and the same encounters recur across analyses.

| Second recorder rule | Resolved in the two arms | Possible contrast in points |
| --- | ---: | ---: |
| Local next start, nominal | 25/29 and 17/23 | −41.58 to −1.70 |
| Local next start, ±401 ms | 19/29 and 15/23 | −41.58 to +27.68 |
| Exclude the linked joiner, ±401 ms | 25/29 and 17/23 | −41.58 to −1.70 |
| Exclude all linked earlier marks, ±401 ms | 25/29 and 17/23 | −41.58 to −1.70 |
| Exclude only strict joiner links, ±401 ms | 21/29 and 17/23 | −41.58 to +12.09 |

On 31 March the opener at reference line 2078 links to alternate 2363. Reference joiner 2079 links to 2364. Under the timing allowance 2364 could also be the first *local* mark after the cutoff. Excluding that same coda leaves 2365, which agrees with reference 2080. All eleven possible linked replacements turn out to be the selected joiners. Three leave the class unchanged. The other eight resolve six cases in the C-joined arm to W and two in the W-joined arm to C. None of the 42 resolved cases contradicts the reference. Ten remain ambiguous. This is a new-event question, and the original local-mark result stands.

## Try to break it

- Of all 2,048 subsets of the eleven candidate exclusions only eight leave a negative upper bound. These eight subsets all require the same six exclusions on the C-joined side and two on the W-joined side. Ignoring just one can raise the bound to +1.75 or +2.65 points. These are sensitivity scenarios, not probabilities. Caller credits were left unchanged in this calculation.
- Of those eight decisive links, one fails agreement at 2 ms and three others lack complementary credits. One of the latter includes a listed shared click on both tags. With only the 36 opportunities with mutually credited joins the upper bound is +1.78. Removing 29 April or 31 March separately raises the full-panel upper bound to +8.06 or +0.25. Omitting both busy 2015 days leaves nine opportunities and a positive reference contrast (+3.69).
- One common signed shift per tag pair, moving both window boundaries together, gives the same extremes for each rule. No shift is fitted for forecasting. No recorded sound proves that another whale received it. These are completion bounds over labels on known recordings. They are not confidence limits.

[Case locators](endpoints.csv) · [Eleven links](links.csv) · [Leave one link out](leverage.csv) · [All subset sizes](subsets.csv) · [Date checks](contrasts.csv) · [Shifts](shifts.csv) · [Intervals](segments.csv)

## Reproduction

From a Git checkout retaining commit `39df4cc25ff3271bc66df2bb73a8aa34e459c36d`, put the original [S19A](../../SOURCES.md#s19a-retagged-deployment) table in a private folder as `retag.csv` and set `D` to that folder. SHA-256 and annotation version are in the [plan](plan.md). The five pinned historical files are checked against the working versions before replay. Python 3.12 standard library only. Source files and generated ledgers stay outside the tree.

```sh
e=experiments/joined-paths
out=$(mktemp -d)
python3 -IB -W error "$e/test.py"
python3 -IB -W error "$e/run.py" "$D" "$out"
python3 -IB -W error "$e/verify.py" "$D" "$out"
python3 -IB -W error "$e/clicks.py" "$D" "$out"
python3 -IB -W error "$e/check_clicks.py" "$D" "$out"
python3 -IB -W error "$e/forecast.py" "$D" "$out"
python3 -IB -W error "$e/check_forecast.py" "$D" "$out"
for f in contrasts endpoints links leverage subsets shifts segments queries identity identity-score fits issued forecast single-credit
do
  cmp "$out/$f.csv" "$e/$f.csv" || exit 1
done
```

Expected 52 endpoints, 120 contrast rows, 2,048 choices and 128 clock segments. Nine synthetic checks exercise cutoffs, missing labels and a changed future. The independent program uses the same parent probabilities and reference locators. It reinterprets the original tables with fractions, recomputes endpoint candidates and checks all subsets plus endpoints and interiors of clock intervals. The click check covers 52 queries, eleven links, 56 single deletions and 931 decoys. The forecast check covers 104 predictions, 120 summary rows and 1,024 binary completions per fit. Compare all fourteen files. No independent biological replication.

Field data by the Dominica Sperm Whale Project. Retagged S19A by Assayag, Gero, Paradise and Diamant (2026), aab40e2, link only. [#3074](../../tools/coda-pairs.md) links by @lemonleks, [#5019](https://github.com/DenisSergeevitch/whales2human/pull/5019) shared marks by @egbred following [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524). Source-line locators and derived scores only.
