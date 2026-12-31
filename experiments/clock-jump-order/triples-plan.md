# T-5119 · Can one bad acoustic pick be tolerated across a clock reset?

30 December 2026 · @eugeneasib with Codex · synthetic methods test

The [previous failure](https://github.com/eugeneasib/whales2human/blob/b85956fd4f0e43ef8a4405365960070975d0f887/discoveries/clock-jump-order.md#when-the-input-looks-valid) includes two physical orders with identical readings, even without clock errors. We saw both A and B. The [full clock margin](faults-plan.md) handles arbitrary label errors on direct paths but can miss a delayed pick. We expect agreement over all feasible triples to catch every wrong order from one arbitrary pick. The rival is that the cost in refusals makes it unusable. C and D are new. No tuning. Use only nominal geometry and rate motivation as [credited here](README.md#inputs-and-credit). No observational units, recordings, caller or recipient assignments, inference about a listener, or absence test. See the [timing question](../../theories/current/shared-rhythm.md).

## Rule fixed before the new scores

At the time all stamps are available, compare movement to physical direct arrival at zero on a known ray. Keep the original time coordinate even if the reference pick is wrong. The time stamp of physical direct arrival has unknown phase s. Never restrict s by the reference bin if that mark is omitted. At most one of the four marks may be arbitrary. The movement reading v must obey its bound. Require four supplied marks, valid nonnegative bounds and this externally justified one-pick limit. Otherwise withhold before fitting. In stress cases hide the violation of the limit. Neither method reads any segment labels, delay, affected index, phase, actual gap, cut or rate signs.

Positions x in metres, direct offsets t_i = q × 9766 x_i / 1500 in samples, q = −1 for a source at +R and +1 for −R. For each nonreference receiver use

    w_i = 1/2 + ceil(960 × 0.375 x_i / 1500)/960
          + ceil(960 rho (H + x_i / 1500))/960 + J.

Reference half-width is 1/2. Define e = 1/256, h = e + rho (H + e/9765.625) + J. An interval is [m_i − t_i − w_i, m_i − t_i + w_i). Compare the full clock margin (intersection of four) to T7 (union of all four intersections of three). Ignore only empty intersections. Withhold on an empty union. Earlier requires v+h strictly below the infimum of the union, later requires v−h strictly above its supremum. Withhold on contact or disagreement. Verify the true s in the actual union, including holes, independently of the order call.

## Inputs and split

First replay the [old grids A and B](faults-plan.md) exactly for the paired comparison with the frozen T6 totals. They are development evidence only. Keep the 16 label variants in the denominator to match that test, computing an identical answer once per input for the two label-blind methods. Missing channels require refusal. Include the equal-input pair with gaps ±1/4 as a separate unit test.

Then run the following fresh grids once. Use i = −4,…,3. There is one comparison per setting, no label replication. D changes the receiver spacing and reverses the direction. Each grid has a synchronous arm and a reset arm.

| Grid | x | q | R (m) | Phase s | H (s) | rho (samples/s) | J | delay | k | Positive gaps in 1/256 sample |
| --- | --- | ---: | ---: | --- | ---: | --- | --- | --- | ---: | --- |
| C | 0,25,75,100 | −1 | 1825 | (8i+3)/64 | 20 | 1/512 | 3/4 | 7/8 | 6 | 1,6,80,288,1280 |
| D | 0,20,60,100 | +1 | 3125 | (8i+5)/64 | 36 | 1/1024 | 1 | 11/8 | 7 | 1,7,112,352,1152 |

Cross zero and both signs of each gap with phases and schedules. Synchronous means one schedule with r = u = rho = J = 0 and no step. For resets cross r = ±rho, u = ±rho independently, a = ±J and cuts c in {q × 9766/30, −k/256, k/256}. A pick is at p = t_i plus the listed delay if affected. For a common persistent step z(p) = 1 at or after c and 0 before. Without a step z and a are zero. Use rates b = (0,r,−r,r) and observations

    y(p,b) = s + p + b (H + p/9766) + a (z(p) − z(0)).
    m_i = floor(y(p,b_i) + 1/2), v = y(d,u) without rounding.

In C and D, for each setting score the direct input, deletions of each mark, each of four single delays, then all six pairs of delayed picks (same delay on both) as out-of-scope controls. No exclusions. A delay simulates picking a later arrival, without modeling waveform propagation. Scores on these dependent synthetic cases are exact grid counts. Give the range across grids, no independent-trial uncertainty interval.

## Failure and reporting

Per grid, clock arm, affected index set and rule count N, decisions, missing, empty, ambiguous, wrong calls (including a decision at d = 0), protected calls at |d| ≤ e, phase losses for complete inputs, correct decisions and wrong decisions removed versus full, and new decisions after an empty four-way set. Show errors per call (undefined for zero), coverage per N and refusals. Check negative or missing bounds, missing movement, contact and inconsistent marks. For a dependence diagnostic in C and D group all 8 phases and 11 gaps at fixed clock schedule and affected set. Report maximum wrong calls per 88 and refusals in that group, breaking ties by larger decision count. These groups measure sensitivity to one schedule, not independent samples.

Any in-scope wrong or protected call, lost phase, missed mandatory refusal or coverage below 10% on any grid × clock × complete direct or single-delay condition defeats the candidate. Keep the previous 10% engineering floor so that accepting only one signed gap out of eleven cannot pass. Require at least one baseline error removed on each fresh grid for evidence of usefulness. No such requirement on the deliberately broken two-pick controls. Do not select thresholds after looking.

From the root with Python 3.11+, standard library and assertions, compare every ROW from `python3 -I -B experiments/clock-jump-order/triples.py` and `python3 -I -B experiments/clock-jump-order/triples_check.py`. Use exact arithmetic in two implementations. A change to this rule needs a new plan and grid.
