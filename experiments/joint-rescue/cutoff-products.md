# Which operation first changes with Linux NumPy dispatch?

Follow-up to [#5116](https://github.com/DenisSergeevitch/whales2human/pull/5116), T-4992, 2026-12-30. @eugeneasib with OpenAI Codex. Project MIT, synthetic S4992M only.

## Known before this check

[The dispatch replay](https://github.com/eugeneasib/whales2human/blob/be601c3ba4ebc64117d56a7511280f209c3d39e1/experiments/joint-rescue/cutoff.md#linux-dispatch-follow-up) moved the cutoff through training features. On the first ten training pairs per cell, identical waveforms, delays and steering exponentials still gave 15,436 differing entries in 160 × 172 features. The earlier Windows/Linux comparison had different exponentials. A [second Windows build](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8217513038) has reproduced the WWW calibration. Neither observation tells us where the two Linux paths first diverge.

## Fixed diagnostic

Use the existing L and D samples from the [dispatch protocol](cutoff-dispatch-plan.md) with the same code at [f197f83](https://github.com/eugeneasib/whales2human/commit/f197f832ed9e44f75790dfc72182f6ad5fab0d68). Use the same CPU, package builds and thread limits, no new examples, fit or test. Repeated indices and paired windows stay together. This is a finite identity check with no interval across machines.

Prediction: multiplying the complex spectrum by the phase changes entries on identical operands in both the steering and echo paths. Alternatives include changes before the product, in filtering or reduction, or only after beam formation. Compare constants, full and selected spectra, arguments and exponentials first. Require identical operand bytes and a nonzero exact numeric mismatch for each claimed product. If either path fails this rule, reject the two-path prediction. Compare with separate real and imaginary float32 operations as a diagnostic only. Trace the steering fold, inverse transform and magnitude, and the echo channel sum, direct output and normalized beams. Report exact numeric counts, denominators and any byte-only differences.

For each runtime replace the steering waves only, echo beams only, then both with the other runtime's arrays. Compare feature entries against the donor by block (19, 24, 39, 90). Require exact self-substitution, the original 15,436 differences on common inputs and exact reconstruction of the traced transforms. Stop on failure. Any residual after joint replacement rules out sufficiency of those two arrays for exact feature agreement. Recount products and residuals independently. No inference about a specific instruction, the full training set, the historical Linux build or field accuracy.

After the [Linux replay](cutoff.md#repeat-the-linux-contrast), run from this directory using its DIR and DISABLE, with the variable unset by default. Keep intermediate arrays private.

```sh
python -IB cutoff_products.py L DIR
NPY_DISABLE_CPU_FEATURES="$DISABLE" python -IB cutoff_products.py D DIR
python -IB cutoff_products.py swap L DIR
NPY_DISABLE_CPU_FEATURES="$DISABLE" python -IB cutoff_products.py swap D DIR
python -IB cutoff_products.py check DIR
```
