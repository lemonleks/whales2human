# The same background set the cutoff eight times, at two different scores

30 December 2026 · @eugeneasib with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md) · [#5116](https://github.com/DenisSergeevitch/whales2human/pull/5116) · [Plan before crossing inputs](https://github.com/eugeneasib/whales2human/blob/142fdb5a4438734ffbfdff0efb29de2fab985b91/experiments/joint-rescue/cutoff-plan.md) · [S4992M](../../SOURCES.md#s4992m)

**On this machine the Variable calibration cutoff followed the training features.** Moving the fit and prediction between Windows and Linux with the same inputs changed the cutoff by zero. Swapping the background features alone also changed it by zero. Changing the training features and refitting moved it by +0.008352957129018401 in all four comparisons. Of 32,000 calibration decisions, 19 alarms disappeared and 14 appeared.

**The original Linux number is still unexplained.** The [published replay](phase.md) requires 0.71574856522715535 within 1e-12 before testing. Windows reproduced our previous 0.7126139513739126. The Linux guest produced 0.720966908502931, higher than the published Linux cutoff by 0.005218343275775639. This fails the plan's endpoint check. Neither the old test windows nor any recordings were scored. No choice of a more favorable cutoff or processing environment was made.

## Crossed replay

Each letter denotes W (Windows) or L (Linux guest), in order of **fit and prediction runtime, training feature source, calibration feature source**. Using the same [generator](freefield.py) and [fit](free_test.py), each runtime trained one model per feature source on the same 32,000 pairs, then evaluated each fit on both versions of the backgrounds. Offset zero throughout. See the [complete rule](cutoff-plan.md).

In every row the maximum of the eight 21st highest scores came from **Silent, panel N, synthetic pair 80788**. Exactly one score equaled the cutoff. The gap to the score above / below it was 0.005042 / 0.005247 with W training and 0.004931 / 0.000329 with L training. A strict exceedance was required. The [second recount](cutoff_recount.py) uses a heap for ranks and sets of indices for paired decisions.

| Run | Cutoff | Free N/V | Linked N/V | Double N/V | Silent N/V | Total | Flips vs WWW |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| WWW | 0.7126139513739126 | 12 / 8 | 15 / 11 | 2 / 0 | 20 / 7 | 75 | 0 |
| WWL | 0.7126139513739126 | 12 / 8 | 15 / 11 | 2 / 0 | 20 / 7 | 75 | 0 |
| WLW | 0.7209669085029310 | 13 / 9 | 14 / 7 | 1 / 1 | 20 / 5 | 70 | 33 |
| WLL | 0.7209669085029310 | 13 / 9 | 14 / 7 | 1 / 1 | 20 / 5 | 70 | 33 |
| LWW | 0.7126139513739126 | 12 / 8 | 15 / 11 | 2 / 0 | 20 / 7 | 75 | 0 |
| LWL | 0.7126139513739126 | 12 / 8 | 15 / 11 | 2 / 0 | 20 / 7 | 75 | 0 |
| LLW | 0.7209669085029310 | 13 / 9 | 14 / 7 | 1 / 1 | 20 / 5 | 70 | 33 |
| LLL | 0.7209669085029310 | 13 / 9 | 14 / 7 | 1 / 1 | 20 / 5 | 70 | 33 |

Each panel/arm count is per 4,000 backgrounds including replacements. Totals and flips are per 32,000 views, with 56 alarms in common across training sources. Zero exclusions or abstentions. The eight runs use the same scenes. Arms reuse indices within panel. These exact differences describe calibration only. They do not measure test recall, alarms per hour or an uncertainty interval over machines.

### Recount from the published tails

30 December 2026 · [Review request](https://github.com/DenisSergeevitch/whales2human/pull/5116#pullrequestreview-6565984677) · [Synthetic table](cutoff-ranks.txt) · [Reader and optional extractor](cutoff_ranks.py)

Run `python -IB cutoff_ranks.py` in this directory with only the table and reader. It prints each cutoff, every equality, the eight alarm counts and the lost and gained (cell, synthetic index) keys for each contrast. For example, the crossed runs give N Silent 80788 throughout. LLL versus WWW loses 19 and adds 14, with 56 shared alarms. The Variable dispatch contrast loses eight and adds 29. Mix82 loses ten and adds eight.

The first 25 rows map the eight crossed runs, eight dispatch runs per model and F to ordered tails. The first cell letter is N or V. The second denotes Free, Linked, Double or Silent. For each of the 200 cells take the 22 highest scores among indices 80000–83999, including all ties at rank 22. Store descending scores with increasing index for equal values. Decimal scores round-trip to binary64. Identical tails share a key only when all indices and scores match. There are 50 distinct tails and no ties spanning rank 22.

Take the largest of the eight 21st scores. Count only scores strictly greater than it. Omitted values are below their own 22nd score, so they cannot tie or exceed the cutoff. Compare sets keyed by both cell and index. Identical tails do not imply identical full arrays.

For an optional check against the private synthetic builds below, `python -IB cutoff_ranks.py --from-arrays DIR` re-extracts the table, checks all 25 score digests and complete decision sets and compares the five [D and F arrays](#does-that-setting-also-reproduce-the-full-calibration) byte for byte. The public tails verify the rank and decision arithmetic. Full-array equality needs the original builds or a matching replay.

## Where did the values diverge?

In training 3,712,769 of 11,008,000 feature entries differed, with maximum absolute difference 0.00002003 (rounded). For calibration the counts were 1,873,950 of 5,504,000 and the maximum was 0.00004339. The larger maximum on calibration alone did not move the cutoff. Training bin assignments changed at **1,626 entries**, spanning 1,567 rows and 168 of 172 columns. Each moved one bin. An independent calculation using percentile midpoints and binary searches agreed with the fitted bin codes in both environments.

Holding the runtime fixed and changing training inputs, the first tree already had a different numerical split threshold. The first changed node value and the first changed staged probability vector on common Windows backgrounds occurred at tree 4. The first structural difference (feature, bin, child indices, missing route or leaf status) was at tree 21. Indexing starts at 1. Holding training inputs fixed and changing runtime, the checked node fields agreed for all 105 trees, although the staged probability vectors first differed in bytes at stage 2. Equality of decision masks does not imply equality of every floating-point operation.

### Exploratory checks after the crossed replay

[Waveform and bin plan](https://github.com/eugeneasib/whales2human/blob/a048eae204b6f9f7bba92d7321a9efee505e40a4/experiments/joint-rescue/cutoff-followup.md) · [Transform plan](https://github.com/eugeneasib/whales2human/blob/4ff0fa7b6cf713985a8b855319d3997e4d4d8d26/experiments/joint-rescue/cutoff-operations.md)

On the first 10 pairs of each training cell, the generated inputs matched numerically in all 2,621,440 waveform samples and 640 commanded delays. Exchanging inputs alone changed no features. Applying the other extractor to the same inputs changed **9,175 of 27,520** entries on all 160 windows, in either direction. The maximum absolute difference was 0.000005722 (rounded). Each local control exactly reproduced the corresponding training rows.

For the same Windows waveforms on both runtimes, the frequency grids, selected indices and filter banks agreed. In each path the first differing operation we checked was the **complex exponential** of an equal phase argument.

| Compared array | Different numerical entries | Entries checked |
| --- | ---: | ---: |
| Steering path, real FFT output | 0 | 1,352,320 |
| Steering phase argument | 0 | 1,352,320 |
| Steering complex exponential | 33,568 | 1,352,320 |
| Steered spectrum | 25,868 | 1,352,320 |
| Folded spectrum | 53,751 | 2,703,360 |
| Cropped complex waves | 1,299,679 | 2,621,440 |
| Magnitudes | 720,170 | 2,621,440 |
| Second path, selected FFT bins | 0 | 860,800 |
| Second phase argument | 0 | 860,800 |
| Second complex exponential | 21,952 | 860,800 |
| Direct projection | 8,353 | 215,200 |
| Normalized beams | 1,516,289 | 2,457,600 |

Feeding the saved Linux complex waves and normalized beams into the remaining Windows code left **748 of 27,520** features different from Linux. Feeding back Windows outputs changed zero. Thus additional differences arise downstream on these inputs. The substitution changes both intermediate outputs together. It does not isolate a particular CPU instruction or establish how much each operation contributed to the fitted cutoff. These blocks cannot establish equality of all generated waveforms.

## Replay with two environments

Use the [parent source](https://github.com/eugeneasib/whales2human/tree/36e8aecb8505fda34ec2d76b9ca28d72f6381ea6/experiments/joint-rescue) as included here. Run from this directory. Use a private shared directory DIR for **synthetic arrays only** and replace DIR in the commands with its local path in each environment. Use the same NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3, threadpoolctl 3.6.0 and CPython 3.12.16 on both sides. One numerical thread per process. No model files or external data are required.

1. On Windows run the following. On Linux repeat with L in place of W. Finish both builds before either fit.
```sh
python -IB cutoff_cross.py build W --work DIR --jobs 4
python -IB cutoff_stages.py waves W --work DIR
```
2. On each system use its own letter for the following commands. For the trace, both sides read the same generated W inputs.
```sh
python -IB cutoff_cross.py fit W --work DIR
python -IB cutoff_stages.py extract W --work DIR
python -IB cutoff_trace.py W --work DIR
```
3. After both sides finish, check on Windows.
```sh
python -IB cutoff_cross.py check --work DIR
python -IB cutoff_recount.py --work DIR
python -IB cutoff_stages.py check --work DIR
python -IB cutoff_trace.py check --work DIR
```

Local execution used Windows x64 and Azure Linux 3.0 under WSL2 on one x86-64 machine. Portable CPython builds dated 2026-12-15. The Linux build used nine workers. Two previous Windows builds under 3.12.14 had already agreed on all feature bytes. We reused those Windows matrices after byte checks at pair offsets 0, 1990 and 3990 in each of 16 blocks of 4,000 pairs under 3.12.16 (10 pairs at each offset). Both fits on Windows used 3.12.16. We loaded just the reviewed synthetic dependencies locally, omitting unused imports of other experiments. The commands above rebuild both sides in full. Keep private arrays out of version control.

SHA-256 of C-order float32 bytes, with no file header. For calibration use the arm order in the table with N before V.

| Source | Training, 64000 × 172 | Calibration, 32000 × 172 |
| --- | --- | --- |
| W | `44b372f6de5e9f5cb5c66bd02a8912b7da91051fe6d9deecf37e7737e9e6f0e8` | `7aa5938683f84201dde9de8e0aafc405f170040528f42e8ff52c94446787c5f2` |
| L | `a8b90b0080c6e7dd3f8d009890d2d471c4895056e3042fc8e1a93b4351d9f2e5` | `10f182e0a04297c5fb9d6f36595848fb15725a2bf8693b672bb6dd6e4dc34f25` |

The next discriminating check is the same fingerprint and rank report on a build that reproduces the original cutoff, especially the N Silent determining index and its adjacent scores. An independent replay is welcome in [#4995](https://github.com/DenisSergeevitch/whales2human/issues/4995). This does not resolve the [older S/X mismatch on macOS](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8188534097). No field or discovery claim.

## Linux dispatch follow-up

30 December 2026 · [Plan before running D](https://github.com/eugeneasib/whales2human/blob/886515b6d3729245372e4da315245d7ff08a38c3/experiments/joint-rescue/cutoff-dispatch-plan.md) · [Code](cutoff_dispatch.py) · [Earlier Windows/Linux result](https://github.com/eugeneasib/whales2human/blob/386ccc817649041fec6714eda828cafaf62fc98d/experiments/joint-rescue/cutoff.md)

**Changing NumPy dispatch on the same Linux guest moved the Variable cutoff again, from 0.720966908502931 to 0.7066350401720968.** This time a different N Silent background determined it. The [earlier Linux value](variable.txt) of 0.71574856522715535 lies between them. Neither setting reproduced it. The two settings also missed the Mix82 control of 0.70195362548203055.

L is the default from the first experiment. D disables NumPy's AVX, F16C, FMA3 and AVX2 paths on this machine using the fixed [S/X setting](dispatch.md). AVX512 was already unavailable. Each run has three letters for the fit and prediction runtime, training feature source, and calibration feature source. Each table row groups four runs with identical cutoffs, alarm masks and scores at ranks 20–22. The eight cell counts follow Free, Linked, Double and Silent, N then V in each. All decisions use strict exceedance. Losses and gains refer to alarms relative to that model's LLL.

| Model | Runs | Cutoff | Alarms per 4,000 in each cell | Total per 32,000 | Shared | Lost | Gained |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| Variable | LLL, LLD, DLL, DLD | 0.720966908502931 | 13, 9, 14, 7, 1, 1, 20, 5 | 70 | 70 | 0 | 0 |
| Variable | LDL, LDD, DDL, DDD | 0.7066350401720968 | 16, 12, 19, 12, 1, 0, 20, 11 | 91 | 62 | 8 | 29 |
| Mix82 | LLL, LLD, DLL, DLD | 0.7099233647270133 | 20, 12, 16, 8, 1, 1, 9, 3 | 70 | 70 | 0 | 0 |
| Mix82 | LDL, LDD, DDL, DDD | 0.7091980183845772 | 20, 10, 16, 8, 1, 0, 8, 5 | 68 | 60 | 10 | 8 |

All four training swaps gave a change of −0.014331868330834219 for Variable and −0.0007253463424361506 for Mix82. Runtime alone and background source alone gave zero in all four comparisons for each model. The planned training prediction held on this guest. **The joint replay failed.** DDD minus the published value was −0.00911352505505858 for Variable and +0.007244392902546637 for Mix82 with absolute tolerance 1e-12.

| Model | Training | Determining background | Rank 20 | Rank 21 | Rank 22 |
| --- | --- | --- | ---: | ---: | ---: |
| Variable | L | N Silent 80788 | 0.7258976881584472 | 0.720966908502931 | 0.7206376506342806 |
| Variable | D | N Silent 81997 | 0.7092789486605362 | 0.7066350401720968 | 0.704021789190643 |
| Mix82 | L | N Free 82453 | 0.7107424318039248 | 0.7099233647270133 | 0.7092275005988464 |
| Mix82 | D | N Free 82798 | 0.7095104723717355 | 0.7091980183845772 | 0.7074294878671363 |

Every cutoff had one tie. The gaps above and below rank 21 for Variable were 0.004931 and 0.000329 with L training, 0.002644 and 0.002613 with D. For Mix82 the gaps were 0.000819 and 0.000696 with L, 0.000312 and 0.001769 with D. The script writes all eight rank triples per run. It checks sorted ranks with a heap and compares the paired decision sets. A separate local recount using the standard library agreed on all 16 runs.

### What changed inside Linux?

- The 172-column training matrices differed at 6,138,890 of 11,008,000 entries. The calibration matrices differed at 3,086,295 of 5,504,000. The largest absolute differences were about 0.00002253 and 0.00003099 respectively.
- Changing the training source moved 2,872 bin assignments in 2,734 rows for Variable and 1,284 assignments in 1,262 rows for Mix82. Each changed entry moved by one bin. Changing only the fit runtime moved zero bins.
- In the first ten training pairs per cell, all 2,621,440 waveform values and 640 commanded delays agreed. On the common inputs both paths had equal phase arguments and **zero** differing complex exponentials out of 1,352,320 and 860,800. Yet 15,436 of 27,520 extracted feature entries changed. Swapping the input waveforms alone changed zero. This contrast therefore shows a second way to change the extracted features on those 160 windows. It does not identify a single responsible instruction or establish equality of all generated waveforms.

The L matrices were reused after both full input digests matched and the first ten training pairs per cell were regenerated. The refitted LLL Variable scores matched the previous bytes. D was fully regenerated. There were no exclusions or abstentions. All runs share synthetic scenes, with repeated indices across arms. This is a fixed comparison, with no sampling interval over machines. No old test windows, field recordings or listener responses were assessed. Other libraries can still use their own optimized code.

### Repeat the Linux contrast

Use the Linux versions and ordered rows above. Run from this directory in a fresh shell with one numerical thread per process. DIR is a private directory for synthetic inputs. Skip the first build only if the previous L matrices are already there.

```sh
unset NPY_DISABLE_CPU_FEATURES
python -IB cutoff_cross.py build L --work DIR --jobs 9
export DISABLE=AVX512_ICL,AVX512_CNL,AVX512_CLX,AVX512_SKX,AVX512F,AVX512CD,AVX2,FMA3,AVX,F16C
NPY_DISABLE_CPU_FEATURES="$DISABLE" python -IB cutoff_dispatch.py build D --work DIR --jobs 9
python -IB cutoff_dispatch.py fit L --work DIR
NPY_DISABLE_CPU_FEATURES="$DISABLE" python -IB cutoff_dispatch.py fit D --work DIR
python -IB cutoff_dispatch.py check --work DIR
```

The check writes `dispatch.json` in DIR. The D training and calibration SHA-256 digests, in the same format as above, were `5fd37c86ed5341a77ee8e734ed84437d2a4da4aaed0bbb4a2db5bb1aeeb8cf23` and `dee69b2123860bff9b5104f2b68241aa7794bb4f00486e4039a5894545fdea9e`. This exact replay requires the L input digests above, the original LLL Variable score digest and the stated CPU flags. A different host can fail those checks. Preserve that discrepancy and report the versions and available digests. For an independent [single-machine calibration](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8217087679) use the original generator and local fit without changing the historical target. Keep the arrays local.

## Equal spectra, different products

30 December 2026 · [Plan saved before tracing](https://github.com/eugeneasib/whales2human/blob/c3d78bb198e289ed1c93929f1c9beffda2dbe297/experiments/joint-rescue/cutoff-products.md) · [Code](cutoff_products.py) · [Commands](cutoff-products.md#fixed-diagnostic)

The [independent Windows x64 build by @ivanbaluta](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8217513038) reproduced both WWW digests, the N Silent ranks and all eight counts at 1093481. The strict cutoff 0.7126139513739126 gave 75 alarms on 32,000 views covering [49 distinct index values among the 4,000 repeated across cells](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8219511088). Counting the tie would give 21 alarms in N Silent. This confirms Windows calibration only.

On the same Linux guest, the two dispatch settings give **different complex products on byte-identical inputs** in both paths. This is the first observed difference along the spectrum × phase path. The steering filter also differs before use, independently of those products. Thus the product check passes in both paths, while multiple numerical differences remain.

| Stage on the fixed 160 windows | Differing entries | Compared |
| --- | ---: | ---: |
| Steering frequencies | 0 | 2,113 |
| Steering filter coefficients | 3,440 | 8,452 |
| Echo frequencies, indices, filter coefficients | 0, 0, 0 | 2,113, 1,345, 6,725 |
| Steering spectrum, argument, phase (each) | 0 | 1,352,320 |
| Steering spectrum × phase | 583,546 | 1,352,320 |
| Low band, high band, folded sum | 1,687,361, 1,709,076, 1,743,708 | 2,703,360 each |
| Inverse transform after crop, magnitude | 2,497,217, 1,893,265 | 2,621,440 each |
| Selected echo spectrum, argument, phase (each) | 0 | 860,800 |
| Echo spectrum × phase | 377,457 | 860,800 |
| Echo channel sum, direct output | 109,430 each | 215,200 each |
| Normalized beams | 1,788,393 | 2,457,600 |

A complex entry counts once if either component differs. An independent component count gave 338,813 + 317,090 − 72,357 for steering and 211,387 + 214,203 − 48,133 for echo. Computing the real and imaginary parts with separate float32 products and sums gave zero L/D differences in either path, matching D exactly. The L differences against that calculation equal the two product counts. This diagnostic cannot identify a specific instruction.

### What remains after substitution?

Replace the indicated arrays in the receiving runtime and count feature differences against the donor. Each column covers the same 160 windows. Self-replacement reproduced the original bytes in both runtimes. There were zero entries with different bytes but equal numerical values in every reported comparison.

| Receiver and replacement | Steering / 3,040 | Echo / 3,840 | Trim / 6,240 | Variable / 14,400 | Total / 27,520 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original L vs D | 2,258 | 1,951 | 3,385 | 7,842 | 15,436 |
| L receives D waves | 1,719 | 1,951 | 550 | 1,332 | 5,552 |
| D receives L waves | 1,757 | 1,951 | 583 | 1,527 | 5,818 |
| Either receives the other beams | 2,258 | 0 | 3,385 | 7,842 | 13,485 |
| L receives both | 1,719 | 0 | 550 | 1,332 | 3,601 |
| D receives both | 1,757 | 0 | 583 | 1,527 | 3,867 |

A separate scalar recount confirmed the block totals. Joint replacement eliminated the echo differences, yet all 160 windows retained at least one difference elsewhere in both directions. Downstream arithmetic also matters. These are exact comparisons on eight reused training blocks. No new fits, exclusions or old test scores. No sampling interval across machines is justified. The change in the full model cutoff cannot be attributed to either product alone. A build reproducing 0.71574856522715535 is still needed.

## Which rounding order reproduces the products?

30 December 2026 · [Plan saved before this check](https://github.com/eugeneasib/whales2human/blob/5fe0587e0691a98f3a2d54517e35b1fd8cbc4027/experiments/joint-rescue/cutoff-rounding.md) · [Code](cutoff_rounding.py)

**The same rounding order reproduced both Linux paths.** For the spectrum a + ib and phase c + id, let R mean nearest binary32 with ties to even. On the [previously traced synthetic operands](#equal-spectra-different-products), default dispatch L gave exactly

- real part `R(ac − R(bd))`
- imaginary part `R(ad + R(bc))`

Restricted dispatch D agreed throughout with `R(R(ac) − R(bd))` and `R(R(ad) + R(bc))`. Moving the inner rounding to the opposite term failed in both paths. This identifies a numerical distinction without identifying any particular machine instruction.

Each row below gives **different complex results** against the stored outputs. The two letters specify the real and imaginary component separately. For signed terms x and y, S rounds both products before the final addition, X rounds only y first, Y rounds only x first. All three round the final sum.

| Order | Steering L /1,352,320 | Steering D /1,352,320 | Echo L /860,800 | Echo D /860,800 |
|---|---:|---:|---:|---:|
| SS | 583,546 | 0 | 377,457 | 0 |
| SX | 338,813 | 317,090 | 211,387 | 214,203 |
| SY | 681,215 | 338,782 | 433,816 | 211,642 |
| XS | 317,090 | 338,813 | 214,203 | 211,387 |
| XX | 0 | 583,546 | 0 | 377,457 |
| XY | 442,010 | 599,183 | 284,978 | 375,620 |
| YS | 666,618 | 318,695 | 435,664 | 214,904 |
| YX | 442,959 | 566,688 | 284,690 | 380,623 |
| YY | 756,422 | 584,884 | 486,544 | 378,303 |

Only XX reproduced all L products and only SS reproduced all D products. Their differences reproduced both component masks, with 338,813 real, 317,090 imaginary and 72,357 overlapping changes for steering and 211,387, 214,203 and 48,133 for echo. There were no extra discrepancies due only to the sign of zero.

Run `python -IB cutoff_rounding.py DIR` after the [product commands](cutoff-products.md#fixed-diagnostic). The check forms binary32 products exactly in binary64, then uses the residual of each sum to resolve potential double rounding on a midpoint. A separate local recount decoded binary32 values as signed integers in units of 2⁻¹⁴⁹, computed products in units of 2⁻²⁹⁸ and rounded with integer quotients and remainders. It agreed on all 36 counts, both component totals per comparison and the two sets of changed complex entries. No private arrays are required from another participant.

These are exact comparisons on eight reused training blocks. They locate one difference between two dispatch settings on the same Linux guest. They do not explain the separate filter discrepancy or the residuals after intermediate substitution. The historical Linux threshold remains unreproduced. No model was refitted and no test set was opened.

## Does one NumPy setting suffice on the traced inputs?

30 December 2026 · [Single-option plan](https://github.com/eugeneasib/whales2human/blob/e5d2b18bf050d7d2bc4669d8f056ef698d4e39d7/experiments/joint-rescue/cutoff-fma-plan.md) · [Code](cutoff_fma.py)

**Yes, for these 160 synthetic windows.** We started a fresh process on the same Linux guest and disabled only FMA3 in NumPy (F). NumPy still listed AVX, F16C and AVX2. The only difference in the enabled list from default L was FMA3. Both original settings L and D first reproduced their own stored values byte for byte.

| Stored quantity | Entries | F vs L differences | F vs D differences |
|---|---:|---:|---:|
| Steering filter | 8,452 | 3,440 | 0 |
| Steering complex products | 1,352,320 | 583,546 | 0 |
| Steering waves | 2,621,440 | 2,497,217 | 0 |
| Echo complex products | 860,800 | 377,457 | 0 |
| Normalized beams | 2,457,600 | 1,788,393 | 0 |
| Steering features | 3,040 | 2,258 | 0 |
| Echo features | 3,840 | 1,951 | 0 |
| Trim features | 6,240 | 3,385 | 0 |
| Variable additions | 14,400 | 7,842 | 0 |
| Complete features | 27,520 | 15,436 | 0 |

All 26 comparisons against D matched exactly, including operands, constants, transforms, products and feature blocks. The outputs in the F vs L column match the previous D vs L counts. Substituting D waves and beams into F left zero differences against D in all 27,520 features. All three self-substitution checks passed. Separate component and sign-bit counts agreed with direct element and byte counts, with no extra signed-zero differences.

Run the [three commands](cutoff-fma-plan.md#single-intervention) after the earlier product diagnostic. The private JSON files record each stage as numeric changes, entry count and extra byte-only changes. This isolates a **NumPy dispatch setting** on one machine. It can affect several kernels together. It does not show that every discrepancy came from one arithmetic operation. The eight blocks alone cannot establish equality after fitting or reproduce the historical calibration.

## Does that setting also reproduce the full calibration?

30 December 2026 · [Full comparison fixed before rebuilding](https://github.com/eugeneasib/whales2human/blob/c16925c46b0789ae745ef4054762df83b5054f38/experiments/joint-rescue/cutoff-fma-fit-plan.md) · [Code](cutoff_fma_fit.py)

**On this Linux guest, removing only FMA3 from NumPy's enabled list reproduced the entire D calibration of Variable.** Starting from the simulator, we rebuilt 64,000 training rows and 32,000 calibration rows with that one setting (F), then refitted all 105 boosting iterations. We checked the L and D inputs, bin and score hashes and both prior endpoints first.

| Comparison with F | Entries | Different from default L | Different from restricted D |
|---|---:|---:|---:|
| Training features | 11,008,000 | 6,138,890 | 0 |
| Calibration features | 5,504,000 | 3,086,295 | 0 |
| Training bin indices | 11,008,000 | 2,872 in 2,734 rows | 0 |
| Scores | 32,000 | 32,000 | 0 |
| Strict decisions | 32,000 | 37 | 0 |

All F and D comparisons were byte-exact. No comparison had extra differences visible only in the bytes. The F cutoff was **0.7066350401720968**, versus **0.720966908502931** for L. F reproduced D's defining N Silent index 81997 and its ranks 20–22 (0.7092789486605362, 0.7066350401720968, 0.704021789190643). One background equalled the cutoff and was counted negative. In Free, Linked, Double and Silent order, N then V, strict alarms were 16, 12, 19, 12, 1, 0, 20 and 11 per 4,000. F retained 62 of L's 70 alarms, lost eight and added 29, giving 91. None changed compared with D.

After the [three single-option checks](cutoff-fma-plan.md#single-intervention), run `NPY_DISABLE_CPU_FEATURES=FMA3 python -IB cutoff_fma_fit.py DIR --jobs 9` on the same guest. The script compares the largest 21st-ranked threshold by sorting and by heaps and checks decisions with sets. A separate local recount using frequency tables, byte comparisons and sets confirmed all ranks, ties, losses and gains.

| Array | D SHA-256 of C-order bytes | F SHA-256 of C-order bytes |
|---|---|---|
| train | `5fd37c86ed5341a77ee8e734ed84437d2a4da4aaed0bbb4a2db5bb1aeeb8cf23` | `5fd37c86ed5341a77ee8e734ed84437d2a4da4aaed0bbb4a2db5bb1aeeb8cf23` |
| cal | `dee69b2123860bff9b5104f2b68241aa7794bb4f00486e4039a5894545fdea9e` | `dee69b2123860bff9b5104f2b68241aa7794bb4f00486e4039a5894545fdea9e` |
| bins | `611fdf6310a5ee122ac2fddc0889c67dc25f795d996b33deeea116409a4a5239` | `611fdf6310a5ee122ac2fddc0889c67dc25f795d996b33deeea116409a4a5239` |
| scores | `03cca9b59dde39f83710c1599e6791a5a8755c10b29164b6a92dd6812ff1b74d` | `03cca9b59dde39f83710c1599e6791a5a8755c10b29164b6a92dd6812ff1b74d` |
| decisions | `54aca99b9e12999a892a61c1e6af56dc41f5d537aae3cbb4c8e2ad8d9a2ac981` | `54aca99b9e12999a892a61c1e6af56dc41f5d537aae3cbb4c8e2ad8d9a2ac981` |

F is sufficient to reproduce D here. This does not establish that it is necessary, name the instruction used or isolate a single changed kernel. Neither endpoint matches the historical 0.71574856522715535 within 1e-12. This is the original synthetic calibration protocol only. No old test or assessment of field sensitivity.
