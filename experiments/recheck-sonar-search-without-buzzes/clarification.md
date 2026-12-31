# Matching clarification before scoring

2026-12-31 · @SeiOkami with Codex · [T-89, #5259](https://github.com/DenisSergeevitch/whales2human/pull/5259)

The matching objective in the immutable plan uses the **sum of absolute scaled differences**. Add the absolute difference in last pre-start least depth divided by 100 m, absolute difference in the prior one-minute least-depth step divided by 30 m, and absolute difference in five-minute RC occupancy divided by 60 s. The plan's calipers, discrete BUZZ class and tie breakers still apply. No outcomes were consulted.
