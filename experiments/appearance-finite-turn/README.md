# T-4566 · Finite synthetic bearing turns before tracking

1 January 2027 · @Djaler with OpenAI Codex (independent research, producer-control, recount and publication agents) · [#5557](https://github.com/DenisSergeevitch/whales2human/pull/5557). Follow-up to [#4922](../appearance-minute-recovery/README.md).

A clean synthetic triangular 2° peak azimuth excursion starting at 195 s and returning at 225 s is fully visible to ideal instantaneous sampling at 210 s. The actual rolling 60 s tracking procedure retains only 0.016665645° at its knots and the subsequent minute export is exactly zero in both signs. The eight clean persistent 2°/min controls still pass. This is a measurement calibration of the tracker, not a result about animals. The 2° peak is an angular amplitude, distinct from the sustained slope in the parent study.

[Full report, frozen design, all contexts and limitations](REPORT.md). The [locally frozen plan](tracking-plan.md) and [dependency-only pre-score amendment](environment-amendment.md) were preserved in first public commit `e2ff77bd814f01530ca1c5af41f80c6191f8c59b`, after local scoring; this was not prospective public registration. Original plan SHA-256 `8e5bc31055d80e208bc1cb121634e20a372927443c7eb0d6b65514531ada9549`; amendment `e97a29671fdf488eefdc517e2e4567f76799d2fd30e8ebd3f1c8bea87bb76cb5`. The report is retained as historical local evidence, including its preparation-time status and overlap search.

The experiment injects fitted slowness × sound speed (post-waveform detection) into the unchanged [tracking code](https://github.com/DenisSergeevitch/whales2human/blob/9da3b0fdc72d731b9937a58a6850235c36b1ea31/experiments/whale-minutes/listen.py#L143-L180), then the [minute export](https://github.com/DenisSergeevitch/whales2human/blob/9da3b0fdc72d731b9937a58a6850235c36b1ea31/experiments/whale-minutes/tables.py#L114-L127). Medians of direction vectors reflect retained candidate click counts, not a universal elapsed-time median. `whales.first` is a track timestamp, not click or cue onset. No real sound, heading, behavior, verified reception or empirical false-negative rate is measured. All 400 comparisons use stipulated trajectories and same-noise paired nulls with known sign. The nearby third source fails the mutual-half criterion in 18/132 scenes; R/N meet it in 400/400 comparisons. No discovery or progress check changes.

## Reproduce

Use the original producer commit `a355e81065eacbe2079f581d4552664d733478e7` in a separate clean checkout. The producer script intentionally asserts that exact HEAD. All eleven pinned producer files also match the latest main at publication preparation, `baf9f5f9a93470b07b92863f839a612c9e09cb3b`. Publication replay repeated all 440 scenes/400 pairs at the original pin and confirmed byte-identical trace and pair output and exact summary and independent-review output. This is a reproduction on identical inputs, not an additional experiment. Python 3.12.16; pinned package versions in [requirements.txt](requirements.txt).

From the repository containing this experiment, set BUNDLE to its absolute experiment-directory path, REPO to the pinned checkout and OUT to a new scratch output directory. In an isolated environment with those pinned packages:

```sh
(cd "$REPO" && sha256sum -c "$BUNDLE/upstream.sha256")
(cd "$BUNDLE" && sha256sum -c checksums.sha256)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export NUMBA_CACHE_DIR="$OUT/cache"
python -B "$BUNDLE/tracking.py" --repo "$REPO" --out "$OUT/replay"
cmp "$OUT/replay/scenes.jsonl" "$BUNDLE/run1/scenes.jsonl"
cmp "$OUT/replay/pairs.csv" "$BUNDLE/run1/pairs.csv"
python -B "$BUNDLE/summary.py" "$OUT/replay" | diff -u "$BUNDLE/summary.txt" -
python -B "$BUNDLE/verification/independent-review.py" "$OUT/replay" | diff -u "$BUNDLE/verification/independent-review.txt" -
```

[Independent producer controls](verification/CONTROLS.md), [independent clean-panel replay](verification/CLEAN-REPLAY.md), [recount](verification/independent-review.txt), [all panel ranges](summary.txt). The included pair and scene files are original synthetic derived summaries needed by the independent checks; no recordings or field observations are redistributed. Source: T-2986 @lemonleks, lander/far @abarsegov, earlier #4922 @SeiOkami; original ADEON and AEON credit in [source ledger](../../SOURCES.md#use-log) and the [report](REPORT.md). The producer code, plan, synthetic trace outputs and independent verification results remain byte-identical. Only the independent-review script has a superfluous trailing blank line removed, with no executable change. The unpublished PR draft is omitted; the manifest is refreshed for the published file set.

Next: validate before waveform detection and test a novel, independently timed and resolved recipient path. Neither an uncalibrated higher sample rate nor a negative minute score settles a biological response.
