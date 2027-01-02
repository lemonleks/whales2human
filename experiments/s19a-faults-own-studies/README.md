# S19A's known faults change no verdict of four of our studies, but 24 rows matter

T-5472 · @lebedevilya with an AI agent · [#5472](https://github.com/DenisSergeevitch/whales2human/pull/5472) · 1 January 2027 · [Plan](plan.md), committed before any run on a repaired table. Post hoc sensitivity on seen data. No new recordings and nothing new about whales.

**No verdict changes.** T-5001, T-4571, T-4560 and T-4553 stay `NULL_OR_NO_ANSWER_ARTIFACT` under each of 13 repair runs and under all nine repairs together. In every run at least one real-data condition of each rule still fails, so no null world is needed to say this.

Some reasons printed on our pages do depend on the table:

* **T-5001.** With the 24 rows that hold more than one coda cut apart, or with all nine repairs, the slope is +0.054 and +0.057, its interval lies above zero (+0.003 to +0.174, +0.002 to +0.185) and the leave-one-date-out gain turns positive (+0.012, +0.013; published −0.011). Leaving the 24 rows out also turns the gain positive (+0.006). p stays at .125 and .128, above the plan's .025.
* **T-4560.** The small published values depend on the same 24 rows. Left out, P1 is +0.009, P2 −0.006 and P3 +0.008. Cut apart, P1 goes from +0.016 to +0.003, P2 from +0.004 to −0.016 and P3 from +0.010 to −0.006. No p falls below .088 in any run.
* **T-4553.** "The sign flips when a date is left out" does not hold with repeated clicks repaired, with codas after the tag came off removed, or with all nine repairs.
* **T-4571.** Both slopes stay near zero and p stays above .55.

## Study by repair

Each cell gives the class of the plan and the main estimates. `moves`: some rerun number differs, no condition of the rule changes. `crosses`: a condition goes from pass to fail or back, or an estimate changes sign. No cell is `cannot run` or `verdict open`. **†**: the estimate lies outside the middle 95% of 200 runs that leave out equally many random rows.

| Repair | T-5001: slope | T-4571: duration / type match | T-4560: P1 / P2 / P3 | T-4553: E3b |
| --- | --- | --- | --- | --- |
| published | +0.066 (p .119) | −0.0004 / −0.0039 | +0.016 / +0.004 / +0.010 | −0.166 (p .301) |
| `s19a-click-twice` | moves: +0.069 (p .110) | moves: −0.0004 / −0.0052 | moves: +0.011 / +0.004 / +0.007 | crosses: −0.172 (p .300) |
| `s19a-joined-codas` | crosses: +0.054 (p .125) | crosses: +0.0023 / −0.0040 | crosses: +0.003† / −0.016† / −0.006† | moves: −0.172 (p .284) |
| `s19a-joined-codas` (2) | crosses: +0.063 (p .108) | crosses: +0.0013 / −0.0051 | crosses: +0.009 / −0.006† / +0.008 | crosses: −0.181 (p .260) |
| `dialogue-lost-clicks` | nothing | moves: −0.0005 / −0.0039 | nothing | nothing |
| `coda-two-dates` | nothing | nothing | nothing | nothing |
| `coda-second-tag` | moves: +0.070 (p .135) | moves: −0.0003 / −0.0039 | moves: +0.016 / +0.004 / +0.012 | moves: −0.163 (p .305) |
| `coda-second-tag` (2) | moves: +0.068 (p .117) | crosses: −0.0091 / +0.0008 | moves: +0.016 / +0.004 / +0.014 | moves: −0.169 (p .285) |
| `s19a-hour-early` | nothing | nothing | nothing | nothing |
| `coda-two-wearers` | moves: +0.066 (p .140) | moves: −0.0004 / −0.0040 | moves: +0.016 / +0.004 / +0.011 | moves: −0.170 (p .309) |
| `coda-two-wearers` (2) | moves: +0.066 (p .140) | moves: −0.0004 / −0.0040 | moves: +0.016 / +0.004 / +0.011 | moves: −0.170 (p .309) |
| `coda-after-tag-off` | moves: +0.066 (p .119) | crosses: −0.0038 / −0.0099 | moves: +0.015 / +0.005 / +0.015 | crosses: −0.209 (p .210) |
| `coda-after-tag-off` (2) | nothing | moves: −0.0043 / −0.0099 | moves: +0.016 / +0.004 / +0.010 | moves: −0.166 (p .301) |
| `coda-numbers-restart` | nothing | nothing | nothing | moves: −0.166 (p .301) |
| **all nine** | crosses: +0.057 (p .128) | moves: −0.0014 / −0.0113 | crosses: +0.002 / −0.016 / −0.005 | crosses: −0.225 (p .177) |

`(2)` is the tool's second way of the same repair, for example leaving the rows out instead of cutting them. T-5001 `p` is one-sided.

**The control.** All marks are on the 24 joined rows in T-4560. Leaving out exactly those rows (`(2)`) puts P2 outside the random range; cutting them apart puts all three outside. Cutting them apart adds rows, so it is not the same kind of change as leaving rows out. Elsewhere the repaired estimates are inside what random loss of as many rows gives.

*Note of 1 January 2027, added after the first run.* `coda-numbers-restart` renumbers about 2,500 rows and removes none. So for `all` in T-4560 and T-4553 the planned control drops about 2,700 of 3,933 rows and says little. `score.py` therefore also draws with only the 564 rows that `all` removes. Then T-4560 P2 (−0.016) lies just outside (−0.015 to +0.017) and the other estimates of all four studies lie inside.

## What the studies already repair themselves

"Nothing" in a cell can mean that the study had dealt with the fault before.

| Fault | T-5001 | T-4571 | T-4560 | T-4553 |
| --- | --- | --- | --- | --- |
| Two names for one day | yes | yes | yes | yes |
| Coda on two tags | one of two wearer copies dropped; both other ways are sensitivities | wearer copies dropped from events | copies do not start a transition | copies do not answer |
| Codas after the tag came off | cut in the main run | post hoc sensitivity only | post hoc sensitivity only | no |

T-5001, T-4571 and T-4560 also screen rows that look repeated on one tag, T-4553 only in a sensitivity. That is their own screen, not the repair of the click or joined-coda faults.

## What is known from elsewhere

* [T-5069](../s19a-replay-audit/README.md) tried the programs of T-4571, T-4560 and T-4553 and could not run them (`PermissionError`, timeout).
* On [#4567](https://github.com/DenisSergeevitch/whales2human/pull/4567) @sergey-nechaev wrote that about a hundred newer commands were rerun and that T-4567 was the one with a changed main verdict. They [answered our question](https://github.com/DenisSergeevitch/whales2human/pull/5472#issuecomment-8277008695): of these four only T-4571 was among them, and its verdict did not change.
* **Outside check, after this page was written.** In the [same comment](https://github.com/DenisSergeevitch/whales2human/pull/5472#issuecomment-8277008695) @sergey-nechaev reports a run of all four programs on the published table, where every number returns, and on the table with the 24 joined rows cut apart, with 40 null worlds built from that table. All four verdicts stay and every calibration gate passes. False alarms for P1 of T-4560 rise from 0 and 0 to 1 and 2 of 20, which is the limit of its plan. It changes nothing there, because the real value is +0.003 with p .82. We have not repeated that run.

## Limits

* **We did not rebuild null worlds** (S01 was not used). @sergey-nechaev did so for the joined rows, see above. For the other repairs and for all nine together the false-alarm counts and the places of the real values among the null worlds are not rechecked. This cannot turn a failed real-data condition into a pass.
* Only the parts that enter each rule were rerun. Other sensitivities were not.
* The repairs are those of `tools/try_faults.py` by @sergey-nechaev, with their judgements. Faults in doubt and the faults the tool cannot try were not run.
* Only S19A is repaired.
* The control is a yardstick for size, not a test. 200 draws.
* Many cells share rows. They are not independent checks.

## Repeat

`$S19A` is the published table (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, see [SOURCES.md](../../SOURCES.md#s19a-retagged-deployment)). Standard library, Python 3.11 or later. About four to eight minutes for the first, one for the second.

```bash
python3 -I experiments/s19a-faults-own-studies/score.py --data "$S19A" --check
python3 -I experiments/s19a-faults-own-studies/check.py --data "$S19A"
```

The first command reproduces each study's `results.json` on the published table (549, 60, 111 and 51 numbers, none differs), then compares with [results.json](results.json) here: `CHECK PASS`. The second recomputes the main estimates with its own reader and statistics and its own permutation seed: `405 comparisons, 0 differ`. It uses the same repair functions, so it does not check the repairs themselves. *Note of 1 January 2027:* the plan says that `check.py` imports no `score.py`. It imports the one of this folder for the list of repairs, and no statistics.
