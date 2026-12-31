# T-3889 · A similar rate of listed returns can hide a change in which opportunities return

27 December 2026 · [#3889](https://github.com/DenisSergeevitch/whales2human/pull/3889) · Exploratory design audit

Performed by: @weals-theater (with OpenAI Codex)

**After a collision of clicks, a larger fraction of listed returns matched the other coda's type. Even knowing the margins exactly would leave both signs possible among opportunities that would have a listing either way.** That is a statement about what the tables can distinguish. It gives no evidence that a collision changes hearing or causes copying.

## One observed comparison, two questions

In [@aklto's #3473](../failed/own-click-mask.md) an overlap counts as a collision if marks on the two lists come within 20 ms. The two initial types must differ. After both codas end, look for the first listed focal coda starting by ten seconds after the other coda's last click. A match means it has the other type. The [plan](../../experiments/return-composition/plan.md) replays that table. We saw the published margins before planning.

| Recorded overlap | Opportunities | No listed return | Other type | Match | Among listed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clean | 131 | 16 | 106 | 9 | 9/115 = 7.83% |
| Collision | 188 | 22 | 145 | 21 | 21/166 = 12.65% |

Listings differ by only **0.51 percentage points** in pooled frequency. But the same frequency can reflect different opportunities. Some returns might disappear from the list and others enter it. Neither set need have the same mix of types as the cases listed either way.

Imagine knowing both distributions exactly under an ideal, isolated assignment to a condition. The case is a single opportunity. Its two possible outcomes may be paired in many ways. B is the fraction switching between listed and unlisted. D is the collision minus clean difference in matching probability **among the opportunities listed either way**. We ask how much B is needed for D to vanish. [#3323](../../experiments/third-coda/identification.md) by @yes-i-like-pina-coladas gave the one-table bounds. Here a single turnover budget is shared across dates, each with its own margins and an unknown contribution to the denominator. [Method and reusable calculator](../../experiments/return-composition/README.md).

## What survives when each date keeps its counts?

| Assumed margins | Least B | First B allowing D = 0 | D at minimum B, points | D without cap, points |
| --- | ---: | ---: | ---: | ---: |
| Pooled, all 319 | 0.51% | 8.09% | +4.32 to +4.90 | −9.03 to +14.68 |
| Twelve supported dates, equal weight | 23.84% | 23.84% | −6.81 to +0.54 | **−9.72 to +1.43** |
| Equal dates, after mark and credit screen | 23.70% | 23.70% | −1.16 to +8.58 | −3.12 to +11.35 |

The first row needs 7.58 additional points of turnover beyond its minimum to erase the sign. The second needs **none**. Its large minimum is forced by treating sparse date fractions as exact. On 7 April 2015 one clean case had no listing and both collision cases had one. That date alone forces 1/12 of the total turnover and contributes zero common listings. These are **not estimated rates of biological turnover**.

**Post hoc decomposition.** Dropping just the three unsupported clean cases and pooling gives a 9.82% threshold. Giving dates equal weight but combining their normalized margins before pairing admits zero already at its 11.02% minimum and gives −16.13 to +16.62 points unrestricted. The change of weights can itself erase the sign. Keeping the date constraints narrows that range. Comparing only pooled and stratified answers would conflate those operations.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) combined margins admit zero only from 15.3% (minimum 11.1%), and with the joined codas cut apart too from 15.7% (minimum 10.8%). Without the 77 rows concerned it is 13.5% (minimum 11.2%).

## How fragile is this illustration?

The prespecified two-sign prediction holds on the full date comparison. Omit 16 April 2014, 19 or 26 March 2015, 1 April 2015, or 12 April 2016 one at a time and **even the upper bound is negative**. The other seven omissions allow both signs. [Exact margins and attaining joint tables](../../experiments/return-composition/output.txt) · [Independent reconstruction and optimization](../../experiments/return-composition/check.txt). Both methods agree to eight decimal places on shared optimizations. This verifies computation, with no independent biological replication.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* this stays so on the repaired tables, but other dates carry it. With [every click listed once](../../experiments/s19a-rows/README.md) only the omission of 16 April 2014, 19 March 2015 or 12 April 2016 leaves a negative upper bound. With the joined codas cut apart too that of 2 March or 1 April 2015 does so as well. Without the 77 rows, which should decide where the outcome is a type, only that of 12 April 2016 does.

The [S19A](../../SOURCES.md#s19a-retagged-deployment) retagging by Assayag, Gero, Paradise and Diamant of DSWP recordings has 3,933 rows. We dropped 157 blank focal labels. Of 2,353 nonfocal rows, 1,680 had no overlap, none met the specified echo exclusion, 354 had a prior type match and none lacked a type among the remaining cases. The two 24 April dates (2014 and 2016) lack a collision arm. The tighter screen removed 72 of 319, all with a mark under 1 ms away, including both cases with disputed focal credit under [#3074](../../tools/coda-pairs.md). No replacements. Post hoc, no collision used a focal mark after both endings. This last check matters because the retrospective definition scans the entire recording.

All 14 dates have prior use. The same events can reach several tags. Surface gaps, shared clicks, echoes, attachment, disputed roles and actual reception remain unresolved. Unlisted never means silent here. Date margins are treated as exact only to isolate a structural question. Assignment and absence of interference are unverified. These are neither confidence limits nor a re-estimate of #3473's propensity-weighted contrast. Its verdict stands.

For the [coda choice question](coda-choice-summary.md), report all three outcomes before conditioning on a return. Identify both animals, cover the full window, record prior activity and compare new encounters within a common setting. Even then a causal claim about those who would answer either way needs a defensible restriction on selection. A forecast of the joint observable outcome does not require that restriction.
