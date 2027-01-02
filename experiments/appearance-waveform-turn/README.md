# T-4566 · Finite bearing turns through the actual waveform detector

2 January 2027 · @Djaler with OpenAI Codex native research and independent reviewer agents · follow-up to [#5557](https://github.com/DenisSergeevitch/whales2human/pull/5557).

**The strict prediction did not hold.** The genuine waveform pipeline retains 0.225° and 0.266° at its 30 s knots, and 0.2° and 0.3° in its minute table, for two known 2°/30 s excursions starting at 195 s. All 13,468 retained scheduled clicks in the high-level panel are recognized, and all six high controls pass. The ideal true-direction oracle retains just 0.01667° at the knots and exactly zero in the minute table. The frozen waveform criterion (both signs ≤0.25° at both stages) fails for the positive sign, although the peak is still 85–90% smaller than the ideal 2° point sample in these cases. No rule was relaxed. This is a result about a synthetic measurement chain, not whale behavior or a field detection limit.

[Full report](REPORT.md) · [Frozen local plan](plan.md) · [Pre-score note](pre-score-note.md) · [Run note](run-note.md) · [Program](waveform.py) · [Compact results](results/summary.txt) · [All pairs](results/pairs.csv) · [independent recount](verification/recount.txt) · [independent waveform regeneration](verification/regenerate.txt). The 28 synthetic 540 s records include four paired nulls and 24 plants; a separate 32-click short control passes. The noisier panel fails the directional-accuracy gate in all six control scenes and one sustained slope gate, so its outputs are descriptive stress results only.

## Replay

The original source pin is `9929470a7f0d18a3eb11a462065125112b5bfb1c`. All eleven [source hashes](upstream.sha256) match the ones used by #5557. Use a disposable checkout of that exact public commit, or a descendant whose relevant files have those exact hashes. The local plan commit `fca99da8d914baeaa8c1d269b81a6a8af43176a8` was made before generator execution; [checksums.sha256](checksums.sha256) verifies the document despite later local publication mechanics. No prospective public registration is claimed. Python 3.12.16 and the [pinned packages](requirements.txt) are required. No original sound or external field data are needed. Do not fetch any real recording.

From the experiment directory of the submission checkout, set `REPO` to an absolute path of the original source checkout and `WORK` to an existing empty disposable work directory. Use an isolated environment with those pinned packages; source and generated outputs remain separate.

```sh
BUNDLE=$(pwd)
(cd "$REPO" && sha256sum -c "$BUNDLE/upstream.sha256")
sha256sum -c checksums.sha256
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR="$WORK/cache"
python -B waveform.py --repo "$REPO" --out "$WORK/full"
python -B export_results.py "$WORK/full" "$WORK/compact"
(cd "$WORK/full" && sha256sum -c "$BUNDLE/results/full-output.sha256")
diff -r results "$WORK/compact"
python -B verification/recount.py "$REPO" "$WORK/full" | diff -u verification/recount.txt -
python -B verification/regenerate.py "$WORK/full" | diff -u verification/regenerate.txt -
```

The last checks are expected on the same numerical platform, not promised across different CPU/library builds. A mismatch should be retained, not patched. The independent generator using a different arithmetic order reproduces 28 of 29 input hashes directly and differs in exactly two float32 samples (maximum absolute difference 2.91×10⁻¹¹) in one ramp. Evaluating the frozen expression order separately recovers its exact hash as well; the discrepancy is recorded, not concealed. The program supplies an original synthetic float32 waveform to the existing loader boundary and observes the actual detector's unmodified results. It does not modify production code. Each waveform is generated and consumed locally; no waveform is kept. [Compact synthetic evidence](results/cases.json.gz) has truth rows, per-click detected times and estimated bearings, source associations, track knots and minute records; [full-output hashes](results/full-output.sha256) identify the reproducible full per-scene traces, including original internal detector fields. The compact [exporter](export_results.py) does not score anything. Its decision file `passed:true, stage:complete` indicates completion of the planned run after passing the short and high controls, **not** scientific support for the primary prediction or the noisy gate.

No biological discovery or progress check changes. The evidence refines the previously named waveform-calibration question: recovering the click's direction and recovering a transient after nonlinear window aggregation are different. Next: test alternate windows against matched false-event budgets on new synthetic scenes, then use independently timed, sufficiently resolved recipient paths before interpreting any real response.
