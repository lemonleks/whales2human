# Can a clock alarm catch a hidden reset before an order decision?

31 December 2026 · @eugeneasib with Codex. Synthetic timing methods only. [T-5119](../../discoveries/clock-jump-order.md) tests order given a step bound. The [published stress arm of #5359](https://github.com/eugeneasib/whales2human/blob/f95e1c068b1015ed442dd92aba81fe38591c4087/discoveries/clock-jump-order.md#when-a-valid-looking-fit-gives-the-wrong-order) already showed 835 errors in 5782 order calls at a step of magnitude 2.25 with a bound of 1.5. No fit was empty. This separate question concerns detection, the precision of an external instrument and what to do when it is uncertain. No new recordings, field rate, caller, listener, response or absence claim.

## 1. Can the same inputs be safe?

Reproduce those 12672 direct inputs using [midpoint.py](../clock-jump-order/midpoint.py) and [triples.py](../clock-jump-order/triples.py), Git blobs f47ebc35fe8e228d2c8a73e3259389cfb3666b22 and b462410b2e47ede3682e2bfe6714fa58737af121. Use the [geometry and credits](../clock-jump-order/README.md#inputs-and-credit) of T-5119. Speed 1500 m/s, 9766 Hz, line 0,25,75,100 m. First site (1800 m,256/512), second far (2800,288/512), near (1820,257/512) or same as first. Reflect both cosines together. Use each true label. Direct acoustic offset t at x is 9766/1500 times (sqrt(R²+2Rxq+x²)−R).

Cross both signs of step A, receiver and movement rates r,u each ±1/1024 sample/s, cuts c in {−9766/30,−1/4,1/4}, phases s=(16i+13)/64 for i=−2 through 1, gaps d=n/256 for n=0, ±1, ±64, ±384, ±896, ±1536. For offset z use

    s + z + h(34 + z/9766) + A(1[z ≥ c] − 1[0 ≥ c])

with h=(0,r,−r,r) at the actual picks t+e, and h=u at movement d. Floor acoustic readings after adding 1/2, retain their four exact side bits and unrounded movement reading. Only those observations and the surveyed list are available. No true cut, step sign, error index, gap or rates. Use the exact-flag rule below at ±1.5. Separate wrong signs beyond the guard from calls inside it.

Hypothesis from the known failure geometry, before the recount. Every direct 2.25 input should have a 1.5 history, even before rounding. Permit real phases, cuts, gaps, one unknown displacement up to four samples either way and rates within the same bounds. Keep r, put the cut between the singleton and the other three at signed distance 45 or 296 samples, or outside all arrivals at ±1024. Absorb the majority shift into phase and the minority shift into one pick, including its rate. Fit movement exactly using zero movement drift. Recheck the four bits, the full readings and order on the admissible side. Any failed match defeats the universal claim. A forced detector should have zero false alarms on these admissible controls. Count distinct acoustic inputs within each list and direction as well as trials. Repeats are dependent.

## 2. What precision separates the steps?

An independent signed reading w has certified absolute error δ samples, covering initial error, drift, alignment, processing and quantization together. It must bracket the same single step and be available by the decision. Never derive it from the event being judged. For I=[w−δ,w+δ] alarm only if I misses [−1.5,1.5], clear only if I is inside, otherwise defer. Touching from outside is undecided. Compare with alarming when |w|>1.5. Use true signed steps 0 and both signs of 1.25,1.5,1.75,2,2.25,2.5. For each δ in {1/8,1/4,3/8,1/2} cross errors −δ,0,δ. Report false alarms, false clearance, detections and deferrals. Require zero false classifications and all 2.25 alarms for δ<3/8. Check sharpness at equality by identical inputs from test 1, including w. Prove the continuous bound or report only the grid. An absent or late check cannot certify a step.

## 3. Can one broken reference be tolerated?

Use the same signed steps with three simultaneous external readings of radius 1/4. Assume at most one arbitrary report among the original three. Retain the union of all pair intersections, including isolated points. If exactly two arrive on time keep their union since either one may be bad. Otherwise defer. With no compatible value defer as inconsistent. Classify the whole retained set by test 2. Compare with a single interval around the median when complete and abstain otherwise. One corrupt index cycles through all three. Cross both honest errors independently over −1/4,0,1/4 and the corrupt value over 0, A, −A, A−1, A+1. Score complete, each one missing and each singleton separately. Two corrupt controls set two readings to 0 or both to 3, the third to A, rotating the honest index. Require no false alarm or clearance within contract, full detection of 2.25 with three reports and explicit detection of unsafe decisions beyond contract. Count repeated inputs by construction. Compare certain decisions at matched availability. Check against endpoints and midpoints of the interval partition independently.

## 4. Is silence safe?

Use the geometry and schedules of test 1 on new phases (16i+9)/64 and step magnitudes 1.5,1.75,2.25. Use direct picks and ±4 on channel 3 separately. Assume a physical outer bound of 2.5. Model the median of three timely references with one possible fault by w=A+η, η=−1/4,0,1/4, certified δ=1/4. All methods have the same timing and opportunity set. Compare four signed limits for each input.

- Narrow uses [−1.5,1.5] everywhere.
- Wide always uses [−2.5,2.5], also the fallback if w is unavailable.
- Switch uses wide on an alarm and narrow otherwise, including deferrals.
- Interval intersects wide with [w−1/4,w+1/4]. An empty intersection gives no calls.

Use [the two-phase rule](../../discoveries/clock-jump-order.md#which-picks-fell-after-the-reset). In ticks of 1/960 subtract direct travel rounded outward from each mark, add ±480 and for x>0 an additional ceil(960(34+x/1500)/1024). Expand one candidate bad channel by 3840 more ticks plus ceil(960×4/(1024×9766)) for x>0. Intersect within each side of the cut, using a free phase for an unobserved side. For each site and suspect, project the two intervals subject to their signed difference in the selected limits. Use the union of feasible projections. Call movement earlier or later only strictly beyond all projections by 1/256+(34+1/(256×9766))/1024 samples. Withhold when empty or any receiver is masked. Return labels and positions separately only on agreement. At coincidence require no label and a unique position for valid limits.

Report calls, errors among calls (undefined at zero), refusals, lost true phase pairs, excluded labels, empty fits, largest angular span, mask refusals and losses against wide. Order calls within ±1/256 or of the wrong sign fail. Keep all inputs by list, sign, true site, pick, magnitude, reference error and method. Require zero errors, zero lost truth and at least 10% order and 50% distinct label and position coverage in every stratum for wide and interval. Expect interval to retain wide calls and gain order calls, and switch to fail at 1.75. Preserve all failures. Check independently with a second calculation. Use Python 3.11+ with assertions from repository root, `python3 -I -B experiments/reset-alarm/alarm.py`. No downloaded data.

## 1 January 2027 · implementation conventions for the order grids

[Original plan](https://github.com/eugeneasib/whales2human/blob/15567cbd3c88a1bed261f3d866e9f6e914e7e402/experiments/reset-alarm/plan.md) · [Boundary requested in review](https://github.com/DenisSergeevitch/whales2human/pull/5391#pullrequestreview-6577245234).

Keep the T-5119 conventions. Channel 3 is the fourth receiver, x = 100 m. Sign in a stratum is the common reflection of both cosines. Cross both reset signs inside every stratum and also report coverage by reset sign. Count a decision inside the closed gap guard separately from a wrong sign outside. Loss against Wide means losing or changing a call that Wide made. A true phase pair is retained only if its actual signed difference is allowed and the pair fits a common suspect for the true site. Count excluded labels out of two per opportunity. A single physical position can have two labels. The label floor applies only to distinct sites. Test all four single-channel masks. Report the largest remaining angular separation in degrees. The certified external bound applies to each reading, including negative steps.

For each alternative in test 1 also check the common external reading of ±1.875 at radius 3/8 for matching step signs. The stress totals were already known. No new animal data, parameter changes, tuning or test exclusions.
