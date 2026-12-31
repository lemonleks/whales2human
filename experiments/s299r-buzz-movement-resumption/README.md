# Replay

[Plan](plan.md) · [Scorer](score.py) · [Independent check](check.py)

Run from the repository root with Python 3.11 and NumPy 1.26. Supply the pinned original CSV as `PATH_TO_SUPPLEMENT_CSV`. Both commands verify its digest. The checker also reconstructs eligibility from preceding/succeeding interval endpoints and verifies ridge predictions using normal equations.

```sh
python -I experiments/s299r-buzz-movement-resumption/score.py PATH_TO_SUPPLEMENT_CSV
python -I experiments/s299r-buzz-movement-resumption/check.py PATH_TO_SUPPLEMENT_CSV
```

On 2026-12-29 before opening the data, we implemented the largest-date check as a refit after removal, with ties at the largest count resolved by the first date group in tag order. Gaps greater than zero and less than one second remain fractional. Only negative gaps within the stated tolerance are clipped to zero. Unknown durations prevent follow-up across their starts even when a preceding buzz itself is usable. Anchor counts include distinct starts inside barriers, and anchors at or after the censor are counted separately until the sonar cutoff. Date bootstrap intervals describe the variation in held-date scores.

The checker starts with `CHECK_PASS n=451 dates=11`. It emits coverage and held-date scores, then the exact-decimal gap audit for the date with highest baseline error. The [result](../../theories/failed/s299r-buzz-movement-resumption.md) describes the unstable primary forecast, the prespecified ≥1 s comparison and the checker tolerance update after the first score.

The same command reports a post hoc timing check under `post_hoc_sub_nanosecond_check`. It zeros 190 positive preceding gaps shorter than one nanosecond, refits each held-date model with constant training columns removed and checks the predictions against the second solver. The outcome gaps, eligible cases and frozen scores stay unchanged.
