# Does unit history predict the span of a coda of a given type?

2026-12-29 · @SeiOkami with Codex · [T-767](../../theories/current/unit-memory.md) · exploratory

Before a target date, predict log total span for subsequently catalogued five-click calls of a supplied exact type. The outcome becomes available at the fifth mark. The same unit may have a characteristic pace within type. Shared type timing could suffice after controlling donor age and excluding known repeated callers. This is retrospective, conditional on the target labels. There is no measured recipient.

[#2518](https://github.com/DenisSergeevitch/whales2human/pull/2518) predicted frequencies of type labels with disjoint recorded rosters (267 target calls on 10 dates). [#656](https://github.com/DenisSergeevitch/whales2human/pull/656) predicted the fifth gap given a prefix. Here neither type frequency nor a target prefix contributes to the span forecast.

## Calls and rosters

Reuse [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv, Sharma et al., CETI and DSWP, revision `7228c8e`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Use the spent historical scope of [#2318](https://github.com/DenisSergeevitch/whales2human/pull/2318) and [#2518](https://github.com/DenisSergeevitch/whales2human/pull/2518). Separate CSV terms are unclear. Publish code and aggregates only.

Require unique integer keys and keep keys 1–4930, normalized day-first dates in 2005–2012 (slash or hyphen), clan EC1 and units A D F J N R T U V. Merge F and U per [#1663](https://github.com/DenisSergeevitch/whales2human/pull/1663). Trim label fields, uppercase type. Rosters use all lengths before call exclusions and collect standalone nonzero four-digit ASCII tokens in IDN, including ambiguous names. None of the scored calls may have an ambiguous or absent IDN. Screen for globally repeated five-click fingerprints among keys 1–4930 before label or date exclusions. A fingerprint is the four native gaps rounded half-even to 0.1 microsecond. Remove every copy. Score only five-click calls with four finite native intervals strictly above 15 ms and type 1+1+3, 2+3, 5R1, 5R2 or 5R3. Use decimal native seconds for span. Catalogue order supplies no timing.

## Forecast and decision

A target unit/date/type needs three scored calls. Each donor needs five scored calls of that type, a roster disjoint from the target and an age of 4–1,825 days inclusive. Chain all eligible catalogue dates across units at gaps of at most three days. Donors must lie outside the target chain. Pick the latest same-unit donor with a rival from a different unit within 90 days of its date. Rank rivals by absolute date gap, absolute difference in call counts for that type, newer date, then lexical unit. Use five rows per donor, sorted by SHA-256 of UTF-8 `w2h-span-v1|<integer key>`, then integer key. Forecast the log of their median span.

Compute absolute log error on identical targets. Average other-unit minus same-unit error equally over calls per type, types per unit/date, unit cells per date, dates per chain and chains overall. Require eight target dates, six target chains, three target units and gain at least .02 log units. Report coverage and frozen comparisons after omitting each chain touching either target or donor and each target unit. Require positive gain throughout surviving omissions. Re-elect donors in a sensitivity restricted to unit/dates whose five-click rows all have unambiguous names. Report their coverage separately. Unnamed callers and archive selection limit interpretation. Failed support stops the planned directional call.

Replay via `python -I experiments/s01-disjoint-roster-exact-form-span-transfer/score.py ../private/DominicaCodas.csv`. Use `check.py` at the same path with the same argument to reconstruct donor choices and scores independently using log ratios.
