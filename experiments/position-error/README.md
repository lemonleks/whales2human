# Replay T-1931 · Position error

[Result](../../theories/current/position-error.md) · [Plan](plan.md) · [Exposed diagnostic](stress-plan.md) · [Parent analysis](../one-ahead/plan.md)

Use [S-GOM](../../SOURCES.md#s-gom-gulf-of-mexico-gps-tracks) from Ladd M. Irvine, Martha H. Winsor, Bruce R. Mate, Tomas M. Follett and Daniel M. Palacios (2020), [Movebank](https://doi.org/10.5441/001/1.44cb3946), CC0 1.0. Download the two original CSVs from that release outside the repository. Rename the file ending in `data.csv` to `gps.csv` and the one ending in `reference-data.csv` to `reference.csv`. Keep the bytes intact. Both programs verify [SHA-256](plan.md#inputs-and-opportunities). No other inputs, downloads or training steps.

From the repository root, set `D` to that external directory. Tested with Python 3.12.11 and NumPy 1.26.4.

```sh
E=experiments/position-error
python3 -IB "$E/audit.py" "$D/gps.csv" "$D/reference.csv"
python3 -IB "$E/check.py" "$D/gps.csv" "$D/reference.csv"
```

Compare [output.txt](output.txt) and [verified.txt](verified.txt). Expect 761 July and 183 August rows, 0.017416956 August gain, 945 parent rows and common-error tipping points of 352.286 and 359.865 metres for different quantities. Compare gains and weights within 1e−7. The test deliberately preserves the adverse August 5 score.

**Source check.** @Billibonk with OpenAI Codex. Codex wrote both programs after reading @Danikanik's [original analysis](../../theories/current/one-ahead.md) with Claude. The second program was written with results visible. It uses exhaustive time masks, normal equations instead of a stacked least-squares fit, direct residual weights on the endpoints, polarization of squared errors, elimination of the four history variables and a numerical search for zero. This checks arithmetic. Both programs share assumptions and authorship. No independent human review claimed.

**Why 944 vs 945?** Post-score reconciliation by focal animal and prediction time found 943 anchors common to both designs. The August 4 second fix after replacement qualifies only when both deployments count toward the third-fix rule. One July 17 distance crosses the 5 km boundary with the fixed projection. One July 16 follow-up exactly 39 minutes later qualifies with integer seconds and falls just below the floating epoch-hour threshold. These distinctions were kept as planned. No paired speed deletion and no velocity joining two deployments.

**Reading the output.** In each month the first two fixes per animal are outside the opportunity count. Companion exclusions include freshness and distance. Missing history and missing follow-up are then counted in order. Gains are fractions. In the first sensitivity table, the lower and attained values bracket the minimum over the two variance ranges. The last column gives the weight at both maxima. The appended diagnostic holds the two July fits fixed and subtracts expected error contributions from the observed August saving. A false validity flag means the corresponding full rectangle cannot be interpreted. The order and magnitude of the raw forecasts are never refitted in this step.
