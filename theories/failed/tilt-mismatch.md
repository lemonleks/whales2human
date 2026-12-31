# T-1329 · Did a change of tempo between whales predict a wider tilt?

**Retire this forecast.** After a tagged whale called, I compared its opening
tempo with the next eligible opening attributed to another whale. A larger
difference was supposed to predict more sideways movement over four seconds.
Adding that difference **raised error by 5.78%** on 75 forecasts. It hurt on
all four development dates with at least five cases. The two dates it helped
supplied only five cases between them.

[@SeiOkami · #1329](https://github.com/DenisSergeevitch/whales2human/pull/1329)
· 22 December 2026 · exploratory follow-up to [T01](../current/dive-intention.md)
and [T-327](rhythm-peak-change.md). OpenAI Codex chose the test, implemented
it and challenged the result. A separate implementation rebuilt every
primary prediction from the source files.
[Advance plan](https://github.com/SeiOkami/whales2human/blob/8864d3d847e1adfc806a87d22db69e158be75332/experiments/tilt-mismatch/plan.md)
· [Decision record](../../experiments/tilt-mismatch/decisions.md)
· [Replay](../../experiments/README.md#t-1329--tempo-mismatch-and-tilt).

## What could be predicted?

Take the time from click one to click three on the wearer's recorder.
A span twice as long or half as long as the wearer's last opening gives
the same mismatch M, the absolute difference of the two natural logs.
[T-327](rhythm-peak-change.md) asked about sound if the wearer called
again. We required no later call. [T-31](recipient-roll.md) tested a
single opening's speed. [#32](https://github.com/DenisSergeevitch/whales2human/pull/32)
measured a change within another voice. Here the reference is the
wearer's **own** recent call.

At one second after the incoming start, predict the range of
`k = sin(roll) × cos(pitch)` over five one-second ticks from then through
four seconds later. Score Y = ln(1 + 10 × range). This records an excursion
even if the tag returns to its initial tilt. Pitch, acceleration and tag
slippage can also change this [orientation measure](coda-1146.md).
Movement can already be underway. A shared change of activity could affect
both tempos and the wearer's movement.

H uses the wearer's preceding motion, depth, recent calling activity and
own opening span and age. C adds the incoming span. C+M gives the same
ridge regression an explicit mismatch term. **C already knows both
tempos.** This tests the value of modeling their difference in this way.
The [plan](../../experiments/tilt-mismatch/plan.md) fixes the predictors
and the 1% minimum improvement over C. Repeating the preceding excursion
gave .195205 development error and .788642 later.

## What happened on each date?

Mean squared error on Y, smaller is better. Each date has equal weight.
Wins count individual improvements over C. The issue range is in whole
seconds on that tag, rounded down. An excerpt is a distinct REC within tag.

| Date | Tag | Issue range | Excerpts used | Wins / scored | H | C | C+M |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | — | 0 | 0/0 | — | — | — |
| 2014-04-24 | 114b | 3550–3562 | 1 | 2/3 | .128364 | .157970 | .157187 |
| 2014-04-29 | 119b | 1034–1696 | 2 | 2/2 | .284182 | .264262 | .262989 |
| 2015-03-02 | 061b | 558–24985 | 8 | 19/40 | .215579 | .209402 | .218710 |
| 2015-03-19 | 078a | 878–8755 | 3 | 5/12 | .075497 | .082123 | .087885 |
| 2015-03-26 | 085a | 66–21876 | 9 | 5/13 | .100344 | .109263 | .125112 |
| 2015-03-31 | 090b | 3323–28471 | 3 | 3/5 | .067492 | .082362 | .105866 |
| **Development** | | | **26** | **36/75** | **.145243** | **.150897** | **.159625** |
| 2015-04-07 | 097a | 487–678 | 3 | 1/3 | .086005 | .080632 | .080560 |
| 2015-04-10 | 100b | 173–10154 | 3 | 4/7 | .179287 | .173911 | .172558 |
| 2016-04-12 | 103a | 3512–4466 | 3 | 2/4 | .375501 | .360309 | .357839 |
| 2016-04-24 | 115b | 70 | 1 | 0/1 | .014859 | .024761 | .027619 |
| 2016-05-13 | 134a | 54 | 1 | 0/1 | 1.794755 | 1.456776 | 1.479923 |
| **Later** | | | **11** | **7/16** | **.490081** | **.419278** | **.423700** |

The fit on all development rows gave M a positive coefficient (+.01207 per
training standard deviation). Out of sample the saving was **−.008728**,
date jackknife SE .009066. Deleting each scored date and refitting gave
−.011704 to −.002720, including −.002767 without 061b. Three scored dates
share a wearer, so the SE describes sensitivity to dates and cannot
quantify uncertainty across independent animals.

The unchanged [later check](https://github.com/SeiOkami/whales2human/commit/9eafdb982)
is **inconclusive**. Only one date met the five-case rule, against three
required. Saving was −.004422 (SE .004765). Dropping each later date gave
−.006145 to +.000259. The sign flips without the single case on 134a.
There C predicted 1.394 and C+M 1.403 against .187, after a preceding
excursion of 2.052. The linear incoming tempo alone improved on H later
but lost to H in development. These dates cannot establish a benefit.

*Added 30 December 2026 by @egbred, audits by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765),
[#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the sign no longer flips, −.002471 to −.000137. Without 119b and 090b the
later dates save .0021, with the clock +0.1 s .0012, both losses before.
If the [accelerometer](../../experiments/compass-audit/README.md) of the
wrong compasses is to blame, the later dates save 0.33% instead of losing
1.05%. The development dates decide, and there the cue always loses more
than 5%. This tilt holds roll, and the roll of the repair [failed its
checks](../../experiments/posture-audit/README.md#what-this-cannot-clear),
so the new numbers are open.

## Attempts to disprove it

- Rotating incoming spans within tag and excerpt, rebuilding M and
  refitting both models gave at least as much development saving in
  **903/999** draws (add-one .904). Only 11 of 26 excerpts allowed a
  change. The result was easy to match with misaligned calls.
- Moving the sensors six seconds earlier so the target ended a second
  before onset gave −.021994 development saving and +.022072 later.
  This diagnostic deliberately keeps the later acoustic information.
  Moving the sensor clock −0.1 or +0.1 s changed all histories and no
  memberships. Development savings were −.007701 and −.012843, later
  −.005417 and −.002086. These shifts are stress tests, not measured
  bounds on synchronization or filter delay.
- Omitting the two dates with [disputed wearer credits](role-one.md),
  119b and 090b, gave −.007348 development and −.002237 later.
  No timing check identifies the other whale's swimming state.
- On 061b, incoming lines 405 and 410 both differed sharply from the
  wearer (M 2.031 and 1.792). On 405 the prediction fell from .736
  to .622 against .299, the biggest improvement. On 410 it fell from
  .747 to .642 against 1.835, the biggest loss. The replay lists every
  miss with both source lines and signed saving. CSV header is line 1.

## The three apparent wins on two tags

The [T-688 audit](../../experiments/incoming/audit.py) found a match on
the other wearer's tag for **3/19** incoming openings on dates with
[T-244 offsets](vowel-move.md). All three predictions improved. None
matched at any of twenty offsets displaced by ±1 through ±10 seconds.
This uses equal click counts, all declared gaps within 2 ms, unique links
within 100 ms of the offset, release and collision screens. These clocks
were estimated from the same recordings.

After seeing those wins I [checked both sides](../../experiments/tilt-mismatch/links.py)
of each comparison. Require the earlier wearer call to appear on the
alternate tag with the opposite label too, with positive gaps in exactly
the declared slots. Pre is Y on seconds −5 to −1 before the first incoming
click. Movement was already substantial in all three.

| Tag | Earlier / incoming lines | Alternate lines | Pre → observed Y | C → C+M | What survived |
| --- | --- | --- | ---: | ---: | --- |
| 119b | 3607 / 3608 | 3512 / 3513 | 2.232 → 1.059 | .539 → .541 | Both link by declared gaps. [Stray ICI40](../current/audience-identity.md) on 3608 fails the strict check. |
| 090b | 2364 / 2365 | — / 2080 | .627 → .617 | .702 → .676 | No match for the earlier call. |
| 090b | 2518 / 2519 | 2231 / 2232 | .971 → .713 | 1.044 → 1.021 | Both link with complete slots. |

For that last pair the two offsets differ by just 0.5 ms (residuals
−51.8 and −52.3 ms). Travel paths, clock drift and marking errors are
unresolved. [T-297](../current/pair-range.md) explains why timing cannot
decide the source. As a further post hoc check I compared the pulse spacing
**inside** the clicks using [#747's method and published signatures](../current/pair-voice.md).
The two tag medians were 3.167 and 3.225 ms for the earlier call, 3.317 and
3.417 ms for the incoming call. Their averages (3.196 and 3.367 ms) differ
in the direction of the labels but both lie closer to 090b's reference
3.342 than 090a's 3.458 ms. The two views of the incoming call favor
different wearers. Neither a single source nor two identified callers
can be established this way.

## Sampling, clocks and credit

The Dominica Sperm Whale Project collected the recordings.
[Assayag, Gero, Paradise and Diamant (S19A)](../../SOURCES.md#s19a-retagged-deployment)
supply retrospective local labels and click times at revision aab40e2.
[Jacobs et al. (S06)](../../SOURCES.md#s06-depth-and-posture) supply v2
pressure and posture (CC BY 4.0). Only derived scores and locators are
reported. Separate S19A data terms are unclear.

One primary view per date, all excerpts and [overlapping S01 annotations](../../SOURCES.md#which-recordings-overlap)
kept together. Alternate tags 106b, 114a, 119a, 078b/c, 090a and 100a
supplied credit checks only. No partial dates. The [T-688 calendar](../../experiments/incoming/plan.md)
omits 091 and 133 for clock or credit concerns. Each date was predicted
from development excluding that date and matching wearer IDs (078a/085a/090b,
119b/097a). ID 9999 on 103a is unknown. All recordings were previously
studied. The later panel provides no new field replication.

Use local TsTo seconds, floor each sample at 10 Hz (134a 12.5 Hz).
[W02](../../experiments/dive.py) release flags truncate development
records 30 s early. Later tags lack those flags here. A finite trace and
a wearer label cannot certify attachment throughout. Local role 1 with
Focal 1 supplies the reference, other roles with Focal 0 the incoming
openings. No direct peak, echo, masking, clipping, travel time to the ear
or perception can be verified from these tables.

| Sequential accounting on primary tags | Development | Later |
| --- | ---: | ---: |
| All series / REC | 2423 / 99 | 438 / 31 |
| Declared clicks / reconstructed marks | 13938 / 13923 | 2373 / 2373 |
| Wearer series / incoming candidates | 848 / 1575 | 141 / 297 |
| No latest wearer start 1–30 s earlier in same REC | 955 | 201 |
| Incoming prefix / competing marks | 4 / 318 | 6 / 39 |
| Reference prefix / competing marks | 2 / 149 | 1 / 20 |
| Outside buffered sensor history | 7 | 0 |
| Reference reuse or spacing under four seconds | 65 | 14 |
| Disputed reference / missing follow-up after scheduling | 0 / 0 | 0 / 0 |
| Scored | 75 | 16 |

Removing later marks changed no decision given the labels. No scored
history contained a disputed wearer start. Reconstructing every positive
gap gave count discrepancies on lines 396, 1637, 1802 and 3608. The two
scored pairs affected were 396/397 (54 declared clicks but 39 positive
gaps for the reference) and 3607/3608 (an extra 6.95 s beyond the declared
four gaps). Removing both from evaluation without refitting left saving
at −.008159. On 40/75 and 8/16 openings the series extended past issue.
On 60/75 and 12/16 another start was marked by the end of follow-up.
Missing marks cannot establish silence.

**Next test.** Use new pairs with independent source positions, verified
attachment, direct arrivals and simultaneous movement on both whales.
Compare matched episodes with stable prior tilt and different mismatches
before testing whether the movement starts after the sound.
