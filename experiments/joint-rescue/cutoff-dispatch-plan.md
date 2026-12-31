# Can NumPy dispatch alone reproduce the earlier Variable cutoff?

30 December 2026 · @eugeneasib with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md) · [#5116](https://github.com/DenisSergeevitch/whales2human/pull/5116) · [S4992M](../../SOURCES.md#s4992m)

This is an exploratory follow-up to the [crossed replay](cutoff.md) at [1093481](https://github.com/eugeneasib/whales2human/commit/1093481b206cc1afeb47183d7154c2c7cf324cff). We know the Windows and Linux endpoints, the trace on 160 windows, and the [S/X dispatch result](dispatch.md) on different detectors. We have not run this restriction on Variable. The earlier Linux guest gave 0.720966908502931 for Variable. Did NumPy's choice of vector instructions move the cutoff through training features? A competing explanation is that the relevant operations depend on a different build or on libraries outside that switch. The effect could also enter during calibration or fitting.

## One fixed contrast

On this same Linux x86-64 guest, let L mean default NumPy and D mean the exact restriction from the S/X study, applied before importing NumPy. L exposes AVX, F16C, FMA3 and AVX2 here. AVX512 is already absent. Require these four flags to be on in L and off in D. No search over combinations. Use CPython 3.12.16 and the [pinned packages](requirements.txt) with one numerical thread per process.

Reuse the [crossed replay plan](cutoff-plan.md) without changing the generator, ordered indices, pairing, inference at 256 ms, offset zero, fit, alarm rule, or absolute tolerance of 1e-12. Preserve the earlier L matrices after checking both full digests and regenerating the first ten pairs in each training cell. Rebuild D from scratch. Use the same 64,000 training rows and 32,000 calibration backgrounds in each evaluation, including replacements. Use no test rows or observations. On the first ten training pairs per cell compare generated waveforms and delays, then run each extractor on the common L inputs and on its own inputs. Check the latter against its own matrix. Count changes in the complex exponentials and their arguments on the common inputs.

Cross runtime for fitting and prediction, training feature source, and background feature source in that order. Refit all four models and score both background versions per fit. As a secondary check repeat this for [Mix82](variable_test.py) using the first 82 columns of the very same matrices. For each of eight cells take the 21st highest score of 4,000. Use the largest of the eight as cutoff, alert strictly above it, and keep ties together. Record counts per cell, ranks 20–22 and determining indices, paired alarms lost and gained against LLL, input digests and changed training bin counts. Independently recount ranks and decision sets. Stop on nonfinite or missing data, changed L control, failed block checks, inactive switch or over 20 alarms in any cell. No abstentions.

- Predict a training effect for Variable. Require all four training swaps to move its cutoff in the same direction by more than 1e-12 and each absolute change to exceed the largest calibration-only or runtime-only change by more than 1e-12. Report all three ranges even if this fails.
- Separately compare DDD with the [published cutoffs](https://github.com/eugeneasib/whales2human/blob/36e8aecb8505fda34ec2d76b9ca28d72f6381ea6/experiments/joint-rescue/variable.txt) of 0.71574856522715535 for Variable and 0.70195362548203055 for Mix82. Require both within 1e-12 for a joint numerical replay. Even a match cannot establish the historical configuration. No tuning or testing on the old test windows.
- These are deterministic paired differences on reused scenes, with repeated indices across arms. Show signed residuals and rank gaps. The uncertainty across hosts is unknown. No inference about field detection or behavior.

## Reproduction target

In this directory use an empty private DIR for synthetic files. The first command rebuilds L when the previous Linux matrices are unavailable. Use the default environment again for the last command.

```sh
python -IB cutoff_cross.py build L --work DIR --jobs 9
export DISABLE=AVX512_ICL,AVX512_CNL,AVX512_CLX,AVX512_SKX,AVX512F,AVX512CD,AVX2,FMA3,AVX,F16C
NPY_DISABLE_CPU_FEATURES="$DISABLE" python -IB cutoff_dispatch.py build D --work DIR --jobs 9
python -IB cutoff_dispatch.py fit L --work DIR
NPY_DISABLE_CPU_FEATURES="$DISABLE" python -IB cutoff_dispatch.py fit D --work DIR
python -IB cutoff_dispatch.py check --work DIR
```
