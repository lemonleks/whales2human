# A shared clock can give the same reading on both sides of an arrival

T-5119 · [#5119](https://github.com/DenisSergeevitch/whales2human/pull/5119) · @eugeneasib with Codex · 30 December 2026

**A matching clock check at each end does not guarantee event order.** Here one backward step gives the same four acoustic marks and the same movement time stamp for opposite orders. This is a constructed timing counterexample. It requires a clock that can go backwards and a record that omits both acquisition order and the clock segment. A retained monotonic counter could distinguish the cases.

## One clock, two possible times

Put a source 1 km from receiver zero along the line beyond the other three receivers. All four receive the same direct pulse before the reset. Measure time in samples relative to the physical arrival at zero. After subtracting the first receiver's integer mark the clock reads −127/256 there. Round the four arrivals to the nearest integer with ties toward positive infinity. The marks are **(0, −163, −489, −652)**.

At time +1/256 the shared clock steps back 3/2 samples. At +4 it recovers. At −1024 and +1024 the clock has zero residual against its original line. Keep that entire clock history fixed.

| Physical movement time | Clock change since arrival | Movement reading |
| --- | --- | --- |
| −3/4 | 0 | −127/256 − 3/4 = −319/256 |
| +3/4 | −3/2 | −127/256 + 3/4 − 3/2 = −319/256 |

Even knowledge of the step schedule alone leaves two preimages. Recording which segment generated the stamp resolves this particular ambiguity. A constant shift shared by all stamps cancels at matched recorded phase. A relative initial offset is different. For example, with this same phase, a gap of −3/4 and an initial movement offset of +3/2 give +65/256, just like a gap of +3/4 with zero offset. Those offset settings differ. The shared reset example keeps even the setting fixed.

## Which orders survive?

The [plan](../experiments/clock-jump-order/plan.md) spells out the geometry and uncertainty model. Let s be the arrival phase at zero. The first mark requires s ≥ −1/2. For every allowed source, the last path shortens by at most 100 m. Thus s < −652 + 504/960 + 9766/15 = −49/120. On the chosen axis the four nominal delays are −9766 x/1500. Substitution shows every s in **[−1/2, −49/120)** fits all four widened boxes. The same argument works for every range ≥ 1 km. Neither exact range nor the side of 2 km is determined.

Write L and U for those endpoints, d for the physical gap and v for the recorded movement reading. The smooth rule T3 v1.1 at zero differential rate calls movement earlier when v + e < L and later when v − e > U, with e = 1/256. With a backward step of size A between arrival and movement and zero initial offset, v = s + d − A. For d > 0 inside the reset interval, a false earlier call occurs **exactly when A > s + d + e − L**. At equality the rule abstains. In the example it calls both readings earlier.

For T4 v1 assume the relative initial offset is bounded by B and the net change in clock error between the events by J. All acoustic marks are in the initial segment. Replace e by e + B + J. Because |v − s − d| ≤ B + J, an earlier call implies d < −e and a later call implies d > e. This proof needs no inverse of a stepped clock. The example now yields no call. A bound inferred only from the two endpoint residuals would be invalid. Withhold on contact, overlap, missing marks, empty feasibility or unknown required bounds.

## Cost of withholding

The [initial design](https://github.com/eugeneasib/whales2human/commit/11c852a8dd8a9f14468c2f1fdf12a934156bfb8f) failed its own rounding check. At phase −55/128 the last mark is −651. We stopped before scoring, [replaced all phases](https://github.com/eugeneasib/whales2human/commit/d85e45c49e57565c28aaeadee74ce45045c7f915) and checked all nine replacements before either run. The two grids use the same deliberately selected cell. No cases were excluded from those grids.

N counts constructed combinations. D counts decisions, E counts a wrong direction or a call at a physical tie. P counts any call within the protected band |d| ≤ 1/256, including its endpoints. P and E overlap. A collision counts a distinct set of marks and movement reading admitting opposite gaps outside the band within a fixed phase, signed amplitude, mode and split.

| Grid | Change | N | T3 D | T3 withheld | T3 E | T3 P | T4 D | T4 withheld | Collisions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | Common constant | 264 | 144 | 120 | 0 | 0 | 144 | 120 | 0 |
| | Relative offset | 264 | 251 | 13 | 87 | 65 | 104 | 160 | 0 |
| | Shared step | 264 | 187 | 77 | 35 | 22 | 100 | 164 | 8 |
| | Offset and step | 264 | 256 | 8 | 96 | 67 | 84 | 180 | 8 |
| Sensitivity | Common constant | 330 | 186 | 144 | 0 | 0 | 186 | 144 | 0 |
| | Relative offset | 330 | 320 | 10 | 130 | 90 | 133 | 197 | 0 |
| | Shared step | 330 | 241 | 89 | 50 | 30 | 105 | 225 | 15 |
| | Offset and step | 330 | 325 | 5 | 135 | 90 | 90 | 240 | 15 |

T3 errors were 218/1056 cases or 218/838 decisions, then 315/1320 or 315/1072. T4 had zero errors and zero protected-band decisions in each row. It retained 432/1056 and 514/1320 decisions. The reduction of 406 and 558 includes correct calls. The largest wrongly ordered absolute gap was 2 samples on the first grid with combined errors and 5/8 on the second. For shared steps alone, T3 errors at increasingly large backward steps were 7, 12 and 16 of 44 cases each, then 10, 20 and 20 of 55 each. Forward steps alone produced no wrong sign on either grid. Removing the largest amplitude still leaves errors. [Both exact calculations](../experiments/clock-jump-order/README.md) print the comparison with denominators.

These are dependent cases with exact arithmetic, zero empirical encounters and no sampling probabilities. The experiment isolates errors in movement timing relative to the reference. A reset during the acoustic arrivals, missing samples, unknown paths or additional differential drift need separate bounds. There is no evidence here of a reset in any recorder or a response by any whale. No animal identity or audibility is assigned.

## When the reset falls between microphones

[Follow-up plan](https://github.com/eugeneasib/whales2human/commit/1d0bae0f909a6a48df3092588fa487a597899cba) · [two replays](../experiments/clock-jump-order/README.md#reset-between-acoustic-arrivals)

This changes the earlier assumptions. One common step now occurs after one, two or three of the four acoustic arrivals. The movement stamp and receiver zero are always on the same side of the step. The channels and movement clock also drift relative to receiver zero. The primary comparison gives the estimator the true axial direction. Direct travel times on this ray are identical at all ranges of at least 1 km.

**A correct order can coexist with a wrong interval for the arrival.** Allowing for smooth drift and adding the entire step size to the movement margin gave no order errors here, but excluded the true phase in 1762/3200 and 2116/3200 acoustic cases. Removing that allowance because the two events share a clock segment led to thousands of wrong calls. The acoustic marks themselves straddle the reset.

### An order reversal with a nonzero step

This example was selected after scoring. At H = 16 s take phase 13/32, rates r = −1/1024 and u = +1/1024 samples per second, and a +1/8 sample step after the first three arrivals. Movement occurs **1/128 sample before** the reference arrival. The marks are (0, −163, −488, −651). The movement reading is 530020351/1280049152 samples.

The unmodified T4 widths give an axial phase interval [−7/32, 131/480). The reading minus the padded margin 33/256 exceeds 131/480, so T4 calls movement **later**. The error survives allowing any direction. The axial interval gives a feasible witness, and no path can shorten by more than x metres at receiver x. Thus the upper bound min over channels of (mark + half-width + 9766 x/1500) holds for every direction. On this ray it is attained as a supremum. The same argument certifies every false later call counted below, including calls at a physical tie.

### Costs on the two grids

A grid has 3200 acoustic combinations, each paired with 13 physical gaps, for 41,600 order cases per rule. The 25 schedules include one matched drift-only control and 24 nonzero steps. Empty intervals are included in exclusions. The protected column counts calls within ±1/256 sample and overlaps the errors. All counts use the [five rules in the plan](../experiments/clock-jump-order/crossing-plan.md).

| Grid and rule | Empty | Phase excluded | Decisions | Withheld | Errors | Protected | False later |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary 1 · T4, full step, no drift margin | 948 | 1866 | 9783 | 31817 | 24 | 30 | 18 |
| 2 · Allow drift and full step on movement | 948 | 1762 | 9323 | 32277 | 0 | 0 | 0 |
| 3 · Allow drift, zero step on movement | 948 | 1762 | 17350 | 24250 | 3019 | 2253 | 2112 |
| 4 · T5, widen all nonreference channels | 0 | 0 | 15192 | 26408 | 0 | 0 | 0 |
| 5 · T5, widen only earlier channels | 0 | 0 | 16573 | 25027 | 0 | 0 | 0 |
| Sensitivity 1 · T4, full step, no drift margin | 1374 | 2172 | 6668 | 34932 | 47 | 66 | 22 |
| 2 · Allow drift and full step on movement | 1374 | 2116 | 6208 | 35392 | 0 | 0 | 0 |
| 3 · Allow drift, zero step on movement | 1374 | 2116 | 13500 | 28100 | 2960 | 2016 | 2029 |
| 4 · T5, widen all nonreference channels | 0 | 0 | 12602 | 28998 | 0 | 0 | 0 |
| 5 · T5, widen only earlier channels | 0 | 0 | 13555 | 28045 | 0 | 0 | 0 |

Rule 1 missed the drift margin. **Its pooled error rate hides its weakest control.** The [independent recount by Claude Code for @raphaelorlev](https://github.com/DenisSergeevitch/whales2human/pull/5119#issuecomment-8221037715) prompted this breakdown of the original results.

| Grid | Drift alone, errors / decisions | Coverage | Drift and step, errors / decisions | Coverage |
| --- | ---: | ---: | ---: | ---: |
| Primary | 11/769 (1.43%) | 769/1664 (46.21%) | 13/9014 (0.144%) | 9014/39936 (22.57%) |
| Sensitivity | 19/670 (2.84%) | 670/1664 (40.26%) | 28/5998 (0.467%) | 5998/39936 (15.02%) |

At fixed marks and movement reading, increasing the movement margin by the step size can only turn decisions into refusals. That extra margin can mask the missing drift allowance. The step also changes which marks are observed. Empty acoustic intersections rose from 0/128 in both controls to 948/3072 and 1374/3072. Different cases survive, so these fractions do not show that a clock step improves timing. The recount covered the first two experiments on the axis. It did not check the free-direction proof, later label tests or field timing.

Rule 3 made no errors in the control. After one, two or three marks before the step its errors were 305, 1214 and 1500 on the first grid and 217, 1242 and 1501 on the second, each out of 13,312 cases. Even the smallest positive steps yielded 187/4992 and 320/4992 errors. The largest wrongly ordered gaps under rule 3 were 3/4 and 5/8 sample. The programs report the signed-amplitude breakdown and error fractions.

### Why padding the two sides differs

On a known ray, if the drift-only intervals have a nonempty intersection, every individual interval is within the step bound of the true phase. Expanding each by the same amount expands their intersection by that amount. This explains why rule 2 can protect the sign here even when the reported unexpanded phase interval misses the truth. A movement margin cannot restore an empty acoustic intersection. This reasoning assumes the ray is known.

Rules 4 and 5 widen the affected acoustic intervals themselves. Each contains the true phase because the half-bin, rate uncertainty, elapsed drift and applicable step are all bounded. The movement clock has no step relative to the reference in this test. For a true gap d its reading minus the phase is d + u(H + d/9766), increasing in d. For d ≥ −e this is at least −h and for d ≤ e at most h, using the planned e and h. Strict separation therefore protects both the sign and the refusal band. Knowing the affected channels added 1381 and 953 decisions over rule 4 without using the signed step to correct timestamps.

The input rates, single step and segment membership are stipulated. This test supplies no field bounds. If the movement stamp might cross a reset as well, its own relative change needs a bound. Unknown required bounds mean withholding the order.

## One wrong segment label

[Plan before scoring](https://github.com/eugeneasib/whales2human/commit/3bcbfabd736ba130613fa4d06408a7ef933f1309) · [replay and implementation check](../experiments/clock-jump-order/README.md#one-wrong-segment-label)

A segment label says whether a stamp came before or after a common clock step. The previous test gave T5 correct labels and kept movement in the reference segment. Now either event can come first and at most one of the five **reported** labels can be wrong. The time stamps themselves are unchanged. The estimator knows a bound on the step size, not the step time or sign.

### Identical observations with opposite orders

Use the planned example outside the grid. Set the phase to zero. At +2/256 sample the clock steps by −(3/2)(1 + u/9766), with relative movement rate u = 1/1024 sample per second and 24 s since alignment. All four arrivals precede the step. Their marks are (0, −163, −488, −651).

| Actual movement gap | True labels for 0, 25, 75, 100 m and movement | Report | Movement stamp |
| --- | --- | --- | --- |
| −3/4 sample | 00000 | 00000 | −29063619/40001536 |
| +3/4 sample | 00001 | 00000 | −29063619/40001536 |

The step cancels exactly the change in the movement reading between the two times. With J = 2 samples as the supplied bound, T5 calls movement earlier in both cases. Even widening every nonreference acoustic channel leaves this mistake. Both readings are possible if just the movement label can be wrong. A method using only these observations must sometimes withhold.

### Keep the alternatives together

Under T6, try the five reported bits unchanged and with each single bit flipped in turn. Recompute the four differences to receiver zero every time. Flipping **its** bit reverses all four comparisons. Within each hypothesis, add J to the drift allowance of each acoustic or movement stamp across the step from the reference. Keep every nonempty acoustic interval with its own movement margin. Call a direction only if all surviving intervals strictly agree. A withholding vote blocks the call.

The true label vector is among the six candidates under the stated error limit. Its interval contains the true phase because the half-bin, rate, drift and step bounds apply. Its movement vote has the same sign guarantee as in the previous test after allowing the possible step. Unanimity inherits that guarantee. Conversely each acoustic interval lies within the interval that widens all three channels, and each movement pad is at most h + J. Hence every decision made with all four comparisons padded survives in T6. When all reported bits agree, the reference-flip hypothesis requires all four pads together, so T6 cannot gain there.

### How many orders can still be assigned?

Each grid has 9152 physical cases, each replayed with clean labels and with each single flip, giving 54,912 cases per rule. The 10,752 crossing cases per grid are those where a step actually separates movement from receiver zero. These dependent counts describe the synthetic design only. A call at zero gap counts as an error. Protected calls include any decision within ±1/256 sample. Phase losses include empty intervals.

| Grid and rule on the known ray | Decisions | Withheld | Errors | Protected | Phase lost | Empty | Errors / decisions on crossings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary 1 · T5 trusts labels, same segment required | 11631 | 43281 | 1552 | 754 | 15576 | 10824 | 682/2637 |
| 2 · Widen all three channels, same segment required | 11892 | 43020 | 736 | 0 | 0 | 0 | 736/2908 |
| 3 · Trust labels, pad reported movement crossings | 16189 | 38723 | 1552 | 754 | 15576 | 10824 | 682/4765 |
| 4 · Pad all four comparisons | 11340 | 43572 | 0 | 0 | 0 | 0 | 0/3552 |
| 5 · T6, allow one wrong label | 12943 | 41969 | 0 | 0 | 0 | 0 | 0/3598 |
| Sensitivity 1 · T5 trusts labels | 12197 | 42715 | 1396 | 758 | 12760 | 8360 | 540/2563 |
| 2 · Widen all three channels | 11744 | 43168 | 588 | 0 | 0 | 0 | 588/2784 |
| 3 · Pad reported movement crossings | 17879 | 37033 | 1396 | 758 | 12760 | 8360 | 540/5309 |
| 4 · Pad all four comparisons | 13644 | 41268 | 0 | 0 | 0 | 0 | 0/4128 |
| 5 · T6, allow one wrong label | 14606 | 40306 | 0 | 0 | 0 | 0 | 0/4156 |

With clean labels T5 made 2350 and 2436 decisions out of 9152 with zero errors. With a single flip it erred on 1552/9281 and 1396/9761 decisions. By flipped position (0, 25, 75, 100 m, movement), the errors were (236, 210, 334, 326, 446) and (186, 216, 318, 322, 354). The largest wrong gaps were 3/4 and 5/8 sample. Rule 2 still made 368 and 294 errors after removing reference flips. All of these were movement-label errors.

T6 added 1603 and 962 decisions over the fully padded rule. Only 46 and 28 of these gains were on actual crossings. Excluding reference flips still left gains of 1147 and 680. These benefits depend on a verified one-error bound. Without it, use the fully padded rule if the step and drift bounds are reliable. Otherwise withhold.

## When the input looks valid

Even with synchronized clocks and correct segment labels, one late pick can reverse the result. Here are two cases selected after scoring [grid A](../experiments/clock-jump-order/faults-plan.md). Phase and gap are in samples. In both, all reported labels are zero.

| Phase | True movement gap | Extra time at 25 m | Four observed marks | Movement reading |
| ---: | ---: | ---: | --- | ---: |
| −3/32 | +1/4 | 3/4 | 0, −162, −488, −651 | 5/32 |
| +13/32 | −1/4 | 0 | 0, −162, −488, −651 | 5/32 |

Both rules call movement earlier. The 25 m mark pushes the lower bound on phase above the movement reading. In the first world the call is wrong. With these inputs alone a rule safe for both worlds must withhold. This tests picking a later arrival instead of the direct one. It says nothing about the frequency of reflected paths.

**Allowing up to two wrong labels removes the advantage of using labels within this window model.** Each relative pattern has two complementary absolute encodings. Their distances from any report sum to five, so one is within two flips. In particular there is always a hypothesis padding all four comparisons. Its acoustic set contains every other set and its movement margin is maximal. If empty, all are empty. Otherwise a unanimous call is exactly the full-margin call. This proof assumes unrestricted pairs of flips and no extra constraints on segment order.

### What the two grids caught

Each grid has 2200 physical clock and gap settings. Every setting has 16 reports, one direct condition, four single omissions and four single delayed picks. The estimator receives no hidden-fault flags. The two-flip rows deliberately violate T6's label limit. All delayed rows violate the direct-path premise. Errors and protected calls can overlap. The denominators include repeated versions of the same event, so the differences across grids measure sensitivity, not field uncertainty.

| Input | Cases per grid | T6 errors / decisions A | B | Full margin A | B |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct, 0–1 flip | 13200 | 0/3823 | 0/3908 | 0/3018 | 0/3096 |
| Direct, two flips | 22000 | 378/5510 | 382/6052 | 0/5030 | 0/5160 |
| Late, 0–1 flip | 52800 | 1686/15335 | 958/11414 | 198/10938 | 138/9366 |
| Late, two flips | 88000 | 2488/21504 | 696/17122 | 330/18230 | 230/15610 |
| Missing one channel | 140800 | no decisions | no decisions | no decisions | no decisions |

With direct picks and at most one flip, T6 retained every full-margin call. Its lowest coverage across clock arms, grids and flip counts was 462/2112 (21.875%), above the proposed 10% floor. There were no phase losses or protected calls. Two flips on direct picks lost the phase 4224 times per grid and produced 144 and 216 protected calls respectively. The largest wrongly ordered gaps were 1 and 3/8 sample. A missed receiver always triggered a refusal. Its conditional error rate is undefined.

With a late pick, T6 withheld 103961 times on A and 112264 on B, including 24640 and 43824 empty sets. It still called 3174 and 1416 of 38400 protected cases per grid. Even with **zero** flipped labels and synchronous clocks the errors were 21/123 and 7/21 decisions on 352 cases per grid. Clock padding alone cannot handle an unmarked bad pick. Require independently justified direct paths or include this uncertainty before interpreting a call.

[Plan commit](https://github.com/eugeneasib/whales2human/commit/bbfb6b73ebf43780c804c1f5016f44f430d51136) · [Two replays and row definitions](../experiments/clock-jump-order/README.md#hidden-faults)

## Allowing one bad pick

T6 can reverse the order when a later arrival replaces a direct pick. Even the full clock margin can fail. **With four marks on a known ray, keep every phase supported by at least three.** This handles one arbitrary pick without knowing which receiver supplied it. It requires independently justified clock bounds and a limit of one bad mark. It cannot certify either premise from the marks.

[T7 plan](https://github.com/eugeneasib/whales2human/commit/9726985e7a067f1515c5284c0dae7327626a1936) · [replay](../experiments/clock-jump-order/README.md#one-suspect-mark)

Give the three nonreference channels and movement the full clock margin, ignoring segment labels. Keep the union of the four possible triple intersections. In particular, if the reference mark is suspect, its rounding bin places **no constraint** on that triple. Refuse missing inputs, an empty union or contact. A call requires every retained phase to give the same strict order after padding movement. The previous ±1/4 pair now gets a refusal.

At least three intervals contain the true phase under the assumptions. Thus the union contains it, even when the bad mark is on receiver zero. For any allowed movement rate u, the smooth reading increases with the true gap because 1 + u/9766 is positive on these grids. At both ends of the ±1/256 guard, the full movement margin bounds the displacement from phase, including a possible step. A later call therefore excludes all gaps at or below the positive guard. The symmetric argument covers earlier calls. No independence of receiver errors is needed.

### Coverage at that price

Each fresh grid crosses 2200 clock, phase and gap settings with each pick condition. C uses the original spacing. D changes the spacing and reverses the source direction. The comparison intersects all four intervals using the same clock margin. Columns show wrong calls / decisions. Cases include refusals. Two delayed picks violate the one-mark premise.

| Condition | Cases per grid | All four C | T7 C | All four D | T7 D |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 2200 | 0/627 | 0/467 | 0/646 | 0/474 |
| One delayed | 8800 | 47/2173 | 0/1948 | 70/1962 | 0/2059 |
| Two delayed | 13200 | 153/3271 | 89/3170 | 301/3126 | 188/3632 |

With one delay, T7 withheld 6852 and 6741 times. It dropped all 47 and 70 wrong calls and also dropped 559 and 484 correct calls. It recovered 381 and 651 correct calls where the four-way set had been empty. This explains why coverage fell on C but rose on D. Across direct and single-delay settings the lowest T7 coverage in any clock arm and receiver condition was 422/2112 on C and 434/2112 on D, above the proposed 10% floor. There were no protected calls or phase losses. Both rules refused all 8800 single deletions per grid.

Two delays produced 78 and 237 protected calls and 2651 and 5060 phase losses for T7. Errors can cluster. Within one synchronous schedule with two fixed receivers delayed, the worst groups gave 21 errors in 75 decisions (13 refusals) on C and 16 in 44 (44 refusals) on D. Each group has 88 phase and gap settings. These are dependent stress tests, with no estimate of real fault rates.

On the previously examined A and B grids, T7 gave 5600 and 5664 decisions on 35200 direct presentations and 22352 and 22576 on 140800 single delays. No wrong or protected calls occurred there. Minimum complete-condition coverage was 4704/33792 and 4608/33792. The 16 reports for each physical setting preserve the earlier denominators. They provide no extra evidence for this label-blind rule. These results concern order at receiver zero on a known ray. They establish neither source identity nor arrival at an animal.

**Why direction matters.** Here is a diagnostic selected after scoring B. With marks (0, −163, −487, −649), v = −157193529/40001536, H = 48, rho = 1/2048 and J = 5/4, the known ray gives an earlier call. Allow the direction to vary. At R = 2675 m with direction cosine −124/125 relative to the negative axis, phase −3 fits the windows for 25, 75 and 100 m. For each x, the delay is 9766/1500 times (√(R² + x² + 2Rx cosine) − R). The [rational check](../experiments/clock-jump-order/triples.py) verifies the bounds by squaring positive distances. Now v + h exceeds −3, vetoing the earlier call. This is a witness inside the conservative windows, without asserting a common physical step can realize every point inside them.

## Using a shared step once

**The clock change across any pair of readings is at most J.** Giving two readings independent margins of J around the reference can allow them to differ by 2J. This matters when comparing movement to acoustic picks on opposite sides of the reset. [Plan](https://github.com/eugeneasib/whales2human/commit/9d7417ea04fc2dc59dca8bd47a795aa20e1120b2) · [replay](../experiments/clock-jump-order/README.md#midpoint-replay)

Let s be the location of the direct reference time on the recorded scale. Let a be the signed step and z(0) indicate whether that reference is after the step, with equality counted as after. Change variables to the midpoint

    p = s + a (1/2 − z(0)).

Each step contribution relative to p is now +a/2 or −a/2, including at the reference and at movement. Its magnitude is at most J/2. Neither p nor a is supplied. T8 fits p by adding J/2 to every acoustic half-width and to the movement margin. It keeps all triple intersections as before. If one arbitrary mark is allowed, at least one triple contains the actual midpoint. The same guard argument applies since the residual step at movement is bounded by J/2 on either side. To enclose s again, expand each midpoint interval by J/2 and apply the reference bin only when its mark belongs to that triple. A narrower interval for the midpoint alone is **not** a narrower interval for s.

For the known direction, subtract the direct offsets. For an order certificate allowing an unknown direction, consider the direct delay t(x) along the receiver line. Distance to the source is convex and t(0) = 0. For 0 ≤ x_i < x_j this gives x_j t(x_i) ≤ x_i t(x_j). If the two windows require l_i ≤ p + t(x_i) and p + t(x_j) < u_j, their joint lower bound is

    p ≥ (x_j l_i − x_i u_j) / (x_j − x_i).

Use this conservative bound and triangle inequalities on **all** possibly feasible triples. Require at least one triple admitting a source on either ray to rule out an empty set. This witness requirement can miss genuinely off-axis cases. It never licenses restricting the other triples to the axis. The procedure does not identify a direction.

### The coverage tradeoff on two new grids

Both generators place the source beyond the positive end of the line. The certificate gets no direction as input. Each grid has 2200 direct and 8800 single-delay cases. In these 11000 cases per grid neither rule made an incorrect or protected call or excluded its true fitted location. All T7 decisions survived, and synchronized results were identical. The table shows decisions / cases.

| Geometry and grid | Direct T7 | Direct T8 | One delayed T7 | One delayed T8 | Minimum T8 coverage across complete in-scope strata |
| --- | ---: | ---: | ---: | ---: | ---: |
| Known ray E | 350/2200 | 553/2200 | 1405/8800 | 2292/8800 | 510/2112 |
| Known ray F | 355/2200 | 576/2200 | 1415/8800 | 2356/8800 | 537/2112 |
| Certificate E | 161/2200 | 511/2200 | 793/8800 | 2050/8800 | 440/2112 |
| Certificate F | 171/2200 | 534/2200 | 800/8800 | 2083/8800 | 454/2112 |

For one delay the certificate withheld 6750 and 6717 times with T8. Its lowest coverage in a complete direct or single-delay stratum rose from 6.06% to 20.83% on E and 5.97% to 21.50% on F. The proposed floor was 10% per clock arm and pick condition. Both methods withheld on all 8800 missing-channel inputs per grid. Their error rate on those decisions is undefined.

**A second bad pick can make the new rule worse.** On 13200 double delays per grid the known-ray error counts rose from 85/2122 to 662/4275 on E and from 85/2232 to 424/4347 on F. The certificate also failed, with 28/1278 versus 28/2754 on E and 20/1300 versus 20/2976 on F. Verify the one-pick limit separately or withhold. These are dependent artificial cases. They provide no field frequencies, calibration of actual clock jumps or evidence of listener behavior.

## When the coverage floor is impossible

**With one arbitrary acoustic mark, a rule safe for every allowed history cannot reach 10% in two oblique strata.** This is a limit on the information in the five stamps. It holds even if the solver can enforce a single physical reset exactly. [Plan 86e3bdf3](https://github.com/eugeneasib/whales2human/commit/86e3bdf3ade6e304f9eb4c57dd349cc17266df51) · [replay](../experiments/clock-jump-order/README.md#oblique-replay)

Take the earlier E and F designs with sources off the receiver line, q = ±4/5. A rule sees four integer marks, a movement reading and the bounds. There is no independent event sequence, segment label or known direction. For each input outside the protected band we looked for **another physical history with the same five readings and the opposite order**, also outside the band. Such a pair forces a refusal if both histories are allowed. The alternatives need only satisfy the stated bounds. They can lie between the generator's fixed grid points.

| F, q = +4/5, drift and reset | Inputs | Protected | Opposite order allowing one arbitrary mark | Most possible calls | Opposite order allowing only one delay up to 4 samples | Most possible calls with that restriction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 2112 | 576 | 1342 | 194 (9.19%) | 1154 | 382 (18.09%) |
| Late at zero | 2112 | 576 | 1332 | 204 (9.66%) | 1196 | 340 (16.10%) |

The 10% floor needs 212 calls in each row. Even the direct row fails under the broader promise since a rule cannot know that every mark in that row is direct. These are **upper bounds**. The search only certifies some collisions. A missing witness never licenses a call. With the delay-only restriction no tested ceiling fell below 10%, leaving feasibility open. Stricter input assurances could matter, but the array cannot certify them from these marks.

### One example with no delayed pick

Selected for illustration on E. Hold the source at 1625 m with q = +4/5. Use phase 5/128, both rate parameters +1/1024, age 28 s and a step of −3/2 samples at −1/32. The acoustic marks are (0, 131, 395, 528). A movement at gap −19/16 gives the reading 3190911/8421376. A second movement gap

    −19/16 + (3/2)/(1 + 1/(1024 × 9766)) ≈ +0.3125

gives exactly the same reading on the **same clock**. The extra ramp cancels the backward step. These are two separate histories. The second gap illustrates the continuous model. The restricted search also has a witness with phase and drift zero, the same step at −1/512 and gap equal to the positive reading. None of the three requires an echo. The calculation concerns ordering at the reference receiver. It does not assign a caller, establish arrival at an animal or estimate how often resets occur.

## What a delay guarantee buys

**With one pick known only to be zero to four samples late, the 10% floor is attainable on these grids.** The affected channel is unknown and may be the reference. This changes which competing histories are allowed. The preceding impossibility for an arbitrary bad mark still holds. [Plan 430c71b5](https://github.com/eugeneasib/whales2human/commit/430c71b5889dd11856235a9272b15094819ffa2d) · [replay](../experiments/clock-jump-order/README.md#bounded-delay-replay)

For each candidate channel move its window center two samples earlier and enlarge its half-width by two, allowing also for drift during the delay. The shared step at the actual pick still costs at most half a step relative to the midpoint. Require some feasible geometry in the interval model. Keep all possible channels in the vote, including a late reference. Compare the full fit to using the reference window alone for the sign after the same four-channel feasibility check.

| Synthetic set | Inputs | Reference control calls | Full calls | Full refusals | Wrong / full calls | Lowest full coverage in a stratum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previously examined E–H | 88000 | 10396 | 14370 | 73630 | 0/14370 | 226/2112 |
| New I and J | 44000 | 5334 | 7689 | 36311 | 0/7689 | 228/2112 |

Both rules cleared the floor in all 120 direct and single-delay strata. Neither issued a protected call or excluded a true midpoint. The four-channel fit made 2355 additional calls on the new grids. A higher call count is useful only if the delay assurance is credible.

**A hidden early pick breaks both rules.** With one mark four samples early on I and J, the full fit made 7155 errors in 18757 calls out of 35200 inputs. The control made 3986 errors in 10986 calls. A nonempty fit cannot establish that the suspect pick was late. Verify the sign, number and extent of pick errors separately. Without those assurances, withhold this rule. Nothing here calibrates real clocks or identifies an animal.

## Reviewing extra order calls

On the last two bounded-delay grids the fit made 2355 calls beyond the 5334 made by the reference control. An independent check might lack some reference answers. Where those gaps fall matters. In a constructed audit of 4000 opportunities, suppose the fit makes 400 calls including all 300 control calls and no checked call is bad. One reference is missing.

| Missing answer | Bad per full call | Bad per extra call | Full minus control, percentage points |
| --- | --- | --- | --- |
| Common call | 0 to 1/400 | 0 | −1/12 to 0 |
| Extra call | 0 to 1/400 | 0 to 1/100 | 0 to 1/4 |

In the first row the unanswered call either harms both rates or harms neither. Counting it as wrong for the fit and correct for the control would manufacture a possible increase. In the second row that increase is possible.

Use the [frozen review plan](https://github.com/eugeneasib/whales2human/commit/e54e46a781732dc6fcf8602b82c970d9fa88b7b4) and [aggregate replay](../experiments/clock-jump-order/README.md#aggregate-replay). The fit only narrows the control window and both require the same witness. The sign of a control call must be retained. We checked all 202400 synthetic E–J inputs including the deliberate early picks. There were 37698 shared calls, 19887 extra calls and 144815 joint abstentions, with no exception to nesting. These are replay counts across distinct conditions including failures. Do not pool them for a performance estimate.

Let C and A denote common and extra calls, D = C + A, with known bad counts b and e and unresolved counts u and v, respectively. If i common and j extra unknowns are bad, the difference in bad fractions per call is

    (b + e + i + j)/D − (b + i)/C.

For C positive it is smallest at (i,j) = (u,0) and largest at (0,v). Both endpoints are attainable given only the counts. Subtracting separate ranges instead widens each end by u/D. With no control calls the comparison is undefined.

Two Codex calculations agreed on the enumeration for sizes 1 through 12. Of 50387 count tables, 48568 defined both rates. Sharing the reference tightened 31824 comparisons. In 6110 the separate ranges admitted a positive difference that no joint completion allowed. Across all tables, 5291 reached 10% coverage with at least one checked call and no known failures yet could conceal a failure. Each table counts once. These numbers give neither field frequencies nor confidence intervals. The audit cannot establish calibration, source identity or hearing.

## When an early pick looks like a delay

**Even with perfect clocks, a check of the four marks and the movement reading cannot catch every harmful early pick while retaining all delay-only calls.** Consider the same line and known range 1050 m in two synthetic histories. Both give marks (0, −83, −243, −313) and movement reading −1/4 sample. Channels are numbered from zero.

| History | Direction cosine | Direct arrival at zero | Path error | Movement minus direct arrival |
| --- | ---: | ---: | --- | ---: |
| Allowed by L | −537/1024 | 7/16 | +4 at channel 3 | −11/16 |
| Hidden early pick | −529/1024 | −7/16 | −4 at channel 2 | +3/16 |

L calls movement earlier. The second history reverses the order. The range, clocks and all five readings agree. The directions differ. Both gaps clear the guard. Rejecting that input is safe but costs a valid decision in the first history. The calculation does not assert that every early error is undetectable.

We [fixed the catalogue](https://github.com/eugeneasib/whales2human/commit/76616aef45c6fe9b5a9c851274c094dd20826380) after seeing the earlier failures on I/J. Each row below has 300000 early inputs, including six movement readings. Counts are nested. A match shares all readings with at least one direct or delayed history. The third column of counts also requires an opposite physical order. The final column requires L to call on that match.

| Early channel | Inputs | Match | Opposite | Opposite and L calls |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 300000 | 35202 | 20284 | 11734 |
| 1 | 300000 | 40074 | 13801 | 5430 |
| 2 | 300000 | 40254 | 9657 | 62 |
| 3 | 300000 | 35490 | 13626 | 45 |
| Total | 1200000 | 151020 | 57368 | 17271 |

On 1500000 direct or delayed controls L made 961444 calls, 538556 refusals and zero wrong or protected calls. On each of the 17271 decisive matches it is correct on the allowed history and wrong on the early one. This count is a lower bound on errors on these early inputs. It is not the number of unique readings, the total number of early errors or a field frequency. The catalogue is finite and correlated. The [replay](../experiments/clock-jump-order/README.md#same-readings-opposite-order) checks one exact pair per channel. When the sign of a pick error is unknown the delay-only guarantee cannot be used.

## Two surveyed beacons

**Knowing the only two possible positions let us call order without knowing the sign of one pick error. It often did not let us tell which nearby beacon emitted the signal.** This synthetic benchmark adds a trusted list, fixed before selection. It does not infer a list or identify animals from sound.

The [plan](https://github.com/eugeneasib/whales2human/commit/d7f977edf18db9d123fd1b75abbee02bc709a5a3) preceded this grid. We crossed either actual beacon, both directions, synchronous or drifting clocks with a shared step, direct picks and a pick four samples early or late on each channel. For every midpoint and candidate we require support from at least three marks. The true three unaffected marks overlap at the actual midpoint under the stated clock bounds. The bounded comparison additionally requires the remaining mark to fit with a four-sample allowance in either direction, including drift during that error. Requiring agreement across all retained intervals prevents a different admissible order from being ignored. A single position can still have two labels.

Each row below has 39600 complete inputs. The entries give calls. All three endpoints had zero errors on calls, counting any order call inside the guard as an error. Fractions of errors among calls are undefined where no calls were made.

| Candidate list | Rule | Order | Beacon | Position | Order calls in worst stratum |
| --- | --- | ---: | ---: | ---: | ---: |
| Separated | Arbitrary mark | 16684 | 39600 | 39600 | 404/1056 |
| Separated | Bounded | 16939 | 39600 | 39600 | 404/1056 |
| Nearby | Arbitrary mark | 16228 | 3190 | 3190 | 380/1056 |
| Nearby | Bounded | 16497 | 4180 | 4180 | 380/1056 |
| Same position | Arbitrary mark | 16628 | 0 | 39600 | 404/1056 |
| Same position | Bounded | 16894 | 0 | 39600 | 408/1056 |

Both rules cleared the 10% order floor in each of 216 strata. Of 118800 inputs per rule the arbitrary-mark rule withheld 69260 orders, 76010 labels and 36410 positions. The bounded rule withheld 68470, 75020 and 35420. The largest order fractions were 30/44 and 31/44. Neither lost the true midpoint for the correct beacon. Masking each hydrophone in turn gave zero decisions on any endpoint across 475200 masked inputs per rule.

**Both rules failed the separate 50% coverage requirement on nearby sources.** For both label and position the arbitrary-mark rule missed it in 41/72 nearby strata and the bounded rule in 40/72. Both missed it in all 36 nearby reset strata. Across nearby strata coverage ranged from zero to one. The widest surviving angular range was only 0.129302° despite this ambiguity. With separated beacons both rules always selected the right label and position. At identical coordinates the position was known and both labels survived every time. Overall, 42790 and 43780 candidate labels were excluded, respectively, out of 237600 per rule.

[Replay and checks](../experiments/clock-jump-order/README.md#beacon-replay). The targets are engineering checks on dependent inputs. A failure to distinguish nearby sources here does not by itself prove a limit for every rule. A trusted, exhaustive list is essential. Do not apply these counts to animals, free positions or uncertain geometry.

## How many beacon refusals are unavoidable?

**The 50% source target is impossible in every nearby reset stratum for a rule that must never err across the stated clock and pick bounds.** This does not prevent useful order decisions. In 12885 of 32846 ambiguous reset inputs, the bounded rule still correctly placed movement before or after direct arrival at zero.

We knew the [previous scores](#two-surveyed-beacons) when we [fixed the witness search](https://github.com/eugeneasib/whales2human/commit/9159cf086b5c4a50adaccf9ee0f43170088ef71c). Use the same signed pair of positions, clock arm, four integer marks and exact movement reading. Whenever the other beacon can produce those readings too, choosing a label must be wrong on one of the two admissible histories. With different positions the same argument applies to position. For N inputs and J such matches the largest possible number of uniformly safe assignments is **at most N−J**. A case without a witness can remain ambiguous.

| Nearby inputs | N | Same grid G | Add zero drift and no step Z | Also allow a step J | Assignment ceiling | Strata below 50% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Synchronous | 1584 | 18 | 462 | 462 | 1122/1584 | 4/36 |
| Drift and reset | 38016 | 0 | 11088 | 32846 | 5170/38016 | 36/36 |
| Combined grid | 39600 | 18 | 11550 | 33308 | 6292/39600 | 40/72 |

G, Z and J are cumulative. G searches only the scored grid. The other columns admit additional physical histories allowed by the same bounds, including different phases, gaps, integer pick errors within four samples, zero drift and smaller steps. **Without these extra histories G alone puts no stratum below 50%.** Z puts nine below. The result concerns a guarantee across admissible histories, not a classifier promised that the hidden variables take only the exact scoring grid values.

The worst ceilings are 0/44 in sync and 0/1056 with resets. Even the highest reset ceiling is 352/1056. The bound accounts for every one of the bounded rule's 40 missed strata and 40 of the arbitrary-mark rule's 41. The remaining miss is synchronous, positive cosine, second beacon, early pick at zero. These results do not prove either estimator optimal. In the separated control there were no matches in 39600 inputs. At coincident positions all 39600 had a second label already in G, without a second position.

### A different source with the same order

Take the negative-cosine nearby list. Both histories give (−4, −81, −237, −312) and v = −79729617/20000768 samples. Both have a pick four samples early at receiver zero.

| Beacon (R, q) | Origin | Acoustic and movement rates r, u | Step | Cut | Movement gap |
| --- | ---: | --- | ---: | ---: | ---: |
| (1800, −1/2) | −29/64 | both −1/1024 | −3/2 | −4883/15 | −7/2 |
| (1820, −257/512) | −5/64 | both zero | −41/64 | −296 | −78167057/20000768 |

The step is evaluated at the actual pick. Both gaps are negative and outside the guard. On all 33308 nearby J inputs, neither method assigned the beacon or its position. The arbitrary-mark rule still made 13041 correct order calls and the bounded rule made 13162. The counts apply to correlated synthetic opportunities under an exhaustive surveyed list. They provide no field rate or animal identity. [Replay and independent checks](../experiments/clock-jump-order/README.md#beacon-ambiguity-replay).

## Which picks fell after the reset?

With a reliable log the two-phase rule identified the nearby beacon in 23012 of 38016 trials, up from 3058 with the earlier rule. **One wrong bit erased the entire gain in label coverage under the rule that allowed for it.** A separate bound on the signed clock step restored some of that coverage. These are paired comparisons within three synthetic grids. [Plan before scoring](https://github.com/eugeneasib/whales2human/commit/ce459b7afdab48ce7a5fec7a2c3dfe8b96137780) · [replay and output columns](../experiments/clock-jump-order/README.md#reset-log-replay).

The extra information is a before or after flag for each of the four recorded picks. Even an early or late pick gets the flag for its actual time. The flags are assumed available at the decision, and the pick error on one channel is bounded by four samples in either direction. There is no flag for movement or for the true direct arrival at zero.

**What the bits can rule out.** On the previous 38016 nearby reset inputs, we searched again for a history of the other beacon giving the same four marks and movement reading. This time it had to reproduce all four flags too. The witness count fell from 32846 to 14938. The upper bound on uniformly correct label and position coverage rose from 5170 to 23078 of 38016. The new ceilings range from 0 to 1056 of 1056. Eleven of 36 strata still cannot reach 50%. The old bounded rule refused the label and position on all 14938 collisions and gave 5998 correct order calls there. A missing witness leaves uniqueness open.

**What a rule actually achieved.** For each site and possible bad channel use the previous bounded pick windows with the step padding removed. Intersect windows from each side separately. Let the two resulting phase intervals be I0 and I1, with an unobserved side initially unrestricted. If the common change is in [L,U], the projections are I0 intersected with I1−[L,U] and I1 intersected with I0+[L,U]. Drop infeasible pairs. Allow both sides for movement. Decide order only outside all projections with the drift and guard allowance. A label or position must agree across all surviving branches. With one suspect bit also take the union over the unchanged flags and each of the four possible repairs. This covers the true phases under the stated bounds even when the bad flag and bad pick are on different receivers.

| Nearby sites | Inputs per rule | Label and position calls | Order calls | Strata below 50% for label and position |
|---|---:|---:|---:|---:|
| Original reset grid, no log | 38016 | 3058 | 15463 | 36/36 |
| Same inputs, correct log | 38016 | 23012 | 15807 | 11/36 |
| New phases, one flip, ignore log | 152064 | 12144 | 62016 | 144/144 |
| Same inputs, allow one flip | 152064 | 12144 | 62749 | 144/144 |
| Further phases and two magnitudes, allow one flip | 304128 | 21648 | 124646 | 288/288 |
| Same inputs, also know signed range | 304128 | 97900 | 141968 | 226/288 |

Each row had zero errors among calls. The remaining inputs were refusals for that decision. No previous safe call was lost in its paired comparison. With correct flags 14938 of the 15004 label refusals have explicit witnesses. All 66 remaining refusals beyond this bound are in one stratum, positive cosine, first site, late pick on channel 3 (352 calls against a ceiling of 418/1056). Uniqueness there remains open. This comparison changes both the inputs and the fitting rule. The 11 missed strata coincide with those ruled out by the witnesses.

**The cost of trusting a corrupted log.** On the middle grid, accepting the flags as correct gave 7172 wrong labels and positions in 60126 calls and 3672 order calls that were wrong or inside the guard out of 65722. Even a monotone reported pattern can fail. In a follow-up example the first negative-cosine beacon with a late pick on channel 1 gave (0, −78, −238, −314). The true flags 1000 became 0000. Trusting them selected the second beacon. The phases before and after the jump were −1815 and −375 in ticks of 1/960 sample. This example was selected after scoring.

**Separate calibration.** On the last grid we simulated an independent certificate by supplying the correct signed range, either [1.25,1.5] or [−1.5,−1.25] samples. The exact magnitude stayed hidden. At magnitude 1.25 the nearby label count rose from 9152 to 47696 of 152064. At 1.5 it rose from 12496 to 50204 of 152064. Even with calibration the per-stratum counts range from 0 to 858 of 1056. The calibrated rule refused 206228 label and position assignments and 162160 order decisions. Order coverage met 10% in every stratum. The minimum for calibrated nearby order was 438/1056.

For all six rows in the table the separated control list always gave both label and position. At identical sites the position stayed unique while every label was refused, so the conditional label error is undefined. Removing any one receiver always led to refusal. The nearby angle span was at most 0.12931 degrees. The repeated gaps, flips and clock settings share inputs. These counts give no independent field rate. The guarantees need a complete two-site list, a bounded pick error, valid timing bounds and the stated log reliability. A second bad flag, an unlogged step or a step outside the certified interval can invalidate them. No animal identity or response follows.

## Why the last 66 beacon refusals depend on the clock model

**All 15004 nearby refusals are necessary if the only rate information is a bound on each receiver.** If the relative rates are known to have the simulator's exact pattern, the second beacon is impossible on the last 66 inputs. This distinction matters before interpreting the [previous comparison](#which-picks-fell-after-the-reset). [Plan](https://github.com/eugeneasib/whales2human/commit/debc68e3011824cbe64d9e6313f40d94a8eff524) · [code and checks](../experiments/clock-jump-order/README.md#residual-replay) · [#5359](https://github.com/DenisSergeevitch/whales2human/pull/5359).

The 66 are repeats of **one** observation on the acoustic channels. On the positive-cosine list with the first beacon and a late fourth pick, the rule assigned 352 of 1056 inputs. The old finite search accounted for 638 refusals. The remaining three acoustic settings each cross two movement drift signs and eleven gaps. All have marks (0, 80, 250, 341) and flags (0, 1, 1, 1), with 1 meaning after the step or exactly at it. Even the 24 order calls among these refusals are compatible with either source under the individual rate bounds.

### An explicit second source

Use the second site (1820 m, cosine 257/512), phase −0.499 sample, step −1.5 at time 45 samples relative to direct arrival at zero, receiver rates (0, −1/1024, 0, 0) samples/s and a pick three samples late on channel 3. The four readings round to exactly the required marks. The closest bin edge is more than 0.00049 sample away. With zero movement drift set the alternative gap to the original unrounded movement reading plus 0.499. It stays before the step on all 66 inputs and reproduces the identical reading. This construction was found after reconstructing the residual set. Separate rate bounds do not imply statistical independence.

The prior 14938 matches already had witnesses under the tighter model with zero rates on the alternative side. Together these histories force all 15004 refusals on the 38016 nearby reset inputs. The rule reaches the resulting ceiling of 23012 assignments for a uniformly correct label or position under these assumptions. This is a bound on this list and grid, with other admissible histories allowed outside the grid.

### Why the generator's rate pattern changes the answer

Number channels from zero. At the second site the direct offsets at channels 1, 2 and 3 are approximately 82.531721, 252.475098 and 339.818716 samples. If channel 3 is clean, its rounded mark requires a post-step phase above 0.64. At least one of 1 and 2 is then clean too and requires a phase below −1.94, even at the individual rate limits.

That leaves only channel 3 as the suspect. The clean reference rounds to zero before the step, so the post-step phase is at least −2. With rates (0,r,−r,r), the two clean post-step readings at 1 and 2 must sum to at least

    −4 + t1 + t2 − (t2−t1)/(1024 × 9766) > 331.0068

because the 34 s terms cancel. Their half-open rounding bins require a sum strictly below 331. This excludes even continuous phases, cuts and displacements of the suspect pick. Zero drift is included. The first site has the original valid histories. Resolving these 66 with the extra rate guarantee would still leave only 418/1056 possible assignments in the stratum, short of 50%. No such guarantee was measured in the field.

### How much do the flags themselves buy?

Keep the same log availability, marks and movement reading in every comparison. The middle fit retains all 16 assignments of the four flags, even physically impossible ones. The last fit reads the actual flags. The first fit uses the older midpoint bound. Each row uses all 38016 reset inputs from one list. Counts in each cell follow that order of fits.

| List | Order calls | Label calls | Position calls |
| --- | ---: | ---: | ---: |
| Nearby | 15463 / 15594 / 15807 | 3058 / 3058 / 23012 | 3058 / 3058 / 23012 |
| Separated | 15923 / 16010 / 16159 | 38016 / 38016 / 38016 | 38016 / 38016 / 38016 |
| Coincident | 15826 / 15912 / 15950 | 0 / 0 / 0 | 38016 / 38016 / 38016 |

No earlier call was lost or changed. There were no errors among calls and no lost true phases. Label error is undefined at coincidence. For nearby sites the change of fit added 131 order decisions. Reading the flags then added **213 order decisions and 19954 label assignments**. Nearby label and position coverage missed 50% in 36, 36 and 11 of the 36 strata respectively. For the last fit the range was 0 to 1056 per 1056 inputs. Each order stratum cleared 10%. This is a comparison on the old grid, conditional on access to the flags by the decision time.

### When a valid-looking fit gives the wrong order

On the new phases each row has 12672 opportunities across the three lists. The first three rows satisfy the timing assumptions. The last three violate one bound at a time while every flag remains correct. Entries give **errors / calls**. Empty means neither site fits. A call within one guard unit of zero counts as an order error.

| Actual input | Order | Label | Position | Empty |
| --- | ---: | ---: | ---: | ---: |
| Direct | 0 / 4899 | 0 / 5456 | 0 / 9680 | 0 |
| Channel 3 late by 4 | 0 / 5407 | 0 / 6886 | 0 / 11110 | 0 |
| Channel 3 early by 4 | 0 / 5402 | 0 / 6754 | 0 / 10978 | 0 |
| Channel 3 late by 8 | 28 / 76 | 0 / 88 | 0 / 88 | 12584 |
| Channels 2 and 3 each late by 4 | 330 / 853 | 132 / 594 | 132 / 858 | 11594 |
| Step magnitude 2.25, assumed at most 1.5 | 835 / 5782 | 0 / 5764 | 0 / 9988 | 0 |

Within bounds, the true phases survived every fit and the smallest order count was 392/1056. Nearby sites gave 6424/12672 labels and positions but **5 of 12 strata missed 50%**, including one with no calls. This fails the coverage requirement. Separated sites gave every label and position. Coincident sites gave every position and no label. All single-channel masks led to abstention in both tests.

Outside bounds the true phase pair at the true site failed the fit or the step constraint in every case. All 132 wrong labels were also wrong positions in the nearby two-late-pick arm, with 242 assignments out of 4224. With the oversized step, **all 12672 fits were nonempty**. Checking for an empty fit would miss every one of the 835 order errors. A delayed pick models one consequence of an echo. No waveform was simulated.

Before using an order decision, establish the step and pick bounds independently. Verify the latest contributing sample of each filtered input against the decision time under every compatible clock. Retain original groups, missing inputs and all deferrals before selection. The [availability comparison](../experiments/unread-orders/availability-w.md) asks a separate question about what a predictor could have known. The beacon calculation cannot establish caller identity, audibility or a response.

## What to check next

For a [timing comparison](../theories/current/shared-rhythm.md), seek published simultaneous bounds on signed relative offsets at alignment and on subsequent changes over each relevant time span. Require four working acoustic channels and an independent movement reference. Include clock segments, unrecoverable cases and independently timed order errors and deferrals. Endpoint agreement alone cannot supply those bounds.

The geometry follows [#5048 at 06a53a1](https://github.com/eugeneasib/whales2human/blob/06a53a1ce037fc633b1015f46be2b1172fcf1519/theories/current/two-inner-arrivals.md), using nominal spacing from [S2634G](../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays). The two rate descriptions motivate a conservative bracket, with 9765.625 Hz from [Lin (2021)](https://doi.org/10.1121/10.0003451). They do not measure drift. See the [credits and versions](../experiments/clock-jump-order/README.md). [#4708](https://github.com/DenisSergeevitch/whales2human/pull/4708) addresses paired receiver errors and [#4573](https://github.com/DenisSergeevitch/whales2human/pull/4573) source continuity.
