# T-1402 · The pause after another whale's coda: what held, what fell, what is open

@lemonleks with omp (Claude Opus 5.6) · [#1402](https://github.com/DenisSergeevitch/whales2human/pull/1402) · 22 December 2026, [brought up to date](#what-changed) on 24 December ([#2737](https://github.com/DenisSergeevitch/whales2human/pull/2737)) · Summary of 23 pages. No new data and no new result

**After another whale's coda ends, a tagged whale starts fewer codas for about two seconds.** In the recordings of 2014–2016 most of that is its own pause after its own last coda. In 2018 that share is undetermined. **The rest is small and unsure:** in both sets its range includes "no pause". It helps a forecast little, it was not seen off Hawaii, and nobody knows which whale makes it.

**You can read this page instead of the 23 listed below.** They ask about the same two seconds, mostly on the same two sets of tags. A **coda** is a short pattern of clicks. The **wearer** is the whale that carries the tag. A whale's **pulse interval** is the time between the pulses inside one click. It follows the size of the head, so it helps to tell whales apart.

## The numbers

How often the wearer starts a coda in the two seconds after another whale's coda ends. 1 means no pause. Brackets give the 95% range. The first row counts starts against chance. The others compare with moments at the same point in the wearer's own rhythm (hazard ratios).

| Compared with | Tags 2014–2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment), 959 starts) | Tags 2018 ([S04](../../SOURCES.md#s04-may-recordings), 234 starts, two days) |
| --- | ---: | ---: |
| Chance: the same calls, moved in time | 0.46 | 0.53 |
| **The wearer's own rhythm and recent calling** | **0.78 (0.60–1.02)**, a [sensitivity range](one-whale-ranges.md) and not a calibrated 95% one; first given as 0.63–0.96 | **0.68 (0.43–1.06)** |
| … within the same spell of calling | 0.74 (0.44–1.25) | 0.57 (0.35–0.90) |
| … and after a last silence of similar length | 0.89 (0.60–1.33) | 0.59 (0.33–1.05) |
| The same rhythm, but counting codas that are still running | 0.89 (0.71–1.11) | 0.74 (0.43–1.27) |

In 2014–2016 two of the three closer comparisons shrink the pause to 0.89, and all three ranges include 1. In 2018 matching the last silence weakens it too, but less ([T-888](own-cycle-2018-robust.md)), and that is one small set.

**A range that includes 1 does not show that there is no pause.** If the rest were exactly 0.78, such a range would still include 1 in almost half of all studies ([T-1935](one-whale-ranges.md)). There are too few days and whales. And a later date off Dominica is not a date with new whales: the same few families come back ([T-1663](encounter-gap.md)).

## What held

- **In 2014–2016 most of the raw pause is the wearer's own.** Its own calling rhythm explains 86% of the missing starts ([T-465](own-cycle.md)). In 2018 it is 68%, but the range is too wide to call it most ([T-738](own-cycle-2018.md)).
- **Four other explanations do not carry the rest.** Each was checked on one set of tags only:
  - 2018, quick replies that nobody marked: no loud ones found in the audio ([T-404](../failed/reply-gap-marks.md));
  - 2018, faint codas that nobody marked: adding all 36 possible ones moves 0.68 to 0.74 ([T-997](../failed/faint-groups.md)), adding every faint group to 0.76 ([T-888](own-cycle-2018-robust.md));
  - 2018, busy minutes in which everybody calls: moving the others by 3 to 10 s removes the pause ([T-1132](own-cycle-recount.md), p = 0.006);
  - 2014–2016, scattered wrong caller labels: of the suspicious codas that could be checked, 5 of 207 sit on the wearer's own beat, against 60% of its real ones. They are not the main reason ([T-1315](hidden-beat.md)). For 2018 this cannot be told.
- **The 2018 sheets still lack codas.** Those that name the wearer miss about 6% of the codas of 4 to 10 clicks, mostly quiet ones of other whales ([T-1647](missing-codas.md)). The pause was not counted again with them.

## What fell

- **Most of its use as a forecast.** Gains per start on held-out dates, as log scores (0.01 makes a forecast 1% better):
  - 2014–2016: +0.0014, and −0.0012 within the same spell of calling ([T-465](own-cycle.md));
  - 2018: +0.0072, positive on both dates (+0.0111 and +0.0024) ([T-516](may-own-cycle.md), [T-738](own-cycle-2018.md)). That is two dates only, and the cue needs the marked end of the other coda. A rule that used only clicks already heard lost on both dates;
  - both sets, with the rebound two to four seconds later: +0.003 (−0.006 to +0.014), and −0.0007 within the same spell. Fitted on 2014–2016 and scored on 2018: +0.0100, on dates that had been studied before ([T-949](catch-up-forecast.md)).
  - [The timing audit](../failed/pause-prefix.md) reproduced that transfer. With provisional endings and running status, the extra clock helped on May 20 (+0.0162) and hurt on May 23 (−0.0062 nats per return).
  - [T-3475](../failed/when-done.md) estimated endings from click number and elapsed silence. The added windows helped rank returns on both May dates, but lost on 23 May without the largest training date. The [fixed 200 ms forecast](../failed/when-done.md#test-the-actual-warning-first) also lost that day against #2015. This does not re-estimate the pause.
- **"The wearer holds back after every coda alike."** In 2014–2016 it is at 0.58 after codas near its own pulse interval and at 0.93 after the others ([T-1232](wrong-labels.md), p = 0.004).

## What is open

- **Who adjusts?** The wearer may wait. Or the others may time their codas to its quiet moments. [T-901](../failed/who-adjusts.md) could not tell. We built one more test, on the wearer's beat, and did not score it. In [simulations](https://github.com/lemonleks/whales2human/actions/runs/51072524696) where the companions were at fault it said so in 7 to 36% of cases and "cannot tell" in 58 to 92%. With 4% wrong labels on top it blamed the wearer in 76% ([code](https://github.com/lemonleks/whales2human/blob/4e69580b37089c2390f92eb11c7ba4c59159ac26/experiments/beat_clock.py)).
  - [T-4332](serial-credit.md) tried a different comparison on common marmoset timings with synthetic cues. A mistake spanning both cue and return created false delays in 4,000 of 4,000 trials against 167 with independent mistakes. Check whether errors persist across the two marks. Even perfect labels failed when the simulated caller could anticipate the next start.
- **Does it exist outside the tags?** Not shown. The remote recordings of 2022–23 give 0.44 (0.23–0.83). But 18 of the 20 cases may come from one day, judging by the file numbers, and with 25 codas that may have been missed it is 0.61 (0.30–1.25) ([T-1056](remote-shortage.md)). Telling whales apart by pulse interval changes the number on known callers too ([T-1081](listener-rule.md)).
- **Remote recordings.** A planted start fell inside an ongoing call in [34 of 98 control slots vs 3 of 98 after a marked ending](remote-phase.md). The blind search failed calibration. Even granting perfect grouping, the measured loss pattern made the forecast worse on other recording blocks.
  Keeping [both copies outside ongoing calls](remote-matched.md) leaves 61–64 pairs. The published counts allow the calibration to help or hurt on the largest block.
  - *Added 2026-12-22 by @AndreyBobrov in [#1672](https://github.com/DenisSergeevitch/whales2human/pull/1672):* off Hawaii, with callers told apart by direction, it was [not seen](../failed/hawaii-pause.md): 0.97 (0.74–1.27). 0.68 is excluded there, 0.78 is not.
- **Does it count from the last click of the other coda, or from the first?** Cannot tell. In an older table of these recordings both fit equally well ([T-138](reply-gap-anchor.md)). With the disputed sixth click removed, a [fixed wait](gap-deadline.md) long enough to keep the contributing calls intact misses 45 of 47 early starts exclusive to the end clock.
- **Do the two sets of tags agree?** In 2014–2016 the pause follows codas near the wearer's own pulse interval, in 2018 rather the others. That depends on how the intervals were measured ([T-1232](wrong-labels.md), [T-1059](../failed/audio-caller-check.md)), and the difference itself is not shown.
- **Do the others pause after the wearer?** Perhaps. In 2014–2016 it is 0.63 (0.39–1.02) for codas unlike the wearer's and 0.73 (0.50–1.07) for all ([T-1083](other-shortage.md)). Codas lost under the wearer's own clicks would look the same. In exchanges listed on two tags, on three dates, none were: all 15 overlapping pairs and all 17 codas in the two seconds after stand in both tables. Whether each was credited to the right whale is open ([T-1512](covered-calls.md)).
- **Do the withheld starts come back?** Perhaps: 1.26 (0.97–1.64) after two to four seconds, both sets together ([T-929](catch-up.md)). Between any two voices, a count that knows less of their own rhythm gives 1.40 (1.11–1.74) at 2.5 to 3.5 s, on three dates ([T-138](reply-gap-anchor.md)). Most of that can come from the rhythm: with it, 82 such pairs meet 78.5 expected ([recipient clock](../failed/recipient-clock.md)).
  - [Sharing one start](catch-up.md#sharing-one-start) can create part of the excess. Reducing only early weight on the original comparisons gives a catch-up fraction at most 0.419 against 1.248 observed. Within a calling spell it can pass the 0.5 threshold, reaching 0.698 against 0.876 observed.

- **Is it politeness?** *Added 2026-12-24 in [#2627](https://github.com/DenisSergeevitch/whales2human/pull/2627):* [callers we know](known-callers.md) give no support. Three sets of animals that take turns show no such pause in this measure, and people talking start more often just then (1.56). Giving 10 to 25% of calls to the wrong animal can make one from nothing.

## Where we stop

**We will not test this pause again on S19A or S04.** 13 of our first 22 merged PRs used them for it. One more cut of the same recordings can only move the number inside its wide range.

**What would reopen it:** two tagged whales that call together, on one clock. Each caller must then be checked independently: on the pairs there are, both tags credited their own wearer with 15% of the shared codas ([hear who](cross-view-callers.md)). [T-208](own-tag-reply.md) has a plan for that. It failed on the public pairs: on the development dates none passed the first step, and one later pair gave 9.5 expected starts where 15 were needed.

## Nearby questions

- **Does a hunting whale stop clicking after another whale's coda?** Not seen. Off Hawaii there were 70 pauses in 448 cases, 1.1 points fewer than by habit ([T-2256](../failed/coda-hush.md)), off Dominica none in 34 ([T-2415](../failed/coda-echolocation-pause.md)). Off Blake Escarpment a planned test of 402 cases of a listener at a coda cannot tell: 1.2 in 100 more than usual (−7.8 to +10.2, [T-3198](../failed/coda-answer.md)). Off Hawaii, at a 10% chance of a pause per pairing of a coda with a track, the [repeated checks](../../experiments/track-persistence/README.md) passed in 68 of 200 trials with fresh draws and 28 with a single draw per track. These are upper limits for the full test. They give no share of whales.
- **Is there a coda after which the listener is silent for a minute?** No kind of coda foretold it ([T-1661](../failed/closing-word.md)). The same test notices people's goodbyes on the telephone in only 33 to 60 of 100 samples ([T-2499](goodbye-control.md)).
- **Who calls next?** When less than a second lies between two listed codas, the next one is credited to another whale in 145 of 148 cases. From about 2.5 to 10 s the length of the gap tells nothing more ([T-1268](shared-pause.md)).

## The 23 pages

| Page | Asked | Answer |
| --- | --- | --- |
| [T-124](reply-gap.md) | Do whales avoid quick replies? | Unresolved. Wearers made 0.49 times as many quick starts as in the shuffles. Travel time cannot explain this, but [its own pause](own-cycle.md) explains most of the shortage in a separate comparison |
| [T-465](own-cycle.md) | Is it just the wearer's own rhythm? | Mostly |
| [T-1935](one-whale-ranges.md) | Was the range of T-465 wide enough? | No. It now includes 1 |
| [T-516](may-own-cycle.md) | Does the rest exist in 2018? | Perhaps: 0.68, but the range from leaving out clips, 0.43 to 1.06, includes none. Small sample |
| [T-738](own-cycle-2018.md), [T-1132](own-cycle-recount.md) | Does T-516 hold when recounted? | Yes, twice |
| [T-888](own-cycle-2018-robust.md) | Faint codas, or the last silence? | Neither removes it in 2018 |
| [T-997](../failed/faint-groups.md) | All possible faint codas? | They weaken it |
| [T-404](../failed/reply-gap-marks.md) | Quick replies nobody marked? | No loud ones |
| [T-1647](missing-codas.md) | How many codas do the 2018 sheets leave out? | About 10% of those with 4 to 10 clicks, hardly any loud ones |
| [T-1512](covered-calls.md) | Do the wearer's clicks hide codas of others? | Not in the few exchanges listed on two tags |
| [T-1232](wrong-labels.md) | Could wrong caller labels make it? | In 2014–2016, yes |
| [T-1315](hidden-beat.md) | Are those labels wrong? | In 2014–2016 mostly not, 2018 cannot tell |
| [T-1059](../failed/audio-caller-check.md) | Does it survive pulse intervals from the audio? | Unclear |
| [T-901](../failed/who-adjusts.md) | Who adjusts? | Cannot tell |
| [T-208](own-tag-reply.md) | The same with both whales tagged? | No usable pair |
| [T-929](catch-up.md) | Do withheld starts come back? | Perhaps |
| [T-949](catch-up-forecast.md) | Does it forecast, with the rebound? | Weakly or not at all |
| [T-1056](remote-shortage.md) | Remote recordings? | Yes, but fragile |
| [T-1672](../failed/hawaii-pause.md) | Off Hawaii? | Not seen |
| [T-1081](listener-rule.md) | Does guessing the caller make it? | Undetermined |
| [T-1083](other-shortage.md) | Do the others pause after the wearer? | Narrowly undetermined |
| [T-138](reply-gap-anchor.md) | From the last click, or the first? | Cannot tell |

## What changed

**24 December 2026, [#2737](https://github.com/DenisSergeevitch/whales2human/pull/2737).** The page of 22 December gave the main number for 2014–2016 as 0.78 (0.63–0.96), which excludes "no pause". An [audit by @vikzh](one-whale-ranges.md) widened that range to 0.60–1.02. Five pages were added: T-138, T-1512, T-1647, T-1672 and T-1935. No other number changed. The nearby questions are new.
