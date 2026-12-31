# Is changing just the NumPy FMA3 setting enough?

30 December 2026 · [#5116](https://github.com/DenisSergeevitch/whales2human/pull/5116) · T-4992 · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), project MIT

The [known rounding identity](https://github.com/eugeneasib/whales2human/blob/a101f7f28123a33ffdbafbb5b3fa1b1bd08d7960/experiments/joint-rescue/cutoff.md#which-rounding-order-reproduces-the-products) gives a reason to isolate one option. Default Linux dispatch L matched a single final rounding for one product plus the other pre-rounded product. Disabling several options at once in D reproduced separate arithmetic. The steering filter and downstream arithmetic also changed. No result from the isolated option has been seen.

## Single intervention

In a fresh process on the same Linux guest set only `NPY_DISABLE_CPU_FEATURES=FMA3` before importing NumPy. Call this F. Use the same [dispatch versions and numerical thread limits](cutoff-dispatch-plan.md), common synthetic waveforms and commanded delays from L, eight previously traced blocks and [product and filter arrays](cutoff-products.md) from L and D. Pin the code at a101f7f28123a33ffdbafbb5b3fa1b1bd08d7960. Compare all enabled NumPy flags with fresh L. Require exactly FMA3 removed, and AVX, F16C and AVX2 still present. Recheck the D mask. Stop if the flag check, source checks or exact L and D self-replays fail. This is a dispatch setting, not a way to turn off instructions throughout a process.

Prediction: F alone reproduces D on both complex products. Require exact agreement on both, plus unchanged operands and the original L vs D mismatch counts. Test the stronger claim of sufficiency for the full feature calculation separately. Compare the steering and echo filter constants, transforms, products, intermediate outputs and all 27,520 feature entries of the 160 windows. Report any mismatch against L and D by stage and by feature block (19, 24, 39, 90). Require exact bytes for each agreement, with signed zero differences counted separately. A difference in even one feature rejects feature equality. A match in a product need not imply a match in the filters or in the features.

For a control, feed F its own reconstructed waves and beams and require the original F features, then substitute both D intermediates together and compare with D. Require the previous L/D feature difference of 15,436 entries. Independently recount comparisons with typed scalars or a second implementation. Results apply only to these finite inputs. No sampling interval, search over CPU options, further fitting, re-use of the old test or threshold change. This cannot identify the original machine or its historical cutoff.

After the [product protocol](cutoff-products.md#fixed-diagnostic), use the same private DIR and DISABLE and one numerical thread. From this directory run

```sh
env -u NPY_DISABLE_CPU_FEATURES python -IB cutoff_fma.py L DIR
NPY_DISABLE_CPU_FEATURES="$DISABLE" python -IB cutoff_fma.py D DIR
NPY_DISABLE_CPU_FEATURES=FMA3 python -IB cutoff_fma.py F DIR
```

Keep all arrays local. Report the first failed control and its setting before any correction.
