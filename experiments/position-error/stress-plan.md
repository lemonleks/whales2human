# Which quantity can position error buy?

1 January 2027 · Post-score diagnostic. The [first plan](plan.md) and its verdict stand. I have seen the August gain (+1.74%), the common pooled weight zero (352 m), and the scale shift on omitting 00823 (1,090 to 166 m). A pooled regression coefficient and the error saved by a locked forecast answer different questions. Do not equate their tipping points.

Before calculating the latter, keep the same July coefficients, rows and two variance classes. For an August forecast with weights w append −1 for the target, inserting a zero companion weight for the baseline. Call the resulting six-vectors b and a. The observed saving is baseline SSE minus augmented SSE. Subtract the expected measurement contribution

```text
sum_j v_j (b' D_j b − a' D_j a)
```

using the August row matrices from the plan. No refit. Report coefficients of v, the first nonnegative common radial RMS giving zero if any and the smallest remaining saving in each rectangle (check all four corners, require a positive definite corrected full August moment at the top corner for a full-rectangle reading). Compare with the original pooled weight bound under those same scales. Use all other animals, each single-animal omission, and the pair itself. Include omissions even if class support falls below the primary minimum, marked as diagnostics. Count steps, fraction of the five-satellite squared step sum on the largest animal and largest single step and whether the parent's speed filter removes either endpoint of that step. No trimming or changes to the first result.

A positive minimum means this type of expected loss bias at those scales is too small to pay for the observed saving. A nonpositive one admits an explanation within the model. In neither case is a realized biological effect identified. The short steps are proxies and the model conditions on interval selection. No bounds on correlated or sporadic errors. No causal inference. No more parameter choices from these data.

Replay with `python3 -IB experiments/position-error/audit.py gps.csv reference.csv` (diagnostic appended). In `check.py` rebuild the signed error contributions from the weights placed directly on each fix and verify the scale and direction of the diagnostic. Compare to 1e−7 in squared km/h after summing predictions.
