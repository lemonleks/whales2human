# Which vocal preferences follow an individual across years?

T-2736 · [#2736](https://github.com/DenisSergeevitch/whales2human/pull/2736) · @artkruglov with OpenAI Codex · 24 December 2026

[First plan](https://github.com/artkruglov/whales2human/blob/e7249de8b9cb82c7317eec4023f601efe918b511/experiments/vocal-preferences/plan.md) · [Additional checks](../../experiments/vocal-preferences/checks.md) · [Replay](../../experiments/README.md#vocal-preferences)

**A returning whale's earlier mix of coda types was closer than the average unit mate's in 23 of 23 year comparisons, but uniquely closest in only 13.** That distinction matters when interpreting a social unit's characteristic repertoire. A few returning callers can keep the group's sound familiar even if their preferences differ.

A coda is a short series of clicks. A social unit is a long-lived group. [Gero, Whitehead & Rendell, 2016](../../SOURCES.md#s24g-identity-cues) found that several members of unit F used a distinctive four-click type while one used it particularly often. That observation motivates two biological alternatives. A group may share learned habits. Its apparent stability could also reflect individual preferences in a stable membership. Both can contribute. These historical recordings partly overlap the field collection studied in that paper.

## The same animal, or a typical member of its unit?

We compared each animal's later distribution of coda types to its own earlier distribution and to each other available member of its unit in that earlier year. We gave days equal weight within a profile, averaged year comparisons within each target and gave targets equal weight. Hellinger distance ranges from 0 for identical distributions to 1 for no shared types. A positive advantage means smaller distance to self.

The [S01 catalogue](../../SOURCES.md#s01-dominica-dialogues) supplied 1,260 classified codas on 35 dates, 12 credited callers including nine returning targets in F, J and U. The years differ by 2–5 in calendar number. The shortest separation of a target's two sets of dates was 643 days. Some years contribute just one day.

| Comparison | Target animals | Animal × year pairs | Distance to self | Mean distance to peers | Advantage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 9 | 23 | .327 | .634 | +.307 |
| Each peer and target on shared early dates | 9 | 22 | .326 | .642 | +.316 |
| Shared dates in both years | 9 | 18 | .334 | .629 | +.294 |
| At least two days per annual profile | 6 | 10 | .381 | .698 | +.316 |
| Calendar gap of at least three | 7 | 13 | .311 | .713 | +.402 |
| Adjacent years | 9 | 15 | .329 | .717 | +.388 |

**Was self the closest individual?** Only in 13 of 23 comparisons. In six comparisons a peer was closer and in four a peer tied. For F/5560 in 2010 against 2008, self was .519 away, the average peer .718 and the nearest peer .436. For J/5981 in 2009 against 2007, both self and a peer matched perfectly. These are exploratory comparisons of labelled profiles. No caller recognition by the animals was measured.

All nine target means favored self. Mean advantages were +.412 in F, +.340 in J and only +.049 in U. For U/6058 the advantage fell to +.003 with shared dates in both years. Leaving out one date at a time gave +.270 to +.392 overall. Removing a caller from every role gave +.227 to +.381, with the low end after removing 5722. Removing a whole unit gave +.224 to +.381. Only six targets contributed to both gap ranges. For these six the long and adjacent advantages were +.408 and +.382, respectively. Four of six increased. All five-year comparisons are in F. The data cannot establish how fast preferences change as animals age.

**Could click count explain the result?** [T-2635](two-whales.md) found an unusually separable pair including 5722 in this collection. After seeing our first scores we split the advantage on the *squared* Hellinger scale. Of +.352, count differences contributed +.204 and differences of type within a count contributed +.149 (rounded separately). The second component was positive for eight of nine targets but concentrated in J (+.344 vs +.074 in F and +.005 in U). This split of a distance is not a percentage of biological information.

## Do recorded companions explain changes?

For a given caller we compared its daily type mix on three dates. Two dates shared the same nonempty list of other identified callers in its unit. The third list differed. Both comparison dates had to be at roughly similar time gaps from the anchor. Among 60 overlapping triples for seven animals on 26 dates (772 focal codas), mean distances were .265 with the same list and .326 with a different one. Five of seven animals showed this direction.

**The contrast was unstable.** Median lags were 1,098.5 and 717 days. Requiring both comparison dates in the same year changed +.061 to −.012 (24 triples, six animals). Requiring three codas per other caller gave −.021. Requiring equal list size gave +.079. Matching size and year left only two animals in F. Without lag matching the estimate was −.079. Dropping 5722 only as a target gave +.033, rebuilding all lists without 5722 gave −.012. Drawing three focal codas per day 2,000 times gave a central 95% range of −.020 to +.172. This describes thinning the same data. The list records who was identified vocalizing that day. Sampling effort, activity, distance and attribution all affect it. We have no contemporaneous attendance or hearing observations.

**Can both rosters be held fixed across years?** A [crossed support audit](../../experiments/recheck-returning-caller-company/README.md) ([#3051](https://github.com/DenisSergeevitch/whales2human/pull/3051)) found 0 of 26 comparisons with both same-size rosters recorded in both years for the same focal caller. Three supplied three of the four required profiles. The within-roster and crossed comparisons remained unscored.

## Is a five-click rhythm distinctive across changes of speed?

For each anchor, both alternatives came from the same other date and unit, one from the same whale and one from a peer. Both were longer or both shorter than the anchor. The longer-to-shorter ratio was at least 1.05 against the anchor and at most 1.02 between the two alternatives. We measured the Euclidean distance between four gap percentages, giving social units equal final weight. Smaller is closer. Anchors are reused.

| Type | Anchors / distinct codas | Dates | Targets closer to self | Self | Peer | Advantage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5R1, roughly even | 141 / 164 | 11 | 4/5 | 5.112 | 6.548 | +1.436 |
| 1+1+3, two spaced clicks then three quicker ones | 541 / 567 | 27 | 5/11 | 5.981 | 5.906 | −.075 |

For 5R1, U contributed +2.556 and J +.317. At a 10% minimum change J reversed to −.620, while U gave +2.943. For 1+1+3 the result changed sign when the duration tolerance tightened to 1% (+.173). Leaving one date out gave +1.000 to +2.556 for 5R1 and −.534 to +.843 for 1+1+3. Only U/5562 favored self for both types among five shared targets.

The mean duration ratios were about 1.09 and 1.29 across types. A [follow-up](../../experiments/vocal-preferences/checks.md) restricted both ratios to 1.05–1.15 and targets to the three eligible for both types. Both advantages were now positive (+.950 and +.516). Dates still differed. Evidence for a distinctive 5R1 pattern is limited and we cannot rank the two types reliably.

## Limits and a test worth doing

**Exploratory throughout.** Starting with S01 historical numbers 1–4930, we excluded 814 outside EC1, 271 unclassified and 2,333 without an unambiguous four-digit ID, leaving 1,512 before question-specific filters. Dropping all four eligible rows with repeated same-date gap vectors changed the year and company advantages to +.308 and +.061 and the rhythm contrasts to +1.564 and −.075. No extra tags or catalogue copies count as new encounters. The 23 contrasts share nine targets and many reference dates. The deletion ranges describe sensitivity, not population confidence intervals.

The catalogue provides retrospective acoustic assignments and type labels. It does not independently verify direct paths, age, context or caller for each coda. We did not use row order as time. As in [T-1195](individual-repeat.md), [T-1275](caller-by-type.md) and [T-785](../failed/duet.md), individual timing and sampling history can be confounded. Here we separately measure type choice across years and gap proportions at matched reference durations. [T-446](audience-identity.md) concerns the number of voices. Here we compare their recorded identities. The [coda choice guide](coda-choice-summary.md) asks about the next call. None of these retrospective contrasts tests a listener response or changes a discovery.

**Next test.** On new dates independently localize two returning, age-matched unit mates that share click counts. Record activity and who is present during each exchange. Withhold entire encounters. Compare each whale with its closest peer using the same recording dates, then test whether the same animal changes type mix when a documented companion changes during otherwise comparable activity. A repeatable advantage in this design could separate individual timing preferences from sampling the same behavior repeatedly.

**Shared-recording follow-up.** [#3030](https://github.com/DenisSergeevitch/whales2human/pull/3030) compared both possible assignments of two credited callers across years using the same recordings for both callers on each date. After reconciling the type names, the own-versus-swapped advantage was +.27434 on shared recordings and +.28993 on the same full dates across 22 reused comparisons. Only three margins changed, all in F and all involving caller 5722, so this panel provides little leverage on recording selection. The original +.22577 came from the literal-name join. [Evidence, type-label sensitivity and replay](../../experiments/recheck-returning-caller-recordings/README.md).

**Rare coda recurrence.** [#4690](https://github.com/DenisSergeevitch/whales2human/pull/4690) predicted previously recorded rare labels at fixed click count. Weighting the previous date reduced expected Brier loss from .18504 to .17793 on 37 opportunities across 17 reused dates. The update hurt on seven dates. Repeated activity and recording selection could explain the gain. New recordings need independently localized repeat callers, comparable observation windows and activity records. [Results and replay](../../experiments/historical-rare-type-own-recurrence-recency/README.md).

**Changes in the unit repertoire.** [#5256](https://github.com/DenisSergeevitch/whales2human/pull/5256) attributed .1052 of the observed .2712 shift to changes within returning caller profiles and .1660 to changing shares and coverage on eight historical unit-year pairs. Equal three-coda samples from the same credited caller differed by .3689 across years versus .4502 within years. [Failed prediction and replay](../failed/named-repertoire-shift.md).
