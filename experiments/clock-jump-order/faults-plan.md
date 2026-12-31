# T-5119 · Can the clock rule detect its own failures?

30 December 2026 · @eugeneasib with Codex · synthetic stress test

We saw the [one-label results](https://github.com/eugeneasib/whales2human/blob/074c9176f9e3357427b9bbfd55dd818fbbf6db74/discoveries/clock-jump-order.md#one-wrong-segment-label) and the [four-channel geometry check](https://github.com/DenisSergeevitch/whales2human/pull/5048). No scores from these new grids. The question is still the order of movement versus **direct** arrival at receiver zero when all available readings are in. An unmarked second label error or a late pick may escape the empty-set veto. The rival is that either all such reversals are rejected or the full clock margin suffices. No recordings, biological prediction, caller, recipient, identified animal, independent encounters or absence test. See [credits](README.md#inputs-and-credit) and [timing guide](../../theories/current/shared-rhythm.md).

## Two fixed grids

Use [the previous model and rules 4 and 5](labels-plan.md). Source beyond the four receivers on the known positive ray. Positions x = (0,25,75,100) m. Direct times t = −9766 x / 1500 in samples from physical direct arrival at zero. Gap d is movement time in these units. Cross every factor in each grid without tuning. Use i = −4,…,3.

| Grid | Range (m) | Phase s | H (s) | rho in samples/s | J, delay D (samples) | Positive gaps in 1/256 sample | k |
| --- | ---: | --- | ---: | --- | --- | --- | ---: |
| A | 1475 | (4i+1)/32 | 32 | 1/1024 | 3/2, 3/4 | 1,4,64,256,1024 | 4 |
| B | 2675 | (4i+3)/32 | 48 | 1/2048 | 5/4, 5/4 | 1,5,96,320,896 | 5 |

Use zero and both signs of each gap. One synchronized control per phase and gap (rho = J = 0, no step). For the reset arm cross r = ±rho, u = ±rho independently with a = ±J and cuts c in {−9766/30, −k/256, k/256}. The control uses r = u = a = 0. Take z(p) = 1 if p ≥ c and 0 otherwise, identically zero for controls. At times p with rates b use

    y(p,b) = s + p + b (H + p/9766) + a (z(p) − z(0)).

For each physical case use nine input conditions. First all four direct picks. Next remove each receiver separately, both its mark and its label. Finally substitute a late pick on each receiver separately, at p = t + D instead of t there. This is a timing perturbation representing a missed direct path and a later reflected pick, not a waveform or propagation model. Evaluate both the clock and its label at p, including when a delay crosses the step. Keep the physical origin z(0) and target fixed even for a late reference. Use rates (0,r,−r,r) and marks floor(y+1/2), leave the integer reference mark as observed even if nonzero. Movement v = y(d,u) unrounded.

Take the five labels z(p) in receiver order then movement. Issue 16 reports, unchanged, each single flip, then every unordered pair of flips. A pair represents one fault affecting two labels, with no frequency assumption. Apply deletions last, retaining repeated inputs in that negative control. Count one presentation per grid, physical case, input condition and report. Include all, no exclusions. These are dependent conditions. Show ranges across grids and per-index counts, no binomial intervals.

## Frozen decisions and failure

Use only marks, v, reported labels, H, rho, J and the fixed geometry. No access to fault identity, cut, delay, errors, gap, phase or rate signs. Reuse [labels.py at 074c9176](https://github.com/eugeneasib/whales2human/blob/074c9176f9e3357427b9bbfd55dd818fbbf6db74/experiments/clock-jump-order/labels.py). T6 assumes at most one label error, deliberately even when that claim is false. Try unchanged and each single repair. Full margin ignores all labels. With e = 1/256 use base widths (480,486,498,504)/960 plus ceil(960 rho (H+x/1500))/960 on nonreference channels. Add J for each disagreement with the hypothesized reference. Intersect the four half-open windows centred on mark minus direct time with these half widths. For [L,U) nonempty, use h = e + rho (H + e/9765.625) plus J if the movement label differs from this reference. Full margin adds J to all three nonreference channels and to h. Require v+h < L for earlier or v−h > U for later under **every** surviving hypothesis.

Reject missing channels first. Reject missing or negative clock bounds, absent movement, invalid labels for T6, an untrusted single-error limit for T6 or a disclosed indirect arrival before inference. These are separate interface controls. For scored inputs keep hidden faults hidden. Reject an empty set or lack of strict agreement, including contact. Never use a simulator flag as a detector. Test an inconsistent mark set, exact contact and the previous opposite-order collision as additional controls.

Per grid, clock arm, input and flip set record N, decisions, refusals by reason (missing, empty, ambiguous), wrong signs including a call at a tie, calls with |d| ≤ e, and true phase s missing from the union for complete inputs. Report errors per decision (undefined with none), coverage per N and worst absolute wrong gap. Count required refusals at missing channels or |d| ≤ e and violations separately. These observable checks do not certify every refusal as necessary. Seek a matching observable input with opposite true signs as a separate adversarial check. Algebraically check whether allowing any two repairs of five labels can beat the full margin under these same symmetric windows.

Within scope (four direct paths and zero or one wrong label), one error, protected call, lost phase or dropped full-margin call defeats T6. Require at least 10% coverage in each grid × clock × flip-count arm for direct in-scope cases. This proposed engineering floor asks for slightly more than half the coverage offered by just the two farthest signed gaps among eleven. A missing channel must always give a refusal. Tabulate outside violations separately, including combined faults. One wrong sign defeats **unconditional** use. No identity, range or free-angle claim from this axial check.

Use Python 3.11+ from the root, standard library with assertions. Run `python3 -I -B experiments/clock-jump-order/faults.py` and `python3 -I -B experiments/clock-jump-order/faults_check.py` and compare every count using rational and integer arithmetic. A repair requires a fresh test.
