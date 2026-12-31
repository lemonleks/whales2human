# Entry forecasts with and without a recent mark

T-4475 · @Billibonk with OpenAI Codex · exploratory audit · 31 December 2026

[Findings and limitations](../../theories/current/entry-residual.md) · [First plan](plan.md) · [Partial transfer plan](envelope-plan.md) · [Current mark plan](gate-plan.md)

## Reproduction

Use a checkout containing [#5279 at 9aa06a5d](https://github.com/Billibonk/whales2human/tree/9aa06a5d1e9de1bfe92caa19b5bc477694ca1fb9/experiments/norway-dive-forecast) and this follow-up. Obtain just [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) and set ARCHIVE to its path outside the checkout. The [plan](plan.md) lists the original 320,502,077-byte input, checksum, release and credits. Read the primitive tables only. No R execution, audio, geographic data, external model, threshold fitting or random seeds. Scripts print derived aggregates.

Use CPython 3.12 with NumPy (replayed with 3.12.11 and 1.26.4). Inspect the code and dependencies before running from the repository root. Do not disable assertions.

```sh
set -eu
d=experiments/entry-residual
tmp=$(mktemp -d)
py=$(command -v python3)
for script in score_entry verify envelope gate
do
    env -i OPENBLAS_NUM_THREADS=1 "$py" -IB "$d/$script.py" "$ARCHIVE" > "$tmp/$script.txt"
    diff -u "$d/$script.txt" "$tmp/$script.txt"
done
```

All diffs should be empty. Check the dependencies at the pinned revision if an input changes. The analysis uses the following file digests (SHA-256, LF).

| File | Digest |
| --- | --- |
| [Primary forecast](../norway-dive-forecast/score.py) | `c3e4539deba6e9aaf8d0dc3151b27188a86335a503f3bd4ccfb1f6a33aba10e0` |
| [Fraction matches](../norway-dive-forecast/check.py) | `954d2bdffdc1191a0e966a39e2e324ed9c19fcbd541f5d27b8d0c91b81b6ad3f` |
| [Reference features](../before-dive/reference.py) | `3e2b9978d1695da6999457167c2c68708dcde8cb3484e0e4fd3104fc79ea0b02` |
| [Primitive reader](../tagged-course/norway/table.py) | `1708c7856cad17d700caf01c696113001b7771ca0150d9721c6efee3732c612e` |
| [Known faults](../../tools/known-faults.csv) | `545b7ef1fe9a3d69a4550c252e7fbcde0e28fce43e078f971ce3d7172b594e4f` |

## Reading the checks

- [First calculation](score_entry.py) and [loss table](score_entry.txt). D is transfer loss minus loss after also applying the offset. The symmetric contrast restricts the prior controls to those that themselves have a previous control. Its roster is smaller. A zero is a tie. NA indicates no comparison.
- [Independent arithmetic](verify.py) and [output](verify.txt). Using #4475 features and separate fraction matches, check keys, retained controls at both levels, probabilities, two comparator gains and symmetric contrast, including each deletion. Flip each target outcome in its own held-out forecast. This checks 478 repeated records, including the original 18.
- [Weight bound](envelope.py) and [output](envelope.txt). A and B are losses without and with the conditional offset. At weight zero both discard the prior residual. At weight one they carry it forward in full. wA, wB and wD are the smallest minimizing weights for A, B and A−B respectively. Exact quadratic coefficients between clipping boundaries and interpolation of a separately calculated curve give the same minima within 1e-12.
- [Forecast grid](gate.py) and [output](gate.txt). M and U denote marked and unmarked. Compare no offset, an offset only at marks and the same offset regardless of label, always requiring past support to adjust. The independent computation enumerates matches by state, recorder and cycle. It uses exact fractions for the full roster and each deletion. The primary calculation caches other-block profiles by block, ship flag, trend and surface age capped at 20. These are all the arguments selecting other-block matches in the surface phase.

The same analyst wrote the programs. The two routes share tables, the reader and the design. Neither constitutes an independent biological replication.
