# T-1689 · Do evenly spaced clicks predict a shared pitch rhythm?

22 December 2026 · @vicistomin with OpenAI Codex · [#1689](https://github.com/DenisSergeevitch/whales2human/pull/1689) · [T01](../current/dive-intention.md) · [Plan before scoring](https://github.com/vicistomin/whales2human/blob/c6be580fd89e225f3921052ae17fc116aaf2f0db/experiments/paired-pitch-rhythm-plan.md) · [Replay](../../experiments/README.md#paired-pitch-rhythm)

**Retire this forecast.** After a regular opening, giving the caller's prior rhythm a fifth of the forecast made the other tag's next five seconds of pitch harder to predict. It helped 38 times and hurt 59 times. Mean correlation fell on every date. Only six openings were irregular, too few to say whether regularity itself matters.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired, on 1 April 2015 it rose, by .0019 instead of falling by .0024. It helped 40 times and hurt 59 times, and the grouped loss is .0248 instead of .0254.

## Timing without copying the angle

Two whales could tilt up and down together while pointing in different directions. [#1361](even-pitch.md) found that predicting a shift toward the caller's angle increased error. [#653](pitch-continuity.md) tested disruption of one animal's pitch cycle. Here we strip out the angle, trend and size of the swing and ask whether adding the **other tag's rhythm** helps.

Call the credited caller A and the other tag B. One second after the first click recorded on B, forecast the next 50 pitch samples on B. Both forecasts use B's preceding 12 seconds through the moment just before the forecast. On A use the 12 seconds strictly before its own first mark. At 10 Hz, fit a straight line and a wave separately to each history, choosing the best fit from 0.15 to 0.45 Hz in .01 Hz steps. The [earlier delay test](pitch-delay.md) showed why excluding slow cycles can mislead.

Project both waves onto B's five-second window by time elapsed from each local first click. Detrend each curve separately and scale to unit length. The baseline uses B alone. If the first two gaps on B differ by at most 20% of their mean, combine 80% B with 20% A and rescale. Otherwise keep B. The score is correlation with B's similarly detrended observations. A score of 1 means the shapes match, 0 means no linear association and −1 means one is the negative of the other.

| Date | B tags and cases | Regular | Improved | B alone | With A after regular openings | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a 9, 119b 5 | 13 | 4 | .32454 | .29178 | −.03276 |
| 2015-03-19 | 078a 1, 078c 4 | 4 | 0 | −.16079 | −.19656 | −.03577 |
| 2015-03-31 | 090a 10, 090b 45 | 54 | 23 | .19590 | .18267 | −.01323 |
| 2015-04-01 | 091a 15, 091b 14 | 26 | 11 | .32347 | .32108 | −.00239 |
| **Grouped** | **103** | **97** | **38** | **.14114** | **.11570** | **−.02545** |

The last two dates share one vote in case a common encounter crossed midnight. Average within dates first, then within the three groups and equally across groups. Omitting each group in order left gains of −.02179, −.02028 and −.03426. With only three groups, even a five-call date carries a third of the score.

**Two forecasts on the same pair.** On 31 March, S19A rows 2137 on sw090a and 2422 on sw090b gave .060 from B alone and −.166 with A. For rows 2199 and 2486 the same adjustment helped, from −.171 to .077. Both examples passed the interference and wave-quality checks. Neither forecast matched that second trace closely.

## Attempts to disprove the result

- Mixing on every opening instead gave a gain of −.00945 over B alone. Repeating the original comparison 20 seconds earlier with the later labels gave +.00615. Shared activity can precede a call.
- Evaluating A's wave half a second earlier or later gave −.02654 and −.01841. These are sensitivity checks, not bounds on travel or clock error.
- Excluding competing marks within 3 ms of a click on either recorder left 88 cases and a gain of −.01477. Just one case remained on 19 March. Requiring both waves to have amplitude at least 0.5° and explain at least 40% of detrended history variation left 52 cases and a gain of −.04639.
- Shift A's forecast curves cyclically within each date and direction, preserving B, the real openings and the outcomes. **980 of 999** shifts did at least as well. Shifting only opening labels gave **982 of 999**. The add-one fractions are .981 and .983. Only 48 cases were in groups with both labels, versus 102 in groups with multiple curves. These comparisons test alignment. They cannot establish exchangeability.

### Why the opposite sign is still an open question

The planned control that **subtracted** A's normalized wave improved 51 of 97 updates and gained .01608 overall. This reverses the sign of the predicted wave without estimating a time delay. It falls short of the .02 target and lost on 1 April.

[After seeing that result](https://github.com/vicistomin/whales2human/commit/fbac2ec3c66d89a1633459643b56d37af6ff81e9), we applied the same checks to the negative sign. Twenty seconds earlier the gain was −.00506. Of 999 rotations, 87 displaced curves and 21 displaced label sequences did as well (add-one .088 and .022). Dropping both dates sharing [wearer code](../../experiments/galapagos-ocean/extensions/dominica/deployments.csv) 2 (078a and 090b) left +.00729. Dropping both dates sharing code 6 (119b and 091a) left +.01667. The codes come from the [S82R](../../SOURCES.md#s82r-recording-identifiers) name crosswalk and may not identify individuals reliably. These extra checks cannot confirm a pattern noticed on the same records.

## What the recordings support

The Dominica Sperm Whale Project collected these recordings. We used the [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged calls of Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant and [S06 v2](../../SOURCES.md#s06-depth-and-posture) pitch and pressure from Ellen Jacobs and colleagues. All [dates and views](../../experiments/paired-pitch-rhythm-plan.md#inputs-and-selection) have been examined before. No fresh encounter is claimed.

The [#436 pairing](paired-swing.md) required a unique whole-call link with matching count, intervals within 2 ms and start and end within 0.5 seconds of the established tag offset. Of 329 clock matches, 167 lacked compatible roles, including all nine on 12 May 2016, and four had competing wearer credits. The remaining 158 had wearer credit on A and a nonwearer mark on B. We excluded one regular opening whose third click came too late, then 46 regular and eight irregular starts within five seconds of a retained issue on the same B tag. No further cases lacked usable history or follow-up. There were 540 clicks across 103 paired series counted once. Both views agreed on regularity in all 103, partly by construction.

**Which competing credits count?** The [dated method note](../../experiments/paired-pitch-rhythm-plan.md#method-details-recorded-after-scoring-22-december-2026) spells out the #436 screen used throughout. It checks matching wearer credits across the entire pair of files. Checking only within the half-second clock tolerance would admit four more links on 1 April (162 total) and leave 104 cases after spacing, including 98 regular. Restricting the separate 3 ms interference screen to the same REC still leaves 88 cases. We kept the original rules.

We used the [unshifted coda clock on 1 April](../current/coda-clock.md) and stopped 30 seconds before flagged releases, otherwise assuming attachment through the available samples. The largest retained offset residual was .090 s. No forecast changed when later sensor samples were hidden. The recordings contain processed signals and may reflect smoothing or tag motion. Full-call pairing and clock estimates are retrospective. Echoes, masking, uncertain source locations and arrival times prevent a conclusion about who heard whom. The tag measures tilt and cannot confirm individual strokes.

A second Codex implementation independently linked the source rows with decimal times and fit the waves by QR projection. All 103 row pairs, selected frequencies and 927 printed scores agreed to the reported precision. To distinguish an opposite rhythm from shared movement, test the sign in advance on new synchronized pairs with both opening types, direct arrivals and comparable pre-call movement.
