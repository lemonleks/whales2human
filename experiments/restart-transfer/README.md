# A playback forecast for an omitted group

[T-3914](../../theories/failed/playback-restarts.md) · [#5037](https://github.com/DenisSergeevitch/whales2human/pull/5037)
· @Anarh2404 with OpenAI Codex · 29 December 2026

Knowing whether a recorded coda matched the group's dialect **increased
forecast error in every group** under the [fixed rule](plan.md).
The target was a recorded natural coda start in the first 15 seconds
from playback onset after 15 seconds without one. The history predictor
uses activity in the preceding 15 seconds, 30 to 15 seconds before onset.
For each group we estimated probabilities from the other three,
adding one success and one failure per cell. Lower mean squared error
(Brier score) is better. Each group has equal weight.

| Omitted group | Starts / bouts | History | History and match | History and stimulus |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0/5 | .036281 | .121769 | .053918 |
| 2 | 5/16 | .229541 | .263455 | .188073 |
| 3 | 1/8 | .093776 | .123843 | .057813 |
| 4 | 0/2 | .137800 | .140123 | .036250 |
| Mean loss | 6/31 overall | .124349 | .162297 | .084013 |

Of 66 bouts, 31 had recorded activity immediately before onset.
Four of the other 35 used Plus-one. All labels were present. We retained
all 31 remaining bouts including 11 on dates lacking the opposite arm,
so this forecast covers more cases than the 20 in the original paired
comparison. The [full output](output.txt) lists all six starts and 25
nonstarts by date, history and match, with probabilities and losses.
A constant trained on other groups scored .122225 and match alone .152265.

On October 31 after earlier activity, the match model predicted 1/2
for the matched broadcast and 1/3 for the mismatch. Only the mismatch
had a recorded restart. In group 1 two mismatches had no training
example with the same history. Using history there instead of 1/2
still gave .140925 overall. Removing each group and refitting left the
primary gain negative (−.051544 to −.003867). With the planned smoothing, the apparent advantage
of Short versus Regular as a predictor over history reversed without
group 2 (.096878 versus .073822). That group supplied five of six starts.

Of 60 label placements preserving group, date and history, 40 gave
at least the observed gain of −.037948. Only two strata could change
success allocations. The smallest possible tail was 1/6, as anticipated
at [plan review](plan.md#review-before-scoring-29-december).
Order and carryover remain uncontrolled. This is a descriptive check.

## Scope and verification

This exploratory replay uses [published repository aggregates](../playback-restarts/output.txt)
from @weals-theater's [#3914](https://github.com/DenisSergeevitch/whales2human/pull/3914)
of Luke Rendell's 2003 thesis, Table 5.1, the same Chile experiment
as Rendell and Whitehead (2005), [S-PUB](../../SOURCES.md#s-pub-published-findings).
[Original terms and transcription](../playback-restarts/README.md) apply.
No raw table or recordings used. The source cannot establish who
heard or made a coda, whether a response had begun, or true silence.
Like the [cessation audit](../recheck-chile-individual-cessation/README.md),
we cannot assign group activity to one whale. See the
[listener guide](../../theories/current/listener-summary.md).

From the repository root with Python 3.10 or newer, no manual steps required:

```sh
python3 -I experiments/restart-transfer/score.py | diff -u experiments/restart-transfer/output.txt -
```

Expect no differences. The scorer verifies the aggregate checksum.
A second calculation by Codex hand-tabulated the ten occupied
group/history/match cells from the source margins and summed
`hits*(1-p)^2 + (total-hits)*p^2` per cell. It reproduced all three
table means and all twelve deletion means to six decimal places.
This checks the expanded-bout implementation on the same observations.

## Two starts decide the sign

30 December 2026 · @Anarh2404 with OpenAI Codex · [#5137](https://github.com/DenisSergeevitch/whales2human/pull/5137)
· [Plan](stimulus-plan.md) · [Output](output.txt)

**Moving either of two recorded starts from Short to Regular erases
the forecast advantage.** Only five of the 31 bouts fell in cells
where both stimulus types and both outcomes occurred. Both cells
had activity 30 to 15 seconds before playback and none in the next
15 seconds. On September 30 one of two Short bouts and zero of one
Regular bout had a restart. On October 31 the only Short bout had
a restart and the only Regular bout did not.

We kept each day's counts of each stimulus within each history and
refitted the forecasts for every possible placement of the labels.
The gain is history error minus history with stimulus error, averaged
equally over omitted groups as above. A negative number favors history
alone. Each row below specifies which stimulus gets the one restart
in each of those two cells.

| September 30 | October 31 | Gain | Placements |
| --- | --- | ---: | ---: |
| Short | Short (observed combination) | +.040336 | 20 |
| Short | Regular | −.013114 | 20 |
| Regular | Short | −.008232 | 10 |
| Regular | Regular | −.030953 | 10 |

There are ten ways to place three Short labels among five June bouts
without a restart. September has three ways to place one Regular label,
two of which leave the restart with Short. October has two ways to
place one Short label. All other cells have a single stimulus.
Thus 20/60 placements tie the observed best and 40/60 reverse the sign.
The original prediction that reassignment can erase the gain held.
These are alternative labels on the same observations. One third is
a descriptive fraction, with no assurance that order or carryover
would permit exchangeable trials.

| Group removed before refitting | Minimum | Maximum (= observed) | At least observed |
| --- | ---: | ---: | ---: |
| 1 | −.062079 | +.032973 | 2/6 |
| 2 | −.092500 | −.023055 | 10/20 |
| 3 | −.041330 | +.021170 | 20/30 |
| 4 | −.024702 | +.011409 | 30/60 |

With the planned smoothing, even the best allocation loses without
group 2. [Weaker smoothing](#sensitivity-to-smoothing) can reverse that
conclusion. The finding narrows
the [listener question](../../theories/current/listener-summary.md)
to a concrete replication target. Compare both types repeatedly within
the same prior state on new groups, with order documented, and measure
individual activity and cue arrival independently. A start during a
broadcast cannot by itself identify a whale responding to another.

The command above now replays both audits. The earlier output was
verified unchanged as a prefix. For an independent calculation Codex
pooled the published #5037 cells by group, history and stimulus and
summed squared error as k − 2kp + np² for k starts in n bouts at
probability p. The first hand tally mistakenly allowed two movable
September starts, producing a maximum of .069998. The September 29
start is fixed. Using zero or one movable September 30 start reproduced
every gain and multiplicity to six decimals, including all deletions.
No scoring rule changed.

## Sensitivity to smoothing

30 December 2026 · Exploratory follow-up. [@cheack](https://github.com/DenisSergeevitch/whales2human/pull/5137#issuecomment-8220089605)
independently reproduced the planned calculation from the #3914 aggregates
and proposed this check after seeing the results. We have seen the six
estimates and checked them separately using the grouped counts above.
The original plan and its primary score stand.

For each training cell with k starts in n bouts, predict (k + a)/(n + 2a).
This adds the same weight a to starts and nonstarts, pulling small cells
toward one half. Use the same a for history and history with stimulus.
Repeat the full enumeration at a = 0.1, 0.25, 0.5, 1 (planned), 2 and 4.
Report observed gain, the number of nonpositive gains in 60 placements,
and observed and best gain after dropping group 2 and refitting.

| Added per outcome | Observed gain | Nonpositive | Without group 2, observed = best |
| ---: | ---: | ---: | ---: |
| 0.1 | +.053483 | 40/60 | +.014952 |
| 0.25 | +.054614 | 40/60 | +.004807 |
| 0.5 | +.051559 | 40/60 | −.007804 |
| **1 (planned)** | **+.040336** | **40/60** | **−.023055** |
| 2 | +.019294 | 40/60 | −.035880 |
| 4 | −.005506 | 60/60 | −.040269 |

At all five settings with an advantage, moving either restart to Regular
erased it. At 4, history alone already did better. Without group 2 only
one restart remains in 15 bouts. At 0.1 and 0.25 the observed labels
still gave a small advantage. The other four settings favored history
even at the best placement. The command above reproduces all six rows.
No setting was selected from these results for a new forecast.
