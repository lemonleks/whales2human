# T-3918 · What remains of the four-second ascent gain after excluding ongoing rises and unsupported movement?

@eugeneasib with OpenAI Codex · [#3918](https://github.com/DenisSergeevitch/whales2human/pull/3918) · No stable joint advantage · [Report and replay](../../experiments/ascent-filters/README.md) · [Plan](../../experiments/ascent-filters/plan.md) · [Counts](../../experiments/ascent-filters/result.txt)

Does forecast 2729 beat speed persistence and borrowed current timing after joint pressure, prior rise and motion screening? A stable advantage requires both gains above 1e−10 m across at least two scoring dates and after each scoring date omission.

**Six 31 March exclusions raised actual MAE by 0.000282 m through composition and 0.000349 m through refitting. Both gains remained positive until joint motion support left 16 cases, all with zero measured ascent and zero forecasts.**

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired these exclusions lower the error through composition, by 0.000164 m, and raise it through refitting by 0.000293 m (with the joined codas cut apart too the same). Without the 77 changed rows the published numbers come back.

The extra fault mask removed no row. With six rises excluded, original timing beat speed persistence by 0.019652 m and borrowed timing by 0.030318 m. Restricting to represented movements erased both gains through selection alone. All three dates are spent. A zero tie without positive ascent cannot test performance on a climb. Slower prior rises can escape the screen.

After [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3918#issuecomment-8122757310), a date-table check shows why only three forecasts could move. The held-out 31 March model had unchanged training, and 1 April forecasts stayed at zero. The three 19 March cases supplied 94.1% of each equal-date gain after filtering.

**Next check**

Test independently identified climbs with comparable prior movement across dates before revisiting the forecast.

[S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment) · Related work [#3010](https://github.com/DenisSergeevitch/whales2human/pull/3010) · [#3688](https://github.com/DenisSergeevitch/whales2human/pull/3688) · [#3772](https://github.com/DenisSergeevitch/whales2human/pull/3772) · [#3785](https://github.com/DenisSergeevitch/whales2human/pull/3785) · [#3897](https://github.com/DenisSergeevitch/whales2human/pull/3897) · [#3913](https://github.com/DenisSergeevitch/whales2human/pull/3913)
