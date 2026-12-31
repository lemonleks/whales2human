# T-5146 follow-up plan · moving the fourth competing pulse alone

30 December 2026 · @eugeneasib with OpenAI Codex · synthetic development diagnostic

[Parent comparison](https://github.com/eugeneasib/whales2human/blob/7abe2f04d4887c445fb75713b301bf4b78506b74/theories/current/rhythm-mixtures.md) · [Frozen choices](selection.txt) · [Waveform specification](plan.md) · [Source S4955M](../../SOURCES.md#s4955m), @eugeneasib (2026), repository MIT terms. The upstream base is 26537f3b42a6ae776be4d55dd05fb5488e3223e5. Extend [#5146](https://github.com/DenisSergeevitch/whales2human/pull/5146) at 577a566ba6f6d7e74030e2a3d6fa8a4d81b89116 without changing the prior evaluation.

## Question and competing explanations

We saw the entire earlier evaluation. At 4 ms and 202 ms, B4.25 reported a missing fourth click on 276 of 400 complete forward P5 trains and five reverse trains. It recovered 103 pairs versus D2's 114, and issued one full label in 800 windows missing click 4. We also know about the earlier D2 deletion and timing experiments. No earlier backgrounds will be scored here.

A local collision may suppress or divert a target peak. Moving competing pulse 4 later by 64 samples alone should reduce false fourth-slot flags on complete forward P5 trains and restore paired recovery. A competing explanation is that B removes a peak near its assumed template even after the interfering pulse has moved, or that overall coverage improves only by accepting false completions. A fourth possibility is that changing the spacing breaks the competitor fit more generally. B still expects the original clock. This is a perturbation of a simulated source. A reader never receives that source's true clock, a shift indicator, or a reference window.

## Frozen design

Use the generator and decision rules committed at 37bf6f3752eb2abd7e200d6e1287a4a6677d4075 with the original selection file and hashes. Use PCG64 streams [key+j,i] as in the parent, with key 72642021 for 8 implementation checks and 72642061 for 512 new development backgrounds. Each comprises all five displacements and all 30 windows per displacement, including the 4 ms competing train in background and endpoint controls. The 202 ms target, first competing onset, all waveforms, levels, noise, delays, jitter, and every other pulse are held fixed within a background. At 16 kHz, pulse 4 of the competitor is normally 2,304 samples after target onset. Move only that pulse by 0, −64, −16, +16 and +64 samples. Regenerate in float64 and cast once. Shuffle all 150 windows using stream 5. No field data, exclusion, re-tuning, or second selection.

Use B4.25 without modification. Also run the same target fit with no removal step (A at 4.25, a matched-threshold ablation, distinct from the original A3.75 candidate). Decisions are available at window end. The control ablation cannot replace B. The forward P5 target has nominal position 2,295 with jitter ±16. The −16 shift is near the target and off the original competing grid. The −64 shift separates the centers on the opposite side. Compare both to +64 to help distinguish distance from departure from the grid. Compare reverse P5 and both W2 orders to check specificity.

## Outcomes and disconfirmation

The primary contrast is B at +64 versus B at zero, P5 only. All differences use matched whole backgrounds. Require jointly:

1. At least a 20 percentage point reduction in the fraction of all complete forward targets returned as partial with slot 4 missing, with the paired 95% lower limit above zero.
2. At least a 10 point increase in the fraction of all pairs correct in both directions, with the paired 95% lower limit above zero.
3. No increase in the count of full reports on genuine fourth omissions across both directions and at most 2% such reports. This strict count rule describes this panel only. It cannot certify noninferiority.

The effect sizes correspond to about 103 flags and 52 pairs. They require a substantial recovery relative to the 69% false partial rate and 25.75% paired coverage seen earlier. If a positive contrast has an upper limit below its threshold, count against that predicted magnitude. A missed condition precludes the joint prediction. A lower partial rate without recovered pairs could reflect different kinds of refusal. Do not equate any diagnostic effect with a successful reader.

Count the full joint table and sign errors, partial reports and reported slot 4 separately by direction, any wrong pair, direction counts, refusals, swaps, all five omissions, background, endpoints, and correct pairs lost and gained from the same reader at zero shift. Also report full versus no-removal differences and a descriptive partition of B's forward slot-4 flags by whether any assigned competing peak is within four samples of the true target time. This proximity is not proof of physical origin. Use the parent correctness and failure rules unchanged, including 90% coverage, wrong pairs at most 1%, single-direction issuance at most 5%, absolute directional gap at most two points, conditional correctness at least 99%, duration at least 95% within eight samples, shared negatives at most 1% each, swaps and each omitted slot at most 2%. Check each cell separately.

Use 256 backgrounds per target level. A single binary rate has worst-case standard error about 2.21 points under independent sampling of backgrounds. There are 1,024 opportunities per omission position and 512 pairs per family. Recompute paired effects using 10,000 resamples within level, successive PCG64(72642101) integer matrices of size 10000 by 256 in [0,256) for even then odd indices, with linear percentiles at 2.5 and 97.5. Report pointwise intervals, both level-specific effects and leave-one-background sensitivity. Inspect all cells and account for dependence. An empirical interval with identical zero endpoints gives no population upper bound.

Rebuild all five conditions independently for the eight checks and the first eight development backgrounds. Verify unshifted scenes against the original generator and disallow changes outside the displaced pulse supports. Check decisions, returned times, missing slots and accepted margins against the single-window reader on all implementation windows and the first four shuffled windows per development background for each method. Recount all decisions independently, including matched gains and losses, and recompute primary contrasts and intervals separately. Stop at any disagreement.

Use the parent Python and package versions, assertions enabled, one BLAS thread. Run `python -B shift.py check`, then `python -B shift.py dev`, then `python -B shift.py score` in the experiment directory. This is an analysis of the failure in the parent PR. It cannot extend the parent comparison to other source timings, real signals or behavior.
