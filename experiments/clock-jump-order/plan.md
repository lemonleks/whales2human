# Can a shared reset reverse arrival and movement?

30 December 2026 · @eugeneasib with Codex · exploratory synthetic methods test, version 1

## Why this test

The closest work is [#5048](https://github.com/DenisSergeevitch/whales2human/pull/5048) at 06a53a1ce037fc633b1015f46be2b1172fcf1519. We share its geometry and rounding convention and zero encounters. Even four compatible marks might not order a separate movement stamp. The distinguishing evidence would be the clock segment containing that stamp, or a bound on the change in clock error between events. In [#4708](https://github.com/DenisSergeevitch/whales2human/pull/4708) at 4e2ad7fa2885913b640a98b79164b35ab1fe79d0 the target was two receivers under paired errors. [#4573](https://github.com/DenisSergeevitch/whales2human/pull/4573) at d2792cd8cef2b1e99035c5ae718be3bc26c5cc42 concerned source continuity. See the [timing guide](../../theories/current/shared-rhythm.md).

I have seen the above synthetic arguments, including the rounding exclusions, and previously tested smooth clock drift locally. The smooth rule below is the zero differential rate case of that local rule (T3 v1.1). I chose a near-edge phase and a backward reset deliberately to seek a collision. I anticipate a failure. No grid here has yet been scored. No external records, dates, source assignments or previous outcomes are inputs. All tolerances are proposed stress levels.

The question is whether movement precedes or follows arrival at receiver zero, conditional on both time stamps being available. This is a prerequisite for a response test. There is no forecast horizon, actual caller, listener, behavioral history or biological outcome. Consider a single direct pulse with known path type and complete marks. The rival explanation is that four marks plus a shared clock, with matching checks on both ends, guarantee physical order. Test that against an unlabelled reset inside the interval. Keep the integer marks and continuous movement reading only. No acquisition sequence, monotonic sample counter or segment label is retained.

## Clock and reference rule

Units are samples. Straight receivers at x = 0,25,75,100 m. Speed 1500 m/s. Generate an axial source at +R beyond the last receiver, so delays relative to zero are −9766 x/1500. For phase s at zero in [−1/2,1/2), marks are floor(s + delay + 1/2). Subtract the recorded reference integer from every stamp. Add any common constant before doing so and use s for the resulting phase. Place movement at true gap d from arrival at zero. Its exact reading is v = s + d + b + j(d), where b is a relative initial error and j a change of clock state since that arrival. No random jitter.

To infer s, allow any R ≥ 1000 m, any direction cosine q in [−1,1] measured from the negative axis, and delays 9766 (sqrt(R² + 2Rxq + x²) − R)/1500. Retain all s with predicted arrivals in [mark − w, mark + w) where w = (480,486,498,504)/960. These are half a sample plus (9766 − 9765.625)x/1500 for rate uncertainty. Use the infimum L and supremum U over that set. Derive both by the path length bound and show attainability or approach on the axis. Check that the marks stay fixed over the specified phases. If this fails, stop and document it.

With e = 1/256, T3 calls movement earlier if v + e < L, later if v − e > U. T4 v1 replaces e by e + B + J for supplied bounds |b| ≤ B, |j(d)| ≤ J. Always withhold on overlap, contact, missing marks, empty set or unknown required bound. The common reset here affects no acoustic mark. A step within the acoustic arrivals would require a wider acoustic model. A sign is wrong if opposite d or assigned at d = 0. Separately flag a decision when |d| ≤ e, even if its direction agrees.

## Locked comparisons

Take every combination within each split, one case per phase, gap, signed amplitude a and mode. No exclusions, fitting, weighting or random draws.

- Primary R = 1000, s = (−31,−30,−29,−28)/64, d = (−512,−192,−64,−2,−1,0,1,2,64,192,512)/256, a = ±{1/16,1/2,3/2}.
- Separate sensitivity grid R = 2125, s = (−63,−61,−59,−57,−55)/128, d = (−768,−160,−32,−3,−1,0,1,3,32,160,768)/256, a = ±{1/8,3/4,5/4}. Run unchanged after primary. Both grids use the same axis. They are dependent stress cases.

For each signed a use four modes.

1. Common initial offset a already absorbed into s. b = j = B = J = 0. Check by applying a to an underlying phase s − a. This is a cancellation control at matched recorded phase.
2. Movement clock offset only, b = a, B = |a|, j = J = 0.
3. All clocks jump by a at +1/256 relative to arrival at zero and return to baseline at +4. The step applies at its left endpoint and excludes the right endpoint. Both checks at −1024 and +1024 show zero residual. b = B = 0, J = |a|, j(d) = a inside that interval and zero elsewhere.
4. Same jump plus b = a, B = J = |a|. Only the jump component cancels at the checks.

Give cases, decisions, refusals, sign errors and protected-band decisions by mode and split. Report errors per case and per decision. Count distinct (marks,v) keys admitting strictly opposite gaps beyond e within each fixed split, phase, amplitude and mode, showing a pair if possible. Test exact contact and unknown bounds separately. One false sign defeats a universal order guarantee. One collision on a single shared clock defeats unique recovery from these observations. A T4 error, a protected-band decision or loss of all decisions fails the proposed guard. Derive the reset threshold for a false earlier call and check equality. Use rational arithmetic plus a separate integer recount. Give worst cases and sensitivity by split and amplitude. No sampling error bars or empirical rates.

From the repository root run `python3 -I -B experiments/clock-jump-order/test_order.py` and `python3 -I -B experiments/clock-jump-order/recount.py` with Python 3.11+ and its standard library. If a repair becomes necessary, preserve the failed test and specify a new grid before scoring again. The next external test needs independently timed references with published bounds on paired initial errors and changes within the interval, including resets.
