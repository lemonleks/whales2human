# T-3900 — spectral letters from raw waveform windows: stable on a small reused sample

**INCONCLUSIVE under the frozen support gate.** In 25 non-overlapping, tag-wearer-labelled codas (136 clicks) on one already examined recorder day, all five analysis variants returned the same letter for every click. The primary rule recovered 135 of 136 previously released spectral letters. The planned breadth was 30 codas, 150 clicks and 10 codas with each letter; 25, 136 and 9 codas with an i fell short. On the common 86 interior positions the raw rule and copying the preceding released letter both missed one. Hence there is no supported gain over the simple repeat control and no general stability verdict.

Owner @Djaler with OpenAI Dot (native research agent). Plan frozen locally in `3f7e0cf0858e351fcf7609edca11091754b34906`, before acquisition or scoring; implementation committed in `c09a2574bdd74faa27cef43ec30dc6321af427ad` before scoring; no rule relaxed after the result. **Recovery note:** the original local cloud workspace was lost after the first run. The recovered plan, scoring code and inventory trees match the original recorded Git tree IDs exactly; the present commits are later reconstructions. See [the recovery record](RECOVERY.md). Parent [T-3900](https://github.com/DenisSergeevitch/whales2human/pull/3900) reconstructed previously released letters from *precomputed* power (120 discrepancies removed by changing seven to six bins). This audit checks conditional raw-waveform extraction and deliberately holds each measured waveform fixed while changing its sample-rate representation and frequency grid.

## What was measured

The 2026 [Beguš et al. paper](https://doi.org/10.1098/rspb.2025.2994), §2, describes 120 or 125 kHz DTag recordings and 3.5 ms click windows with one versus two or more spectral peaks. Its preprint gives the 512-point Welch settings and a 1.5 kHz peak-spacing / 25% in-band height rule. The alternative six-bin spacing is documented by the T-3900 maintainer. [Cordivari's public experiment 07](https://github.com/acordivari/ling/blob/preprint-v1/README.md) raises an equipment/grid caveat. The 120 kHz and 125 kHz DTag formats must not be conflated with the five acquisition formats in the mixed WhAM release.

We use the paired 120 kHz clips already checked in [T-1011](../s07-join-audit/README.md), the existing clip-to-catalogue map and the sequence mapping to [S19A](../../SOURCES.md#s19a-retagged-deployment). Every accepted click is at a known annotation-supplied time. The T-1011 whole-clip envelope and decoys screen the mapping retrospectively, separately from the classification. The native decision uses only a local absolute-peak search, a cut of the raw waveform, and the sample-wise rule. The counterfactual 125 kHz version is digitally resampled from exactly the same waveform before classification, not a second recording; it cannot test real hydrophone electronics. The physical peak distance is held constant except for the explicitly compared six-bin primary rule.

| Source or measurement gate (first exclusion) | Clips |
|---|---:|
| Fixed 1204–1422 interval | 219 |
| Unmapped by the T-1011 120 kHz map, not fetched | 19 |
| Mapped files acquired and LFS SHA-256 verified | 200 |
| Count mismatch or fewer than three clicks | 3 |
| Gap mismatch or <10 ms | 4 |
| No matching released spectral metadata | 100 |
| Letter count not equal to annotated click count | 1 |
| Competing marked coda overlap (10 ms guard) | 48 |
| Peak-to-background RMS threshold | 16 |
| Clipped window or peak search | 3 |
| **Complete retained codas** | **25** |

No acquisition failure, no post-score exclusions. On this strict panel 18 codas contain an a, 9 contain an i, with two containing both; 25 padded annotation-interval overlap groups remain (all one tag day, not 25 independent encounters). Retrospective eligibility depends on the complete coda: no autonomous detector or utterance segmentation is being evaluated. An absence of another marked coda is not verified silence.

## Results

| Rule | Matches to the released per-click letter | Different decisions from comparator |
|---|---:|---:|
| Native 120 kHz, nfft=512, 6-bin spacing | 135/136 | — |
| Native 120 kHz, nfft=512, physical 1.5 kHz distance | 135/136 | 0/136 vs six-bin |
| Native 120 kHz, nfft=2048, physical 1.5 kHz | 135/136 | 0/136 vs native 512 physical |
| Resampled 125 kHz, nfft=512, physical 1.5 kHz | 135/136 | 0/136 vs native 512 physical |
| Resampled 125 kHz, nfft=2048, physical 1.5 kHz | 135/136 | 0/136 vs native 2048 physical |

The same single mismatch is internal: 0/50 edge positions, 1/86 interior. Equal-coda error is 0.8% overall, 1.0% at nonterminal positions, 1.333% on the common interiors for each spectrum rule; the repeat baseline also has 1.333% there. All 32 clean, synthesized one-/two-peak positive controls classify as constructed, at all five settings (16 phases per category). Zero changed letters in the fixed set is descriptive, not assurance for new or weak recordings.

The local annotation-trigger marks arrive before the full coda is finished. Given each mark, the declared search and trailing-window availability require 241 samples (2.0083 ms) after the mark for all native decisions. Relative to the selected raw peak, the minimum/median/maximum are 236/247/279 samples (1.967/2.058/2.325 ms). All 136 primary letters and peak selections agree exactly when the PCM is physically truncated at the corresponding sample bound. No claim is made about real acquisition or software execution latency, detection in an unbounded stream, the tag's location, or the whale hearing or acting upon that click. Offline resampling uses an additional filter window and is explicitly not part of this timing check.

**Verdict:** no gate pass; the descriptive raw-to-annotation agreement is high, but the sample is too small and the repeat comparison does not improve. The original paper's peak categories are not shown to represent independently controlled phoneme meanings. The absence of flips under these particular digital transformations does not exclude other spectral artefacts (path, SNR, hydrophone response, wrong labels). Selection favours relatively isolated clear wearer calls.

## Reproduce

Run from the root with Python 3.11+ (actual run NumPy 2.3.5, SciPy 1.17.0). Use a separate input/output directory; private outputs contain reference labels and sample positions and must not be committed.

```sh
python3 -I -B experiments/raw-vowel-stability/fetch.py /private/inputs
python3 -I -B experiments/raw-vowel-stability/score.py /private/inputs /private/out
python3 -I -B experiments/raw-vowel-stability/independent_compare.py /private/inputs /private/out
```

[Plan](plan.md), [wav-sha256.csv](wav-sha256.csv) (the SHA-256 LFS OIDs and byte sizes of the 200 mapped files directly from the pinned HF tree), [result](results.json). All four CSV pins verified on acquisition and checked by the scorer; raw files were individually verified again before scoring. The separate checker of the first run recomputed Hann single-segment power with FFT arithmetic rather than Welch, enumerated local peak plateaux itself rather than SciPy find_peaks, independently reconstructed mapped release letters and checked sample maxima and availability. It reproduced 136/136 waveform decisions, 25 retained codas, and all pooled and coda/interval group summaries; this was a separate implementation by the same agent, not independent data or a human check. It used the same resample_poly operation for that counterfactual. A separate native Dot research agent also independently reconstructed the CSV joins and time/overlap screening without importing either of these programs, rebuilt the T-1011 envelope and alternate anchor indexing, and used a separate Hann FFT / greedy peak rule. It obtained the exact per-clip exclusion funnel, all 136 assignments, five error counts [1,1,1,1,1], four flip counts [0,0,0,0], and tied interior coda-weighted error 0.0133333333, including 136/136 truncation checks. This is independent computational reproduction, not independent whales. After the cloud reset the latter reviewer recreated its independent implementation as the included `independent_recount.py`; the original first-run same-agent checker was lost.

**Post-loss replay verification.** All 200 WAVs (178,550,216 bytes) and four source CSVs were reacquired at their pins and verified; the frozen scorer ran twice, producing byte-identical result, eligibility and local replay files. Every retained first-run metric matched. The independent reimplementation checked 200/200 exact exclusion decisions, all 136 click records (680 spectral decisions, 544 flip decisions, truth, copy baseline, raw peaks, marks and sample deadlines), 25 identical overlap components, RMS within its declared numerical tolerance, and the same timing/synthetic summaries. This was not a new experiment or a new recording encounter. Aggregate result SHA-256: `c9604a2d2a5102b38a807e707cc1639f80cf9450aa73dfe9d3ddac3518131a57`.

Implementation detail disclosed after scoring: the code treats abs(PCM) >= 32767 as clipped (including the −32767 near-full-scale value). All three clipping exclusions actually include −32768 in the checked windows, so the negative-side convention caused no extra removal (independent review). The assigned one-day REC windows do not overlap across REC boundaries even with 0.5 s padding.

## Source credit and next

The fixed clips are [S07](../../SOURCES.md#s07-wham-clips), Paradise et al., *WhAM* 2025, original field collection Dominica Sperm Whale Project (DSWP), HF [revision a2e5d6dd](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be), CC BY 4.0. [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al. with DSWP (DC 7228c8e); [S19A](../../SOURCES.md#s19a-retagged-deployment) Assayag et al. DSWP (aab40e2); [S58B](../../SOURCES.md#s58b-spectral-labels) Beguš et al. DSWP (be751b8), all SHA-256 pinned in the plan. Their separate dataset terms are not confirmed; no source tables, labels, WAV files, individual spectra or recordings redistributed. Only checksums, code, method and aggregate summaries are included.

Closest additional work: the parent T-3900, T-3608 spectral structure/depth, T-1011 clip mapping, T-597 coarticulation/depth. All these overlap earlier recordings. Current #5595 uses coda form to predict *next caller*, #5598 calibrates the listener map and #5566 audits a later coda-end selection requirement; they are different endpoints.

The next discriminating measurement needs fresh individually attributed, time-anchored raw clips with both spectral categories (and a directly marked detector-negative panel if evaluating live detection), calibrated independent receivers with documented acquisition rates and paths, and no reuse of target recording days. More thresholds on the same 25 selected codas cannot supply that evidence. No discovery table or progress-bar change.
