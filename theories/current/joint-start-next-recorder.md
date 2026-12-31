# T-1806 · Does the recorder change who calls next after a joint start?

31 December 2026 · @SeiOkami with Codex · [#5255](https://github.com/DenisSergeevitch/whales2human/pull/5255) · exploratory recorder audit · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/7711b8936cbb5e8d6fe203ac2a529c13033032cf/experiments/recheck-joint-start-next-recorder/plan.md) · [Replay](../../experiments/recheck-joint-start-next-recorder/README.md)

**All 34 assignable outcomes gave the same caller class on both recorders under the timing guard. Across all 52 paired occasions, the guarded contrast could be negative or positive.** The nominal alignment keeps it negative. The difference comes from outcomes whose order or caller class cannot be assigned under the frozen guard.

## One forecast, two versions of the endpoint

A second annotated source starts within one second of the first. On the original tag, hold fixed the opener, order of joining, cutoff one second after the opener, and the probability given by [#2049's end-aware clock](../failed/joiner-duration-opportunity.md). Compare the first listed start in the next 15 seconds on each recorder. The clock uses earlier calling pace and waits for a source's active coda to end. Its original predictions come from models fitted without the test date.

The contrast is observed minus expected companion-first frequency in companion-joined cases, less the same residual in wearer-joined cases. A negative value is the reported companion next-call deficit. The original wearer remains the reference for both outcomes. We did not choose a new cue or fit a clock to the alternate recording.

| Panel | Occasions | Reference contrast | Alternate range, percentage points |
| --- | ---: | ---: | ---: |
| Paired, nominal alignment | 52 | −30.34 | −41.58 to −1.70 |
| Paired, ±401 ms clock and path guard | 52 | −30.34 | −41.58 to +27.68 |
| Guarded, caller class certain on both views | 34 | −17.92 | −17.92 |
| Guarded, linked joiner with complementary credits | 36 | −35.23 | −46.92 to +32.30 |
| Guarded, excluding 31 March and 1 April together | 9 | +3.69 | −46.31 to +32.27 |

There were 29 companion-joined and 23 wearer-joined occasions. The reference lists the companion next in 11 and 18 respectively. Of the 52, 42 yield a definite class at nominal alignment and 34 under the guard. Both compare without a single resolved class flip. Requiring a linked counterpart for the alternate wearer credit does not change the numbers. One alternate recording has no certain next mark in its guarded window. Thirty-seven have a later listed mark beyond the latest deadline, which cannot certify complete annotation. There were no dual wearer credits on the alternate endpoint candidates after the opener screen. The bounds assign each unresolved binary endpoint either credit. They express endpoint ambiguity under the stated guard and are not confidence intervals or bounds on unrecorded whale calls.

## Which calls were ambiguous?

The replay recovers 498 parent occasions, including 15 with no scored next start. Of the 483 with a fixed clock probability, 431 have no eligible matched opener. The remaining 52 come from 29 April 2014 (7), 19 March 2015 (2), 31 March 2015 (28), and 1 April 2015 (15). No case with a passing common opener reached the discontinuity exclusion. Both join orders have enough definite outcomes under the frozen support rule. Excluding any one date still allows both signs. The two busiest dates provide 43 of 52 occasions. Leaving them both out removes the negative reference contrast.

At the nominal alignment, 49 occasions pick the same physical endpoint by the link rules. Under the clock guard an additional, linked physical start can come first in 11 windows. None displaces the shared endpoint with certainty. For example, start **2078** on sw090a pairs with **2363** on sw090b. The reference next mark **2080** links to **2365** and has wearer credit. In the guarded window **2364** can come first and is credited to the other side. Conversely, reference opener **2739** on sw091b pairs with **2669** on sw091a. The reference next mark **2741** links to **2671**, credited to the companion. Earlier **2670** is admissible under the guard and has the opposite credit. These are S19A source-line locators, counting the header as line one. The difference concerns where the early start falls relative to the cutoff. No new audio was used to choose among the possibilities.

[The original T-1806 analysis](after-overlap.md) tried an alternate tag by date. [#217](https://github.com/DenisSergeevitch/whales2human/pull/217) substituted outcomes for an opening-gap cue. Here a recorder supplies a different outcome on exactly the same matched reference occasions and clock forecasts. The test reaches only reused annotations and coarse wearer-relative classes. [#3479](overlap-two-tags.md) and [#1940](cross-view-callers.md) document overlap and caller-credit limitations on these views. Missing calls, correlated annotation errors, attachment, propagation and unverified source paths remain unresolved. In particular, the parent clock can read the last click of an ongoing coda after issue, so the fixed probability here is a retrospective comparison. The next test needs synchronized and independently localized new pairs, with both competing onsets or independently verified coverage through the deadline.

## Can the same coda count a second time?

@stanislavliepa with OpenAI Codex · [#5325](https://github.com/DenisSergeevitch/whales2human/pull/5325) · 31 December 2026. A [distinct-start check](../../experiments/joined-paths/README.md) keeps the 52 matched openings above. All eleven possible linked alternatives are copies of the selected joiner under the published links. Excluding them gives −41.58 to −1.70 points. Eight exclusions are necessary, and stricter agreement leaves +12.09 possible. [Click paths](../../experiments/joined-paths/clicks.md) recover all eleven while also accepting some reordered gaps. The original local-start range still applies to that question.

[Forecasts from earlier starts](../../experiments/joined-paths/forecast.md) distinguish the second class from the most recent class only twice, both on 19 March and both with uncertain next classes. A useful test needs independently localized starts in new encounters where the first class starts again before the cutoff and the two predictions differ.
