# T-4801 · One outcome per randomized artificial encounter

[@eugeneasib](https://github.com/eugeneasib) with OpenAI Codex · [#4801](https://github.com/DenisSergeevitch/whales2human/pull/4801) · [Interpretation](../../theories/current/one-outcome-rhythm.md) · [Plan](plan.md) · [Causal assumptions](graph.md)

## Reproduction

Run from the repository root in an environment with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, as tested on Linux x86-64. The exact generator version matters for array hashes. No network, downloads, credentials, recordings or field results are required. Allow 1.2 GB free in temporary storage and five worker processes. The complete run took about two minutes here.

```sh
python3 -I -B experiments/one-outcome-rhythm/replay.py
```

[Replay](replay.py) works in a new temporary directory. It copies five scripts, limits numerical library threads, regenerates all inputs and compares the seven reports below with the committed files. Counts, labels and hashes must match exactly, with absolute tolerance 1e-12 on floats. Expect a final line starting with `PASS all 7 summaries`. Failures raise an exception. For manual steps copy the scripts into a scratch directory and run these commands **there**. They write new outputs beside the scripts.

```sh
python3 -I -B worlds.py
python3 -I -B worlds.py draws
python3 -I -B methods.py draws
python3 -I -B decide.py
python3 -I -B diagnostic.py draws
python3 -I -B recount.py draws
```

## Outputs

- [Passive](passive.json) gives event counts and hashes for 8,192 rows per mechanism. Worlds 2 and 4 share seeds and must be equal. [Assignments](assignments.json) gives the six arm counts and generated array hashes per setting. The two coupled worlds never supply independent replications of each other.
- [Observational estimates](observational.csv) give linear prediction gains in sample and on the second half, information in bits, a matched contrast and its residual magnitude under four assumed bias limits. These cannot identify a causal effect here.
- [Randomized contrasts](contrasts.csv) give averages over 2,000 repeats. The SE columns are mean **within-repeat** standard errors across 1,024 blocks. The Wald column is the mean per-repeat ratio. The last six columns are arm means. Stress 0 is clean, 1 has all four disturbances. Arms are relabelled by their assignment for estimation.
- [Decisions](decisions.csv) lists detections of either contrast, exclusions of both absolute magnitudes ≥0.12 and remaining inconclusive decisions. The plus and minus counts for P and Q can overlap across contrasts. P is active in 1 and 3, Q in 2 and 10. Bounds are lower for correct positive detections in active components and upper for false alerts of either sign elsewhere. Separate family adjustments are 0.05/40 per component and 0.05/12 for any alert in a fully null setting.
- [Verdict](verdict.json) records passive decisions and both simulation checks. Each has 2,000/2,000 as the lowest correct-direction count and 20/2,000 as the largest null alert count. The three-standard-error rule is calibrated here by simulation. It has no universal coverage guarantee.
- [Nested sizes](nested.csv) reports an **exploratory** diagnostic added after the main scores. It uses prefixes of the same repeats in worlds 2, 4 and 10. No fitted rules or decisions were changed. Small samples can give very low power.

[Independent recount](recount.py) uses the generated arrays without importing the estimator or reading its intermediate moments. It checks all 40,000 decisions using integer counts, 52 bounds by direct binomial tails, selected generator replays and 80 individual repeats by a scalar calculation. Analytic expectations check P, Q and first stage. This is a second implementation within the same project, without an external replication team.

No outside source data, reused outcomes, animals, live playbacks or interventions. All encounter rows are symbolic. [Plan revision](https://github.com/eugeneasib/whales2human/blob/fece3a70367c35ad51a9d342c3cfc415afd70266/experiments/one-outcome-rhythm/plan.md) preceded generation of these outcomes. Previous artificial paired examples informed the design.

## Follow-up audit

[T-5115 · Weighted missing outcomes](weighted-gaps.md) · [Plan](weighted-gaps-plan.md) · [Exact enumeration](weighted_gaps.py). Run `python3 -IB experiments/one-outcome-rhythm/weighted_gaps.py` from the repository root. This separate synthetic check has no input files. Equal missing counts admit different lower limits (+1/16 and −1/16).
