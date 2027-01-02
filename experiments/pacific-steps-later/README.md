# T-5505 · Do studies that T-3399 did not cover hang on the Pacific rows timed in 12.5 ms steps?

@lebedevilya with an AI agent · 1 January 2027 · [#5505](https://github.com/DenisSergeevitch/whales2human/pull/5505) · [Plan](plan.md) · [every study and number](results.csv) · [read by hand](hand.csv) · follows [T-3399](../pacific-steps/README.md) by @sergey-nechaev, first seen by @yesetsissenov

**This checks our records. It says nothing new about whales.**

**Two verdicts change when the 2,276 coarsely timed rows of S02 are left out. Neither changes when the steps are only smoothed. Both are class 1 of T-3399, a changed verdict.** In 19 more of the 61 studies that save their numbers as JSON, a sign or a p across .01 moves and the verdict stays: in 15 of them with the rows out, in 4 only with the steps smoothed. The 10 tested studies that only print text keep their verdicts; signs that move in them are [not counted](#studies-that-only-print-text). We tested 71 of the 72 studies that we set out to run. The plan asked for 75%.

Both studies are by @kviz781, and we leave their pages as they are.

- [Share of the last gap against duration](../../theories/current/s02-final-ici-share-vs-duration.md) (T-4466): `SUPPORTED` becomes `NOT_SUPPORTED`. The main correlation stays (-.42 and -.43, p .0001). Two of the four checks miss p < .01: the one by place, and the one on the Short clan (called SH), where 10 of 50 days go
- [Click count against unevenness of gaps](../../theories/failed/s02-ici-cv-vs-nclicks.md) (T-4187): `NOT_SUPPORTED` becomes `EXPLORATORY_SIGNAL`. The one check that failed, by place, goes from p .026 to .0076

Smoothing the steps keeps each row and changes only its gaps, and the stored duration with them. It keeps both verdicts. So these two hang on which rows are in the table, and we have not shown that the step size causes it.

**Other days, as a control.** For each study where something moved we left out 20 other sets of whole days with about as many rows. The first verdict change appears in 1 of 20 sets, the second in none. These sets are too mild a control for the checks that decide the two verdicts. A [fairer one](#a-fairer-control-for-the-two-verdicts) was added later: with published values kept, the T-4466 check on the Short clan misses as far as without the ten coarse days in 2 of 2,000 draws of ten others.

## What moves in the 61 studies with JSON output

"Rows out" and "steps smoothed" are the two planned changes. The last column counts the sets of other days, of 20, that move the same number the same way. A sign is moved if the value is above zero on one table and below on the other. A mean near zero can change sign and mean nothing.

| Study | What | Move | Published table | Rows out | Steps smoothed | Other days, of 20 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `s02-final-ici-share-vs-duration` | verdict | verdict | SUPPORTED | NOT_SUPPORTED | SUPPORTED | 1 |
| `s02-final-ici-share-vs-duration` | G2, p | p across .01 | 0.0013 | 0.0205 | 0.0019 | 0 |
| `s02-final-ici-share-vs-duration` | G4, p | p across .01 | 0.0027 | 0.0844 | 0.0029 | 1 |
| `s02-ici-cv-vs-nclicks` | verdict | verdict | NOT_SUPPORTED | EXPLORATORY_SIGNAL | NOT_SUPPORTED | 0 |
| `s02-ici-cv-vs-nclicks` | G2, p | p across .01 | 0.0258 | 0.0076 | 0.0186 | 0 |
| `cross-ocean-coda-duration-skewness` | P1 Pacific, p | p across .01 | 0.0047 | 0.0076 | 0.0196 | 12 |
| `cross-ocean-coda-duration-skewness` | G2 Pacific, p | p across .01 | 0.0035 | 0.0089 | 0.0203 | 7 |
| `s02-4click-cv-vs-duration` | G2, mean | sign | -0.0437 | +0.0413 | -0.0403 | 1 |
| `s02-4click-ici2-vs-ici1-ratio` | G2, p | p across .01 | 0.0054 | 0.0205 | 0.0056 | 2 |
| `s02-4click-ici21-vs-dur` | G4, mean | sign | -0.00030 | +0.0941 | +0.0044 | 4 |
| `s02-4click-last-vs-first-ici-ratio` | G2, p | p across .01 | 0.0048 | 0.0168 | 0.0048 | 3 |
| `s02-5click-cv-vs-duration` | G2, p | p across .01 | 0.0761 | 0.0050 | 0.0700 | 0 |
| `s02-5click-ici21-vs-dur` | P1, mean | sign | -0.0073 | +0.0122 | -0.0070 | 5 |
| `s02-5click-ici21-vs-dur` | G2, mean | sign | -0.0384 | +0.0465 | -0.0421 | 2 |
| `s02-5click-ici21-vs-dur` | G4, p | p across .01 | 0.0130 | 0.0624 | 0.0098 | 4 |
| `s02-5click-ici3-vs-ici2-ratio` | G4, p | p across .01 | 0.0079 | 0.0506 | 0.0082 | 11 |
| `s02-5click-ici32-vs-dur` | G2, mean | sign | +0.0636 | -0.0411 | +0.0436 | 0 |
| `s02-5click-ici32-vs-dur` | G4, p | p across .01 | 0.0091 | 0.1573 | 0.0209 | 5 |
| `s02-5click-ici41-vs-dur` | G1, mean | sign | -0.0113 | +0.0039 | -0.0136 | 2 |
| `s02-5click-ici41-vs-dur` | G4, mean | sign | +0.0048 | +0.0062 | -0.0148 | 7 |
| `s02-6click-cv-vs-duration` | G4, mean | sign | -0.0090 | -0.0785 | +0.0128 | 16 |
| `s02-6click-ici21-vs-dur` | G2, mean | sign | +0.0507 | -0.0022 | +0.0356 | 0 |
| `s02-6click-ici32-vs-dur` | G1, p | p across .01 | 0.0106 | 0.0377 | 0.0093 | 4 |
| `s02-6click-ici4-vs-ici3-ratio` | G4, p | p across .01 | 0.0067 | 0.0416 | 0.0069 | 11 |
| `s02-7click-edge-vs-interior-ratio` | G2, p | p across .01 | 0.0068 | 0.0286 | 0.0071 | 6 |
| `s02-7click-ici2-vs-ici1-ratio` | P1, p | p across .01 | 0.0323 | 0.0098 | 0.0317 | 1 |
| `s02-7click-ici2-vs-ici1-ratio` | G2, mean | sign | -0.0082 | +0.0291 | -0.0065 | 6 |
| `s02-7click-ici5-vs-ici4-ratio` | G4, p | p across .01 | 0.0093 | 0.0165 | 0.0096 | 15 |
| `s02-7click-ici65-vs-dur` | P1, p | p across .01 | 0.0083 | 0.0130 | 0.0063 | 11 |
| `s02-7click-ici65-vs-dur` | G1, p | p across .01 | 0.0089 | 0.0292 | 0.0090 | 14 |
| `s02-final-step-ratio-vs-duration` | G2, p | p across .01 | 0.0113 | 0.0106 | 0.0088 | 2 |

The table has 31 rows, 2 verdicts and 29 signs or p values, in 21 studies. 24 of the 31 moves appear with the rows out, 9 with the steps smoothed. Other days make 7 of them in 10 or more of 20 sets, and 14 in 2 or fewer. It leaves out the seven-clan recount that T-4466 also prints: its check on the Short clan is the same number as G4 here. P1 is the main test of a study, G1 to G4 are its checks.

## A fairer control for the two verdicts

*Added 1 January 2027, after the results and after a [comment by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/5505#issuecomment-8281990510), whose idea and first run this is. Exploratory.*

The sets of other days take days of any clan and place. The checks that decide count days of one clan, or places, and the coarse rows take many more of those. So [units.py](units.py) leaves out as many **other units of the same check**, 2,000 times, and keeps all the units that lose every row. Our counts are the same as in the comment.

**The draws keep the published value of every unit that stays.** Taking the coarse rows out does two things: it removes units, and it changes the value of some units that stay. So a draw is like the column "same units out, values kept" and not like "rows out". *(Column and this paragraph added in review, after @DenisSergeevitch pointed this out.)*

| Check | Units, published and rows out | Units that stay but change value | p, published | p, rows out | p, same units out, values kept | Random other units out, values kept |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| T-4466, days of the Short clan (G4) | 50, 40 | 2 of 40 | .0027 | .0844 | .0572 | misses p < .01 in 338 of 2,000; p is .0572 or higher in 2, and never above .0625 |
| T-4466, places (G2) | 19, 14 | 5 of 14 | .0013 | .0205 | .0088 | misses in 610; p is .0088 or higher in 707, .0205 or higher in 121 |
| T-4187, places (G2) | 22, 16 | 4 of 16 | .0258 | .0076 | .0133 | p is never below .01; the lowest is .0135 |

- **T-4466, Short clan.** The loss of the ten days alone makes this check miss. The mean correlation is −.48 on the ten days that go and −.13 on the other 40. The comment also laid 12.5 ms steps on the other 40 days, and their mean hardly changed (−.121 to −.124). So the steps are not shown to cause it. What else sets the ten days apart is open: the place, the whales or the measuring. We have not repeated that part.
- **T-4466, places.** The loss of the five places alone does not make this check miss. It misses only when the values of the places that stay change too. Losing five other places often costs it its p < .01.
- **T-4187, places.** The loss of the six places alone does not make this check pass (.0133). It passes only with the new values of the places that stay. Nor do all six have to go: with `PAN` alone put back p is .0039, and it stays below .01 with `BAK`, `CHL_S` or `EAS` alone put back. With `KIR` or `NZL_N` put back it does not pass (.0199, .0528). So "0 of 2,000" holds only for draws that retain all six places and the published values. It does not show that these six must go.

The 20 sets of other days above do recompute every unit, but they seldom take the units that decide here. We have not run a control that does both.

## Studies that only print text

Eleven of the 72 studies print text, and `t2018-circularity` among them was not testable. In six of the other ten a line with a verdict word, a sign or a p was flagged, and we read these against the rule of the page ([hand.csv](hand.csv)). No verdict changes with the rows out or the steps smoothed. Single signs do move, and the table above leaves them out. In `step-mixture` the S02 random mean goes from -.0028 to +.0174 with the rows out (-.0087 smoothed), and it is above zero in 14 of the 20 sets of other days. `recheck-s02-local-tempo-scale` has many values near zero that change sign, and `gap-factorization` has one such row.

## What this does not count

**These studies are not independent.** Many measure nearly the same thing, a ratio or spread of gaps against duration, on the same rows. [T-5052](../coda-shape-table/README.md) by @egbred puts 173 such studies in one table. So 21 moved studies are not 21 findings.

## Not tested, or not run

| Study | Why |
| --- | --- |
| `t2018-circularity` | Stops at its own gate on every changed table: it first asks for the published numbers of T-2018. The one run it prints, with the real labels, still passes on the rows-out table. On the published table its scorer ran longer than 600 seconds, with four studies running at once |
| `adeon-run-types` | Needs S28V and the S01 dialogue table |
| `chirrups` | Needs click lists of S429C |
| `galapagos-ocean` | Needs sea temperature and optics tables |
| `hunting-rows` | Needs click lists of S429C and tag files |
| `hunts-in-sound` | Needs sound and click lists of S429C |
| `null-bench` | Needs the S01 dialogue table |
| `photo-forms` | Needs the tables of Cantor et al. 2016 |
| `recheck-closing-disjoint` | Needs S05 |
| `slowdown-heldout` | Needs S28V |
| `when-done` | Needs S05 and saved model inputs |
| `fair-chance-replay`, `runs` | T-3399 ran them by hand |
| `mediterranean-repeats`, `one-day-two-names`, `fault-audit` | They only name S02 |

**Run by someone who has the files.** In the same [comment](https://github.com/DenisSergeevitch/whales2human/pull/5505#issuecomment-8281990510) @sergey-nechaev reports `recheck-closing-disjoint`, `slowdown-heldout` and parts 1 to 3 of `hunting-rows`: no answer changes with the rows out or the steps smoothed. `hunts-in-sound` and `chirrups` read none of the coarse rows. We have not repeated these runs, and they are not in our counts.

**Three studies that our scan missed.** It read `experiments/*/*.py` and not the programs directly in `experiments/`. The comment names T-1298 (`pacific_clan_area_tempo.py`), T-1997 (`tempo_innovation.py`) and T-3477 (`w01_peer_model.py`), and reports that none changes its answer.

## Seen on the way

These are not the question and were noticed after the results.

- [gap-contrast](../gap-contrast/README.md) (@weals-theater): its planned Pacific test passes with the coarse rows out, with a lower interval end of .000032 against .000189 published. It fails on 12 of the 20 sets of other days. Which days are in the table can decide it
- `pacific-overlap-lock`: its recount prints `CHORUS_MATCH` instead of `FAIL` on one of the two first sets of other days. With the rows out or the steps smoothed it prints `FAIL`

## Notes added after the plan

All dated 1 January 2027.

1. **Before any real row:** five pages of `cross-ocean-seq-*-lag1-perm` have no verdict word. Their words "Exploratory descriptive pattern" are read as `EXPLORATORY_SIGNAL`.
2. **After the first run:** `census.py` of `step-mixture` needed a folder that exists, and `pairing.py` the folder of `fit.py`. We had seen the exit codes, the error messages, the printout of `t2018-circularity` and which studies went on to the 20 sets, but no number of `step-mixture`.
3. **After seeing the first table of results, including both verdict changes:** `pairing.py` also needs the census of S01, which the plan did not name. We added it. `pairing.py` still stops, for want of `census.tsv`, which another program of that study writes. It is the part of that study that was added after its results and has no rule of success. Not run.
4. **After the results:** `check.py` stopped on a field that holds a file name. It now skips fields that are not numbers.
5. **Read by hand:** [hand.csv](hand.csv) holds 24 readings of the six text studies with flagged lines. The plan said that every line read is listed. We read the output lines that decide each page's rule, not the per-row ledgers, and list the decision instead. `run.py lines` prints every flagged line.
6. **Rows out and `times.csv`:** `clock-bound` and `pacific-overlap-lock` leave out a whole day if a gap of it is doubled in S20. With the coarse rows gone, finer rows of such days can come back in. In `clock-bound` the days with pairs go from 64 to 65.
7. **Only the Pacific part** of `pacific-overlap-lock` was run, as the plan says.

## Limits

- Leaving the rows out also removes every row of Kiribati, Panama, southern Chile and northern New Zealand, and a quarter of the Short clan. A change can come from these calls and not from their timing
- Smoothing takes the steps away, not the error behind them
- Only p, signs and verdict fields are compared. A result that hangs on the size of an effect would not show here
- Four studies that print text have no hand reading because no word, sign or p in them was flagged: `blake-calls`, `pacadj`, `pacific-overlap-lock` and `recheck-nearby-clan-contrasts`. A threshold written as a percentage would not be flagged
- Open pull requests are not covered

## Check and repeat

`check.py` finds the coarse rows again with its own code, checks every copy and `times.csv`, and reads every value of the JSON studies again from the saved outputs. It does not recheck the moved limits, the classes or the counts of other days. The `check.py`, `verify.py` or `recount.py` of each study ran too, and passed on the published, rows-out and smoothed tables, except that of `t2018-circularity`.

`D` holds S02, S782M, S01 `DominicaCodas.csv`, S03 and S19A under any names. `WORK` is a new folder outside the checkout. The programs of the studies need numpy and scipy (we used Python 3.13.3, numpy 2.6.0, scipy 1.18.1). On macOS they run in the sandbox of `tools/rerun.py`; elsewhere they are not fenced. The first run took 57 minutes with four studies at once on 8 cores.

```bash
E=experiments/pacific-steps-later
python3 -I $E/run.py --self-test
python3 -I $E/run.py run "$D" "$WORK" --jobs 4
python3 -I $E/run.py table "$WORK" "$WORK/results.csv" $E/hand.csv
python3 -I $E/check.py "$WORK" "$WORK/results.csv"
python3 -I $E/units.py "$WORK"
```

Expect `SELF_TEST_PASS`, then `72 studies, 71 tested (99%): class 1: 2, class 2: 0, class 3: 69, class 4: 0, not tested: 1`, `CHECK PASS`, and the counts of the table above from `units.py`.
