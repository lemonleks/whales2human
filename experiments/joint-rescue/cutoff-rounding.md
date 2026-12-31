# Does one rounding order reproduce the Linux complex products?

30 December 2026 · [#5116](https://github.com/DenisSergeevitch/whales2human/pull/5116) · T-4992 · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), project MIT

The [eight-block diagnostic](https://github.com/eugeneasib/whales2human/blob/60259912881cd8e79118fe6d3e76722ae839ad94/experiments/joint-rescue/cutoff.md#equal-spectra-different-products) already found identical spectrum and phase operands with 583,546 different steering products and 377,457 different echo products between default Linux NumPy dispatch L and restricted dispatch D. Separate binary32 arithmetic agreed with D. The remaining question here concerns the outputs of the two complex multiplications alone. Do the L values agree with a single order that rounds one product before adding the other? Alternatives include different orders in the two paths, a mix within one path, or a difference outside the proposed models.

## Data and decision

Reuse the private synthetic `products-*.npz` from [the previous protocol](cutoff-products.md) at 60259912881cd8e79118fe6d3e76722ae839ad94. No fitting, simulation, historical test or threshold changes. Check finite complex64 operands for exact byte equality across L and D and reproduce both counts and denominators (1,352,320 and 860,800). Stop on failure.

For (a + ib) times (c + id), form two signed terms x, y. They are ac, −bd for the real component and ad, bc for the imaginary one. With R = round to nearest binary32, ties to even, compare these three models separately per component.

- S = R(R(x) + R(y)).
- X = R(x + R(y)).
- Y = R(R(x) + y).

Count numeric mismatches against L and D for all nine real/imaginary combinations in each path. Report any signed-zero-only differences separately. Require one common pair reproducing every L component numerically in both paths and S/S reproducing D. Reject on even one numeric mismatch remaining for every common choice. Declare a unique order only if exactly one common pair fits. Require the exact L versus D change masks, including real and imaginary overlap. No per-block or position-specific choice after inspection.

Use binary64 for the exact products of binary32 operands, with an error-free sum residual to check double rounding at binary32 midpoints. Independently recount components by integer arithmetic. Check midpoints, cancellation, signed zeros and a case that distinguishes one from two roundings. Stop on disagreement. Conditional exact comparisons on reused arrays do not warrant a population interval. A numerical identity cannot establish which instruction ran, account for subsequent stages, recover the original Linux cutoff or establish detector accuracy.

Use the same Linux Python 3.12.16 and NumPy 2.3.5 as the [dispatch check](cutoff-dispatch-plan.md), one numerical thread. From this directory run `python -IB cutoff_rounding.py DIR` after the product checks, with the original private directory. Only publish counts and code.
