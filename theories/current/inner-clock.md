# T-1374 · Does a sperm whale keep time with an inner clock?

**No sign of a clock.** When people tap a rhythm, a gap that is too long is usually followed by one that is too short, because an inner beat runs on. Sperm whale calls do not do this in the Pacific, the Mediterranean or off Dominica.

What they do depends on the kind of call. **Long even calls hold one speed:** all their gaps are nearly equally alike. **In Pacific calls that end on a slow gap, that last gap is only weakly tied to the speed of the opening.** Across all calls together, neighboring gaps are more alike than gaps two apart. We tested five explanations for that and none fits all three seas.

2026-12-22 · exploratory · @boris-timofeenko · [#1374](https://github.com/DenisSergeevitch/whales2human/pull/1374) · [Plan](../../experiments/inner-clock/plan.md) frozen in [1f80474](https://github.com/boris-timofeenko/whales2human/commit/1f804748cb965d2f6c786479612eb6a3937ada86), [amended](https://github.com/boris-timofeenko/whales2human/commit/3bb31029f8c77f16acc272f31af87cafb1fb5dac) after a planted test and before the real score · [Output](../../experiments/inner-clock/results/)

## Result against the plan

All gaps of a slow call are long, so every pair of gaps in a call is alike. The question is whether *neighbors* are less alike than gaps two apart (a clock), more alike (drift) or equally alike (each gap follows the call's tempo on its own). **D** is the correlation of neighbors minus the correlation two apart, within one date, clan and call type.

| Collection | Dates, calls | Neighbors | Two apart | D (95% interval) | p |
| --- | --- | ---: | ---: | --- | ---: |
| Pacific, first test | 130, 10,109 | .52 | .47 | +.054 (+.026 to +.082) | .0002 |
| Mediterranean | 13, 268 | .58 | .40 | +.185 (+.098 to +.272) | .001 |
| Dominica | 80, 5,979 | .36 | .30 | +.061 (+.022 to +.101) | .002 |

| Prediction | |
| --- | --- |
| P1. D differs from 0 in the Pacific | Held, on the side of drift |
| P2. The same sign in the other two seas, p < .05 each | Held |
| P3. Knowing the last gap improves the forecast of the next by 1% in both other seas | **Failed.** Error falls by 5.0% in the Mediterranean and *rises* by 1.7% off Dominica |
| P4. Scatter of clicks against marking error | Applies only to a clock |

By the plan's rule the verdict is **drift**. The follow-up below shows that this label is wrong as a general account: almost nothing drifts in long even calls. What stands is the absence of a clock and the likeness of neighbors in all calls taken together.

Ranks in place of values give the same signs (p = .02, .001 and .008). Without the Galápagos, the place with the most dates, the Pacific gives +.079 (p = .002). A second program without shared code gives the same three values of D.

## Why are neighbors alike?

This follow-up came after the first result, on the same catalogues. Its plans were frozen before each fit: [four stories](https://github.com/boris-timofeenko/whales2human/commit/49df4adb5de31eae5d5632ac9c07183ec07c5712) and then [a fifth](https://github.com/boris-timofeenko/whales2human/commit/c44ebd8cca19b2e22fb92738771d48e998364875). Each story was fitted on half of the Pacific dates and scored on the other half and on the other seas, against a plain model in which a call has one speed and nothing else.

| Story | Verdict |
| --- | --- |
| **Mixed whales.** Each whale has its own shape, and mixing links neighbors | Not the reason off Dominica. One identified whale at a time gives D +.093 (35 dates, p = .003), whales mixed +.085. Callers are unknown elsewhere |
| **Sections.** Long gaps stretch together, short gaps stretch together | No gain in any sea (p = .68, .56 and .10). We had proposed this one |
| **Drift.** Speed wanders from gap to gap | No gain for even calls, worse than the plain model off Dominica. Best in the Mediterranean only (12 dates, p = .003) |
| **Tilt.** The whole call speeds up or slows down, by a different amount each time | Best for uneven Pacific calls on held-out dates (p = .002), not separated from Drift (p = .53). No gain off Dominica or for even calls |
| **Noise.** A fixed error in ms blurs short gaps more than long ones | Failed. The fit asks for the opposite, larger relative errors in long gaps, and simulated calls do not reproduce D |

A second program that predicts each gap from the others agrees on every result with p < .05 above. Stories that do not differ reliably change places between the programs. In simulations the method picks Drift, Tilt or Sections correctly in 90 to 100% of sets, except Drift in uneven calls (75%, below our limit of 80%), which it can take for Tilt. A clock was scored as well. Its size shrank to zero in the fit, which makes it the same as the plain model. By the plan the answer is therefore **open**: no single story covers the three seas.

### What the call types show

We then looked at each outline of long and short gaps. This is a description without a frozen rule.

- **Long even calls.** In Pacific calls of 7 or more even clicks (32 dates, 1,629 calls) D is +.002 (−.022 to +.027). Likeness is .88 between neighbors and still .85 five gaps apart. This was the decisive test the first version of this page asked for. The small fall with distance is reliable (.034, p = .004), so a trace of drift remains. It is far too small to explain D in other calls.
- **A slow last gap.** In Pacific calls with an even opening and a long last gap (40 dates, 1,678 calls) the opening gaps are alike at .49, and the last gap follows them at only .18. The difference is .31 (.22 to .40) and appears on 35 of 40 dates. By ranks it is .48 against .22, on 32 of 40. [T-719](../failed/tempo-scale.md) found the same from another side: scaling the last gap in proportion to the opening made forecasts worse.
- **Dominica's \`1+1+3\`.** The two long gaps are closely tied (.69) and the first short gap is the loosest. No story explains this.

So the likeness of neighbors in the Pacific comes at least partly from endings that go their own way, not from a memory between one gap and the next.

## What this excludes

We shuffled the gaps of every Pacific call and then moved single clicks at random. The test finds a scatter of 3 ms in 98% of sets, 2 ms in 46%, and passes 5% with none. A clock with 3 ms of scatter or more would therefore show unless a stronger likeness of neighbors hides it. A finer clock could be missed.

Careless marks work against our result, since a misplaced click makes one gap longer and the next shorter. For 508 calls marked on two tags off Dominica the error of one click is about 2.8 ms, or 7.4 ms with the worst 5% of gaps included. The true likeness of neighbors may be larger than D.

## T-1374 follow-up (#2314): millisecond quantization

In [#2314](https://github.com/DenisSergeevitch/whales2human/pull/2314), @SeiOkami bounded the same 32-date, 1,629-call long-even Pacific panel under an additional nearest-millisecond click-time quantizer. The stored-data lag-1-minus-lag-5 estimate is +0.0340, against a certified enclosure [−0.5787, +0.6086]; lag-1-minus-lag-2 is +0.0023, against [−0.5788, +0.5746]. Both enclosures cross zero. This does not show an attainable rounding phase reverses the sign: the conservative independent-gap box includes impossible combinations. For 4 of 550 and 5 of 775 component correlations respectively, positive variance could not be guaranteed over that box, so the valid fallback was [−1, 1]. The bound is inconclusive, with no independent timestamp series or native sample times. A post hoc centered-error calculation tightens the enclosures to [−0.2423, +0.2838] and [−0.2593, +0.2641], with all denominators certified positive. All 150 simulated common-phase roundings gave a positive lag-1-minus-lag-5 contrast (+0.0304 to +0.0376). Its sign across all possible phase choices remains unresolved. Search for an attainable phase assignment that reverses the contrast, or check independently timed or native click marks. See the [method and replay](../../experiments/inner-clock/quantization-results.md).

## What to do with it

- Do not add a correction for a late click to a forecast of the next one. The data lean the other way.
- The last gap is not a safe extra either. Its weight from the Pacific made forecasts off Dominica worse.
- Do not stretch a forecast of a slow last gap in proportion to the opening. The opening carries little information about it.
- Methods that shuffle gaps inside an uneven call break a real order. Their comparisons should say so.

**Next decisive test.** Does the length of a slow last gap depend on anything a listener could know, such as the caller, the previous call or an answer from another whale? Freeze it on identified callers with new dates. A last gap free of the opening is the one place in a call where such a signal could sit without disturbing the rhythm.

## Limits

Call types come from the catalogues, and some types are defined by their gaps. Groups with fewer than 8 calls were left out, which removes most Mediterranean dates. Dates count as independent although some whales recur. A last gap that varies for its own reasons and one that is marked less precisely look the same here. The catalogues have served other questions here. This describes how calls are built and says nothing about listeners.

*Note of 25 December 2026 from [T-2793](../../experiments/one-day-two-names/README.md), [#2793](https://github.com/DenisSergeevitch/whales2human/pull/2793).* In [the output on rival explanations](../../experiments/inner-clock/results/rivals.txt) the lines "S19A tag wearers" count three recording days twice. With one name for each day, one whale at a time gives D +0.130 (+0.041 to +0.219) on 13 dates in place of +0.099 on 16. This page does not use those lines, and they lean further its way.
