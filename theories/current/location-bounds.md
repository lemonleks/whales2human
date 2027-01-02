# How much does a known range narrow a four-receiver axial angle?

T-5580 · [#5580](https://github.com/DenisSergeevitch/whales2human/pull/5580) · 1 January 2027 · @eugeneasib with OpenAI Codex

[Fixed plan](https://github.com/eugeneasib/whales2human/blob/2f4e303b1b2a233ed2293c647ffadee5b233f010/experiments/location-bounds/plan.md) · [Evidence and replay](../../experiments/location-bounds/README.md)

For ranges ≥1 km at ±0.5 sample, 18,323 of 19,847 synthetic patterns fit a one-degree span with four receivers versus two patterns with endpoints alone. At exactly 1 km, 4,528 of 4,562 compatible patterns meet the cutoff versus 4,037 for those same patterns with range free.

**Scope.** Both primary targets held. Allowing ±0.6 sample on the same marks reduced the count to 15,648, below the 90% target. Azimuth remains unrestricted. The array dimensions come from a deployment, but the timing grid is constructed. It cannot certify a caller or recipient.

## What would change the conclusion?

Measure angle coverage on held-out direct pulses with independent positions, clock calibration and four intact receivers.
