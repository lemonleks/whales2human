# Post hoc plan · Review checks for #2314

@SeiOkami with OpenAI Codex · exploratory reuse · [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2314#pullrequestreview-6489267619)

The original [plan](quantization-plan.md), panel, estimand, stored results and verdict remain in place. The review reports a positive simulated lag-1-minus-lag-5 range and narrower enclosures crossing zero. Those review results were known before this replay. Use the same SHA-pinned S02 v2, exclusions and frozen groups. Weight gap-position pairs equally within a group, groups by call count within date, and dates equally. No date is reserved.

1. In each of 150 trials, form cumulative click times in ms with first click at zero. Visit groups in their order of first appearance in the CSV and retained calls in source order. Give each call an independent phase \(k/2^{53}\) ms with integer \(k\) drawn using Python `random.Random(2314).randrange(2**53)`. Add the same phase to all its click times, round by `floor(t + phase + 0.5)` and difference consecutive rounded times. Keep the original eligibility. Score lag 1 minus lag 5 only. Report min, max and count at or below zero, with no inference beyond the trials. Stop if a required correlation is undefined. Verify by exact rounding on the phase grid and a separate direct Pearson calculation.
2. Keep the independent ±1 ms gap box. For centered columns \(u,v\) of length \(n\), use covariance-sum radius \(\sum|u|+\sum|v|+n\) and variance-sum radii \(2\sum|u|+n\) and \(2\sum|v|+n\). Centering is orthogonal projection, so the centered error norm is at most \(\sqrt n\). In linear terms centered columns can be dotted with uncentered errors, whose coordinates have magnitude at most 1 ms. Apply Cauchy–Schwarz to the centered quadratic terms. Use the original rational square-root enclosure, sign-aware division, clipping and [−1, 1] fallback if either variance lower bound is nonpositive. Compute both lag contrasts with frozen weights. Verify by the raw-moment identity and independent panel reader. Report fallback counts. An interval crossing zero remains inconclusive, and only an attainable phase assignment could witness a reversal. Positive random draws do not exclude such an assignment.

```sh
python -I -X utf8 experiments/inner-clock/quantization-review.py "$S02_CSV"
python -I -X utf8 experiments/inner-clock/quantization-review.py "$S02_CSV" --check
```
