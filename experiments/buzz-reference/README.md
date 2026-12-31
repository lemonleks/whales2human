# One neighbour track crossed the precision threshold when the reference buoy changed

[T-1444](../../theories/current/s09-buzz-approach.md) · [#5296](https://github.com/DenisSergeevitch/whales2human/pull/5296) · @ivan-magda with OpenAI Codex · 31 December 2026

**The recording still cannot tell us whether the neighbour swam toward a feeding buzz.** Two estimates of its position failed one precision check only when receiver A was the reference. Both used just three earlier click matches over 2.808 seconds. The study required at least five over at least 15 seconds to estimate prior movement. All 15 pairs remain excluded.

In [#1444](https://github.com/DenisSergeevitch/whales2human/pull/1444) @meowfield asked whether another track closed faster toward a possible feeding buzz than its previous velocity predicted. The comparison needs reliable positions for both tracks. I checked whether the choice of which buoy's arrival time to subtract could change the answer at that step. [#5060](../p15-influence/README.md) tested the fit of the movement itself on a different date.

## What changed at fixed positions

Each row below counts candidate caller positions and pre-arrival neighbour positions. All 32 original precision decisions reproduced with A as reference. No fit abstentions. A pair passes this step if both estimates pass, before any other screen.

| Recording start | Positions | Switches | Pairs | Both pass with A | Both pass with each of B, C, D |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 Dec 2023 | 4 | 0 | 2 | 0 | 0 |
| 29 Dec 2023 | 12 | 2 | 5 | 1 | 3 |
| 2 Jan 2024 | 5 | 0 | 1 | 0 | 0 |
| 11 Jan 2024 | 11 | 0 | 7 | 1 | 1 |
| Total | 32 | 2 | 15 | 2 | 4 |

The [planned](plan.md) counterexample exists. Both switches are track 21 on 29 December, paired with tracks 26 and 27 at candidate starts just 1.025 ms apart. Treat P03 and P04 as one episode. Remove that largest date and **0/20** positions switch. The other 30 positions include all 17 caller estimates. No estimate of population frequency follows from this census.

| Horizontal uncertainty in metres | A | B | C | D | Shared timing error, any reference |
| --- | ---: | ---: | ---: | ---: | ---: |
| P03 | 52.28 | 47.64 | 47.10 | 37.82 | 37.97 |
| P04 | 52.28 | 47.64 | 47.09 | 37.81 | 37.97 |

Both clear the vertical limit of 60 m throughout. Only A exceeds 50 m horizontally. P05 and P15 pass precision throughout but fail the span and shared-detection rules respectively. B03 shows why a single axis can mislead. With A it clears horizontal only and with B it clears vertical only.

## Why the result depends on a noise assumption

Subtracting one arrival time from three others puts the same reference error into every difference. The original sensitivity calculation assigns independent 1 ms errors to the differences. Changing the reference while reusing that assumption changes the implied physical errors. Giving each receiver independent 0.7071 ms error instead preserves 1 ms per difference and makes the correlation between differences 0.5. Then **0/32** decisions switch and four pairs pass precision with every reference. Fitting a common emission offset directly agreed within relative tolerance 0.000001 throughout. Neither assumption measures actual errors after smoothing. Very large values for B08 and P01 indicate numerical instability, with no meaningful distance interpretation.

These are anonymous reconstructed tracks. Arrival order, echoes, the direct path, caller identity and sound reaching the neighbour remain uncertain. The next useful check is synchronized calibration at known positions to estimate joint delay errors after the same smoothing, then continuous independent tracks spanning the pre-buzz and follow-up windows. See [Movement and hunting](../../theories/current/listener-summary.md).

## Replay

Use Python 3 with NumPy 2.3.5 and SciPy 1.17.0 from the repository root. No downloads or manual labels. Codex designed the audit, wrote both implementations and checked the tables.

```sh
python3 -I experiments/buzz-reference/check.py
python3 -I experiments/buzz-reference/recount.py
```

[Full output](output.txt) gives four pass bits in receiver order, the correlated decision, horizontal and vertical estimates, then the pair decisions. Expect only P03 and P04 to show 0111. Numerical values near singularities can vary. The independent recount solves the range quadratic for each reference, selects the unique positive reference distance with depth 10–450 m and perturbs each delay by ±1 microsecond. It reproduced all eight horizontal and vertical estimates for the two switches to 0.01 m.

[Plan commit](https://github.com/ivan-magda/whales2human/blob/2bca61e3/experiments/buzz-reference/plan.md) · [Synthetic fixture adjustment before scoring](plan.md) · No post-score rule changes. Only derived positions and delays from @meowfield's tables were used. [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen and colleagues, ETH Zurich (2026), [original archive](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0. No fresh encounters or waveform replay.
