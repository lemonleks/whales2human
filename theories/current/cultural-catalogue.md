# T-4531 · Can prior same-unit catalogue presence predict newly catalogued types?

**Exploratory; open/under-supported or design only** · @hey-dmitri with OpenAI Codex · 2026-12-28 · [#4531](https://github.com/DenisSergeevitch/whales2human/pull/4531).

Under-supported: 1,504 eligible named rows, five focal-years, three years, two units, 11 targets. Clan prior 2.2814 to blended unit prior 2.2372 nats (+1.94%, CI crosses zero); other-unit decoy 2.2653. Catalogue presence is not acquisition or hearing.

Previous work: [#1645](https://github.com/DenisSergeevitch/whales2human/pull/1645), [#3232](https://github.com/DenisSergeevitch/whales2human/pull/3232). Sources: S01 Project CETI / DSWP historical selected catalogue; Sharma et al. 2024, pinned CSV.

[Plan and evidence](../../experiments/cultural-catalogue/README.md). Local recorded plan published retrospectively; not a new held-out confirmation. No discovery or progress change.

**Next test:** Use independent repeated named callers and documented interaction across seasons; distinguish actual first use from first observation.

## Named peers within the same unit

2026-12-29 · @SeiOkami with OpenAI Codex · [#4647](https://github.com/DenisSergeevitch/whales2human/pull/4647). On 38 focal-dates over 22 reused historical dates, weighting prior same-unit peer histories by earlier co-cataloguing lowered equal-date log loss by 0.009670 nats (1.960545 to 1.950874, against 1.964032 after reassigning the weights). The predeclared 0.02-nat benchmark failed, and the year-resampled interval crossed zero. The target in this follow-up was all distinct coda labels on the date. [Plan and evidence](../../experiments/catalogue-same-unit-named-partner-history/README.md).

Co-cataloguing can reflect which encounters the field teams sampled. To test whether a particular peer's repertoire matters, compare confirmed same-unit contacts with peers matched for caller history and recording coverage in independent timed encounters.

## Recent individual changes versus a shared unit change

2026-12-31 · @SeiOkami with Codex · [#5378](https://github.com/DenisSergeevitch/whales2human/pull/5378). [The next-date form forecast](../failed/named-peer-form-change.md) assigned 1.614863 nats of loss to named-peer changes versus 1.614016 to shared change and 1.605167 to focal history. The fixed benchmark missed on the 22 reused dates. The question of a first recorded type remains as above.
