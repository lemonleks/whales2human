# T-5104 / T-1268: shared activity clock calibration

A narrow shared activity gate can make the whole-bout pause scan reject too often even when caller waits are independent before the non-overlap screen. Conditioning on the true gate reduces false rejection in one synthetic law, but does not restore high sensitivity to a planted directed timing response.

## Results

The local pre-score plan fixed 9,400 worlds, each containing 14 groups of two bouts, eight gates per bout. Every bout contains 16 calls, each 0.18 seconds long. Caller latencies are generated independently inside an externally given gate then screened for non-overlap. This is a stylized gated-wait benchmark, not a model fitted to whales or evidence of their behavior. The exact conditional offset model fixes order, within-role spacings, non-overlap and both endpoints, preserving the original gate of every onset. The widened-gate reference deliberately misstates gate limits by ±0.35 seconds.

All-cutoff scan rejections, with 99% Wilson intervals:

| Synthetic null | Global | True-gate matched | Widened gate |
|---|---:|---:|---:|
| Uniform slide control, w=3.2 s | 50/1000 (3.50–7.09%) | — | — |
| Independent gated waits, w=1.4 s | 96/1000 (7.46–12.27%) | 59/1000 (4.26–8.13%) | 85/1000 (6.49–11.05%) |
| Independent gated waits, w=3.2 s | 60/1000 (4.34–8.24%) | 47/1000 (3.25–6.74%) | 45/1000 (3.09–6.51%) |

The preregistered P1 criterion is met for the narrow gate: the global rejection lower bound exceeds 5%. The paired global-only/matched-only counts are 78/41 (two-sided exact p=0.000888; descriptive). With known gates, neither null is caught by the preregistered calibration-failure criterion (lower bound above 5%); intervals overlapping 5% do not establish equivalence. Widening the narrow gate leaves excess rejections, showing the dependence on correct gate information. The fixed 2.5-second shortage test had zero rejections in these null worlds; the finding concerns the full scan rather than the original shortage statistic.

In the wide-gate primary plant cell (q=.50, delay=.60 s), 18,818/19,605 selected moves were feasible (95.99%); 14.41% of all scored switch positions were successfully planted. All-cutoff rejections: global 192/400 (48%), matched 167/400 (41.75%; 99% Wilson 35.58–48.19%), widened 153/400 (38.25%). P2's preregistered threshold ≥80% fails despite adequate planting. All other cells, including low planting support, remain in summary.csv; no post-score selection or tuning. This does not exclude other real effects or show a global biological false-positive rate. It does show the need to check independently measured common-state information before interpreting a fast-pause departure as a response.

## Reproducibility

From repository root (Python 3.12.16; NumPy 2.3.5):

    sha256sum -c experiments/quick-reply-shared-activity/upstream.sha256
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B experiments/quick-reply-shared-activity/run.py --jobs 4
    python -B experiments/quick-reply-shared-activity/recovery_independent_check.py

Committed [worlds.csv.gz](worlds.csv.gz) expands to the exact worlds.csv; use gzip -dc worlds.csv.gz > worlds.csv from this experiment directory if checking without rerunning. The committed summary is [summary.csv](summary.csv). 26,200 world-method rows and 55 summary rows. The independent reimplementation regenerates the first world of every cell with separate scalar offset and integer pooled-cutoff statistics; it matches all 935 metrics, and recalculates 1,650 summary metrics plus 314,400 paired-world invariants across all rows without discrepancy. This is independent arithmetic verification over a fixed first-world subset plus full-output accounting, not an independent full Monte Carlo implementation. The full same-code replay was byte-identical before cloud loss and again after recovery. See RECOVERY.md. No raw whale records were used. Nothing changes the checklist or warrants a causal claim.
