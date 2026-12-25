# Part 2: rules settled while coding, and what the gate said

All of this was written on 2026-12-24, before G1 or G2 of really aligned partners was computed on real values.
No program of the author was opened: step 1 came back at the first run (`reproduce.txt`).

## Rules the plan left open (2026-12-24, before the gate ran)

1. **Dropping.** A deployment with a value on fewer than 6 station-days has no 5 *other* days. Its whales leave all steps, as targets and as partners. For the three measures with a mean removed this drops 28 of 1,046 (depth, vertical speed) and 29 of 1,966 (pace) test whales, none in development. Course keeps all in the primary reading. So G0 on "the same whales" is on 865, 787, 787 and 1,503 whales.
2. **Mean of the other days** is the mean over whales, not over days.
3. **Clock weight a** is fitted through zero on all development whales with a value, scored or not. c is 0 with fewer than 10 clock whales: 277 of 865 (course), 278 of 787 (depth), 158 of 1,503 (pace) scored test whales keep their clock.
4. **ISO week** comes from the station-day's date, so a station-day is never split. That date always equals the date of `hour`.
5. **"Excludes 0"** is read as wholly above 0. An interval wholly below 0 is "falls", not "weakened". The upper end of "falls" is compared with half of G0 of the same whales.
6. Weights are held fixed in the bootstrap (only test weeks are drawn).
7. **Leave-one-day-out** and the halves take whales out of the sums; weights, means and clock terms stay. Halves: the scored station-days of each deployment, split at the middle one.
8. **Slow term**: same deployment, 24 to 240 h earlier, at least 10 whales, else 0. **Scale**: divide by the root mean square of the centred values on the deployment's other days.
9. **Far variant**: only the partner list changes; means and clock terms still use all whales.
10. **Planted worlds** are treated as the published table is: per site and table, mean 0 and spread 1 (course: spread only). Rival A is run twice: offsets drawn from a normal with variance 0.15, and offsets of one fixed size with a random sign or direction. The plan's wording allows both; both have to pass. The rival B wave has a random phase per deployment, for course one for each velocity component. "Keeps for 2 h" = correlation exp(-hours / 2).
11. **Wrong day**: each station-day draws one random order of the other days of its deployment (3 or more days away); each of its whales takes the first day in that order that has a stand-in, a whale within 1 h of the same time of day that has partners 0.2 to 1.5 h before it (15 degrees apart from our whale too). Weights are refitted on wrong days of the development table. Whales with no stand-in leave all steps of this check.

## What the gate said (2026-12-24, `gate.txt`): FAILED

- **Rival A, course: "stands" in 8.4%, allowed 5%** (normal offsets; 1.0% with fixed sizes). Course keeps its zero, so a steady velocity of a deployment is removed only by the clock term. Its weight comes from development, where one deployment (BLE AMAR384) carries nearly everything. When that one happens to have a small velocity, a is near 0 and the test table's velocities stay.
- **Finding, course: "stands" in 72.5%, required 80%.** A lack of power: 35% of the variance gives a median G0 of only 6%, and the published 13.4% needs about 55%.
- **Wrong day: interval includes 0 in 74.7% (course), 86.5% (depth), 92.5% (pace), required 95%.** Two causes.
  (a) The requirement cannot be met: a forecast with a weight fitted on chance makes the error *larger*, so the interval lies wholly below 0 in about 10% of worlds of pure noise even with aligned partners (`gate-repair.txt`, last lines).
  (b) The 2,000 matchings are not 2,000 worlds. They reuse one set of values, and a test whale has a median of 3 or 4 other days to choose from (185 to 192 whales have one). In made-up worlds with the 2 h memory (300 data sets, 200 matchings each) the share that includes 0 ran from 36% (5th percentile) to 93% (75th) for course, 11% to 93% for depth, 11% to 91% for pace; 14%, 22% and 8% of the data sets reached 95%.
  The harmful side is an interval wholly above 0: 12.8% for course, 0.2% for depth, 1.9% for pace, where 2.5% is expected. For course a wrong day can therefore look like a small gain (median +0.2%, 97.5th percentile +1.6%), and that needed a repair (R1, below).

## After the amendment (2026-12-24, before any score)

- **The repair is accepted** in [the amendment](../amendment.md) and gives the verdict. The first rule is printed beside it, without a vote.
- `gate.py --repair` was run again and prints all four outcomes. "Stands" came out as in the first run. **"Falls" in 0.0% of all finding worlds** (at most 5% allowed). Course at 35% of the variance stays failed (69.0%, 80% asked).
- **"Weakened" is no proof of a memory.** In worlds with only a 24 h wave it appears in 10% (course), 21% (depth) and 18% (pace). The amendment sets no limit for it.
- Wrong days: each matching gets its p from its rank among the 2,000. "Stands" is then at most 5% by construction, so it is no evidence. For course the two readings are shown apart, because they use different whales.
- `gate.txt` is the first gate, unchanged.

## The repair (2026-12-24, chosen on made-up worlds and wrong days only; accepted, see above)

- **R1.** "Stands" and "weakened" also need G2 to beat partners from wrong days on the same whales, weights refitted: p = (1 + matchings at least as good) / 2,001 below .05. Otherwise "undecided", or "falls" if the upper end is below half of G0.
- **R2.** Course gets the weaker of two verdicts: its zero kept (the plan's reading), and each deployment's steady velocity removed (a two-component velocity fitted to the other station-days, seen along the whale's tangent). The second reading alone is not enough: rival B then stands in about 10%.
- **R3.** The wrong-day requirement of the plan is withdrawn, not passed. With R1 a wrong day cannot "stand" by construction; the evidence is the rival worlds.
- **R4.** Course stays below 80% at a share of 35% (69%). It reaches 80.7% at 45% and 90.3% at 55%, the share whose G0 matches the published one. The failed requirement stays reported as failed. If course comes out "undecided", that says nothing against the finding.

Both parts of the repair can only take a "stands" away. New random numbers were used for `gate-repair.txt`. Also tried and not taken: setting negative weights to 0 (no effect on false "stands" for course).
`again.py --score` prints the repaired verdict and the first rule beside it.
