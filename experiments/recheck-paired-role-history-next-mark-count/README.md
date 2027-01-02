# Paired tags and the history used to predict a coda count

**Insufficient coverage for the count forecast.** Both tags issued the same count on 20 of 36 shared cue histories and both abstained on 16. The two candidate history counts differed in only one of the 36 histories. In that prefix both role rules chose the nearer, five-click history from the available five- and seven-click histories. Both next marks were outside the cue scopes. There was no differing-count prediction at either frozen tolerance.

The 28 linked next starts supplied 14 both-issued forecasts, all in the same encounter group. The two role-based rules and the nearest-history comparison each made **0 errors in 14** on the same targets. The nearest-history rule made **1 error in 28** over all linked targets, including those without a comparison. The fixed gate was 20 cases with five in at least two groups. Observed equal-group error improvements are both zero across the only group with jointly scored forecasts. Omission of that group leaves both contrasts undefined. [Frozen plan](plan.md)

| Spent group | Clock-supported unique cues | Shared three-train prefixes | Role forecasts on both views | Linked targets | Jointly evaluated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 45 | 14 | 1 | 12 | 0 |
| 2015-03-19 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-31/2015-04-01 | 122 | 22 | 19 | 16 | 14 |
| Total | 167 | 36 | 20 | 28 | 14 |

Of the 167 unique cues, 71 precede histories too old on both views, 52 have overlapping histories on both, and one has overlap on only one view. Six more fail history linkage and one has a competing mark. Among the 36 common prefixes, eight have unresolved targets. Two pairs fail endpoint linkage, two start early on both views, one is late, one leaves scope on both views and two lack a mark on one or both views. The linked targets comprise 27 five-click trains and one seven-click train.

Within the 35 rotatable common prefixes, 19 chose the same slot and 16 both abstained. Within-scope circular rotation expected 17.17 same-slot selections, 15.17 double abstentions, 1.67 one-view abstentions and 1 different-slot choice with equal counts. Both observed and shifted series had zero different-count predictions. The same expectations after omitting the March–April group are 1/6 same-slot selections, 73/6 double abstentions and 5/3 one-view abstentions, with zero slot-change count disagreements. The onset-offset shifts of ±1 s found zero compatible history edges and zero compatible edges involving selected first targets in this panel. All 36 prefixes and all 28 linked targets fell inside the two estimated attachment intervals. The attachment check does not verify continuous audio.

The tighter match produced 159 cues, 32 common prefixes and 26 linked targets. There were 16 identical issued forecasts and 16 double abstentions, with no prefix having unequal history counts. All three rules made 0 errors in 12 jointly scored forecasts. The independent checker matched all 167 and 159 cue cases, including histories, forecast choices, selected targets, attachment classes and rotation sums. Truncation and cutoff collision checks ran in the primary scorer on all common prefixes.

This audit checks portability only across the available paired labels and jointly matched physical trains. Almost all retained histories offer the same candidate count. Multiple views of the same occurrence, a cue preceding a mark on a recorder and estimated tag attachment together still do not establish caller identity, audibility or a recipient response. To test a count effect, first inventory continuous synchronized bouts with localized callers and different candidate counts on each of multiple encounters, with target outcomes blinded.

## Reproduction

Verify the two input versions in the [plan](plan.md). The attachment input is the exact Git blob at that revision, SHA-256 `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`. On a full checkout, use these offline commands with the supplied rights-respecting CSVs:

```sh
python -I -X utf8 experiments/recheck-paired-role-history-next-mark-count/score.py retag.csv deployments.csv --cases PRIVATE/cases.json
python -I -X utf8 experiments/recheck-paired-role-history-next-mark-count/check.py retag.csv deployments.csv --cases PRIVATE/cases.json
```

The first command prints aggregate results and optionally writes the private locator and miss ledger. The second can also recount the panels without the optional ledger. Its independent input parser and match implementation do not import the scorer. Keep the case file private.
