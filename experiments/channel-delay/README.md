# Reproducing the channel delay test

30 December 2026 · @eugeneasib with OpenAI Codex · [Protocol](plan.md) · [Results and limits](../../theories/current/channel-delay.md)

## Inputs

Use a clean copy of this folder, CPython 3.12.7 (64-bit Windows in the original run), NumPy 2.3.5 and SciPy 1.16.3. Enable assertions. The script sets one BLAS thread per worker. Floating-point peak decisions can depend on the platform. There are no downloads or field inputs.

[Source S4955M](../../SOURCES.md#s4955m), @eugeneasib, 2026, repository MIT terms. The files scenes.py, estimate.py, d3.py, independent.py, recount.py and audit.py are unchanged from [the temporal comparison](https://github.com/eugeneasib/whales2human/tree/b39f3fbce71a354c5a65d5f9995e35d6f8331113/experiments/rhythm-mixtures). Only their imported functions and constants are needed. Their command lines and split definitions belong to that earlier analysis. New PCG64 keys and a separate geometry stream define this panel.

## Commands

```sh
python experiment.py check
python experiment.py test
python experiment.py score
python recheck.py test.npz counts.txt contrasts.txt
```

The original run called the same entry point with an isolated Python launcher and explicit package paths. Local archives check.npz and test.npz are created exclusively. Keep these out of the PR. The optional command `python experiment.py baseline` after test reads just the B decisions and writes base-prefixed summaries. The [archived B table](base-counts.txt) must equal the B rows of counts.txt. The command was used to verify the control before scoring the spatial predictions. To verify the replay compare the regenerated five text files against the committed versions.

## Audit trail

- [signals.py](signals.py) builds 11 regimes of 30 windows per group. It replays the clocks, jitter, noise, slopes, shuffle and pulse inclusion, including each omission, in a second construction. Every float32 waveform must match byte for byte. The two constructions share the pulse synthesis function.
- [experiment.py](experiment.py) shuffles all 330 windows before supplying anonymous batches of 30 to [spatial.py](spatial.py). It compares B to the original batch implementation on all 2,640 check windows. [spatial_audit.py](spatial_audit.py) recomputes peaks and fits one window at a time and projects the observations instead of the steering vectors. All three methods must agree with their respective audits on labels, exact stamps and missing slots for all check windows and 1,600 prespecified random test windows. The audit also checks estimated slopes and retained margins.
- [report.py](report.py) uses arrays for scoring and bootstrap multiplicities. [recheck.py](recheck.py) independently loops over all decisions and resamples by direct indexing. A disagreement on a count or paired interval stops the run. [audit.py](audit.py) applies the inherited engineering gates with rational arithmetic.

## Reading the outputs

- [counts.txt](counts.txt) has one row per method, regime and family. The joint states refer to forward then reverse, with C for correct, W for an issued error and R for a refusal including a partial report. CC is the paired endpoint. CR and RC count a correct report with the other direction withheld. Any W takes precedence in the wrong category. The six s-columns count sign mismatches among issued targets. Lost and gained are relative to B.
- [contrasts.txt](contrasts.txt) gives paired changes in percentage points and pointwise 95% limits for all three comparisons. [rates.txt](rates.txt) provides counts, denominators and pointwise limits for rates (%) and changes versus B (percentage points). A negative numerator is a net reduction. Resampling keeps the 30 rows, all regimes and all methods together within the original group.
- [gates.txt](gates.txt) lists failed thresholds and strict count increases separately. [delay.txt](delay.txt) reports the number of rescanned complete targets and conditional absolute slope errors in samples per adjacent channel. No reference slope exists for the rival in solo.
- Each cell has 400 complete pairs, 800 individual complete targets, 800 swaps, 800 omissions at each of five positions and 400 background and 400 edge controls. Both families share those last two controls. Never add their counts across families. The 132,000 evaluation windows come from just 400 background groups.
