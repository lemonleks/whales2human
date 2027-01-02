# Can a second channel pair confirm a train at locked times?

Prepared 31 December 2026, filed 1 January 2027 · [T-4992](../../theories/current/joint-rescue.md) · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), project MIT. [Pinned simulator and readers](https://github.com/DenisSergeevitch/whales2human/tree/ceccb33f59aab11c0ddb1fb8456d6304f2e4e544/experiments/joint-rescue).

## Before scoring

In [#5264](peak-support.md) the four-peak minimum added no weak hits at matched cost. In [#5361](https://github.com/DenisSergeevitch/whales2human/pull/5361) every extra strong hit and every lost weak hit still fired without the target. Those results and the [Variable replay limits](cutoff.md) are known. This study asks a different question on fresh groups. Can evidence on two channels that did not choose the times rescue weak trains without spending more alarms?

Predict presence of a commanded train at the end of one 256 ms synthetic window. Searching and scoring on the same channels can reward isolated noise peaks. A coherent direct arrival may also support the selected times on other channels. The common rival, echoes, shared noise and clock drift can defeat that distinction. Channels are held out of timing selection, not statistically independent. No animal data, dates, listener response, training or field inference.

## Lock the selection

1. Use [freefield.draw](freefield.py), four channels and commanded delays only. Keep N and V, Free and Double, offsets 0 through 3 and all replacements. Even indices weak, odd strong. For each panel and index keep both labels and all eight views together. Reuse [peak_support.py](peak_support.py) for the pre-decimation Fourier shifts, band responses and narrow sum E. E uses all four channels but is a separate, common vote. It cannot choose or change a single time in the split detector.
2. For each pair of steered complex waves z, compute A = sum of squared magnitudes, D = magnitude of the sum divided by sqrt(2). Divide D − 0.45 sqrt(max(0, A − D²)) by the larger of 1e−6 and sqrt(mean local A / 2). The local mean uses 48 positions, offsets −31 to −8 and +8 to +31. Evaluate positions 32 through 943. Compute each pair's normalization separately.
3. **Selection.** Only channels 1 and 2 select a band and four exact positions. Within each consecutive four-position bin take the earliest maximum. In one band maximize the sum U of four peaks with gaps of 23 to 51 bins. At most one gap may instead be 46 to 102. Break ties by first band, earliest end, unused skip before used skip, then prefer an ordinary last gap when tracing a used skip, and earliest predecessor in the selected range. No alternative paths or pair choices after selection.
4. **Confirmation.** Sum the scores from channels 3 and 4 at exactly those four positions and that band, giving K. No time, phase, band or path optimization on that pair. J instead uses reversed commanded delays on channels 3 and 4 with the same locked positions. Reversing is a false-direction control, not a true rival bearing. B = E or U, H = E or K, R = E or J, with strict component cuts. Additionally compare K, U and J alone at the greatest common attainable number of alarms for all three. This separates confirmation from the common detector.
5. Before calibration compare U with an independent recurrence, verify every selected sum and gap, and recompute K and J directly from exact indices. Zero channels 3 and 4 and require identical U and selected paths, with zero confirmation. Check global inversion, zero commanded delays, ties, gap endpoints and a deliberately skipped mark. Use ten N Free pairs starting at 8690000, all phases. Stop on arithmetic discrepancies above 1e−9 or any path leak.

## What could this study detect?

Calibration uses only backgrounds at 8700000–8701999. For each component use the largest cell-specific sixth highest score across 16 cells. Strict exceedance gives at most five alarms per component per 2,000 per cell. Freeze before development 8710000–8710999 and check 8720000–8721999. No changes after development. Report Silent separately on the first 500 indices per panel of each evaluation split without replacements, by offset. These repeat primary groups.

For each comparison H against B or R raise only the second thresholds to the highest common attainable pooled alarm count, taking the smallest increases and dropping ties together. For the separate three-way comparison raise each single threshold under the same rule. This uses evaluation backgrounds descriptively. Do not transfer those thresholds. Count additions and losses on the same views. At frozen cuts separate H-only weak hits by replacement and count how many no longer fire on their paired background. Only unchanged backgrounds isolate removal. Also tabulate B-only weak and H-only strong cases and their panel-index counts.

On the check require at least 30% fewer joint weak misses versus B at both frozen and matched costs, with positive lower 95% limits. Use 100 times (B misses − H misses) / B misses. No denominator means no success. Draw 2,000 paired percentile bootstrap samples with replacement by whole even-index groups within each panel, seed 1709, conditional on thresholds, as in [support_report.py](support_report.py). Require no net weak or strong hit loss in any cell and at least one weak H hit in every cell at both comparisons. Require B and H alarms at or below 1% pooled, per cell, per weak-background cell and per Silent panel-offset. Require full coverage without refusals, an active U beyond E, H beating R at matched cost, K beating both U and J at their common cost, and a majority of H-only weak hits disappearing on unchanged backgrounds. Zero such additions fail this last requirement. Any failure rejects this version. Keep all failures. Check arithmetic independently from synthetic score tails, including ties and the full roster by range.

## Reproduction

Use Windows x64, CPython 3.12, NumPy 2.3.5, SciPy 1.17.0, six workers and one numerical thread each. Put the driver beside the pinned MIT files and use a fresh writable DIR.

```text
python -IB held_pair.py DIR identity
python -IB held_pair.py DIR cal
python -IB held_pair.py DIR dev
python -IB held_pair.py DIR check
python -IB held_pair.py DIR audit
python -IB held_pairs.py DIR
```
