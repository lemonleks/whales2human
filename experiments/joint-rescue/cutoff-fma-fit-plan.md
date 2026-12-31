# Does the single-setting result extend to Variable calibration?

30 December 2026 · [#5116](https://github.com/DenisSergeevitch/whales2human/pull/5116) · T-4992 · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), project MIT

On [160 previously traced training windows](https://github.com/eugeneasib/whales2human/blob/18896f5a62890624cac8f999359065b492db5102/experiments/joint-rescue/cutoff.md#does-one-numpy-setting-suffice-on-the-traced-inputs), removing FMA3 alone from NumPy's enabled list (F) reproduced all features of the broader restriction D. The L and D endpoints are known. Check whether this identity extends to the rest of the matrices and the fitted Variable scores on the same Linux guest. A small subset of different rows, a change during fitting, or a score difference near the cutoff could defeat it. This is a reproduction check after seeing the earlier results.

Use 18896f5a62890624cac8f999359065b492db5102 and the identical [Linux setup, indices and controls](cutoff-dispatch-plan.md). Verify the [F-only setting](cutoff-fma-plan.md), both L and D input digests, stored score and bin hashes, and the known L and D thresholds and counts before fitting. With only FMA3 disabled in NumPy, rebuild all 64,000 training rows and 32,000 calibration backgrounds in the original order, 172 columns, offset zero. Use the same synthetic generator, ten pairs per extraction block, weighted 105-round fit and prediction in eight blocks. No new examples, tuning, other settings or old test.

Compare F vs D and F vs L at the feature, training bin, score and decision stages. Report the first differing stage and separate byte and numeric differences. For each of the eight 4,000-background cells verify ranks 20–22. Take the largest 21st highest and use strict exceedance everywhere. Count ties, alarms in each cell, losses and gains. Check by sorting and independently using heaps and sets. A single byte change in either matrix, the bin indices or the calibration scores rejects exact reproduction of D at all these stages. Report the cutoff result separately. Use the previous absolute tolerance 1e-12 also for the historical Linux number 0.71574856522715535. Do not equate exact matching on this guest with recovery of that other build. A deterministic identity on a fixed set has no sampling interval across machines.

Run from this directory after the single-setting check with the same private directory. Use one numerical thread per process.

```sh
NPY_DISABLE_CPU_FEATURES=FMA3 python -IB cutoff_fma_fit.py DIR --jobs 9
```

Record failed controls before correcting them. Only publish code, hashes and aggregate counts. No masks or matrices leave the local run.
