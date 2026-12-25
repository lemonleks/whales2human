# Plan: how large an effect of one whale's call on another's next move can still be hiding?

2026-12-24 · @NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [program](limit.py) · [counts](structure.txt) · [trial on made-up answers](made-up.txt) · [the same with more dates](more.txt)

**Exploratory. Every recording was used before.** The real calls have not been set beside the acts by this program when this plan is pushed.

## Question

After a coda (a short group of clicks used as a call) of one sperm whale, how many times as often as usual may another whale go down, come up, turn sharply or swim harder, given the recordings we have? The answer is an **upper limit** for each act, not a yes or no.

## Closest results

- [T-970](../listener-power.md) tried to read such limits from the pages of failed tests. After review it says: "this audit bounds no listener effect". Pages choose different windows and share dates. We go back to the tables.
- [T-1816](../../theories/failed/heard-codas-next-move.md) joined ten cues and four outcomes in one score on 13 dates: not shown. It gives no limit for a single act, and none for leaving the surface.
- [T-1667](../../theories/current/listener-map.md) limits the change of depth of a deep whale to about 10 m on six dates and calls leaving and turning up "mostly untestable".
- [T-1331](../listener-days/README.md) counts the days a test needs. [T-2406](../../theories/current/meerkat-control.md) shows that 21 cases miss a link of 1.5 times.

**Shared encounters:** all 14 dates here are in those studies. **What is new:** one measure in natural words for every act, one interval for it, and limits whose honesty is tried on planted answers first. What would separate the explanations: an answer raises the rate only in the short time after a call. A shared mood raises or lowers it before the call and through the whole calling spell too.

**What we already know of the outcome.** [T-128](../../theories/failed/voice-quorum.md) saw no dive in the two minutes after 21 moments with two or more voices. [T-1577](../../theories/current/next-move.md) saw 1 of 61 deep dives within a minute after any coda, the whale's own included. So we expect a ratio below 1 for going down. For turning and effort earlier tests found no rise.

## Data

- **Calls:** [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al., table of codas on tags off Dominica 2014–2016, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. No licence stated, link only.
- **Movement:** [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., version 2, CC BY 4.0, the `prh` files of the same tags, hashes in [inputs.sha256](../inputs.sha256). Read with [tools/s06.py](../../tools/s06.md), all repairs on, accelerometer blamed. The record starts at `on_whale_s` of [deployments.csv](../behaviour-labels/deployments.csv) and ends where s06.py ends it.
- **Which recordings.** Every open recording in which a coda known to come from another whale and the depth, direction and effort of the listener are on one clock. We found this only in S19A with S06. Left out:

| Recording | Why |
| --- | --- |
| sw16_133b, 157 codas | the table does not say which calls are the wearer's own |
| sw14_114a | no coda of another whale listed. It stays in the program and adds nothing |
| Four S06 tags (061a, 061c, 090c, 115a) | S19A has no table of codas for them |
| Dominica 2018 ([S04](../../SOURCES.md)) | depth is open only at the moments of clicks |
| Norway, Azores, Gulf of Mexico, Gulf of California tags | no table of other whales' codas |
| Remote recorders, towed arrays | no movement of the listener |

- **Caller.** A call is a coda that the table gives to a whale other than the wearer (`Focal` = 0). For most, which whale called is **not known**, only that it was not the listener. For some the caller wears a tag itself: the same coda (4 or more clicks, all gaps within 2 ms) is the wearer's own on the other tag of that date. These are reported apart.
- **A whale that wears the tag heard or could hear the call**, because its own tag recorded it. If a companion's tag has a coda of its wearer that this tag's table lacks, the seconds after it are left out of the comparison. The clock between two tags is the median difference of the five nearest shared codas (at least 4 shared, within 15 s of the median of all).

## The one measure

For each act: **how many times as often does it start in the seconds after a call as in like moments of the same whale on the same day without a call?** "After a call" means from the end of the coda to W seconds later. Windows of several calls are joined, so no second counts twice. All series have one value a second.

| Act | W | At risk | The act starts at |
| --- | ---: | --- | --- |
| goes down | 120 s | depth 10 m or less, and less than 1 m deeper than 10 s ago | the last such second before the whale leaves the top 10 m and reaches 50 m |
| comes up | 120 s | depth 100 m or more, and risen by less than 30 m in the last 60 s | the last second at 100 m or deeper that is followed by less than 30 m of rise in 60 s, before it reaches 10 m |
| turns sharply | 30 s | any depth, no such turn begun in the 10 s before | the direction of the body differs from that 10 s later by more than in 95% of this whale's seconds in this depth band |
| swims harder | 30 s | any depth, no such moment in the 10 s before | the mean effort of the next 10 s is above 95% of this whale's in this depth band. Effort is the sum over three axes of the distance of acceleration from its mean over 10 s |

**Like moments** share the whale and all of these:

- *goes down*: depth to 2 m or 2 to 10 m, and less than 5, 5 to 15 or more than 15 minutes since it was last at 50 m;
- *comes up*: 100 to 400 m or deeper, still sinking (30 m in the last minute) or not, and less than 10, 10 to 25, 25 to 40 or more than 40 minutes since the top 10 m;
- *turns*, *swims harder*: depth band (limits 2, 10, 100, 400 m) and change of depth in the last 10 s (limits −10, −3, 3, 10 m).

A kind of moment without any second after a call, or without any other second, gives no information and drops out.

**Two comparisons.** *Day*: all like moments of the day. *Spell*: only like moments within 5 W before or after some call. The second answers the main rival, a shared mood of a calling group that makes acts rarer or more frequent for minutes.

**Estimate and interval.** In each kind of moment the acts are divided between "after a call" and "other" in proportion to seconds, with the first multiplied by the ratio. The estimate is the ratio that gives the number seen. The 95% limits are exact (2.5% on each side, normal approximation when more than 300 acts and more than 30 seen after calls). With 10 or more acts seen and 5 or more dates we also leave out each **date** in turn, take the jackknife interval of the logarithm with Student's t, and keep the wider limit on each side. The date is the unit, since pairs of one date share the day.

## Decision

The **upper limit of an act is the larger of the two** from *day* and *spell*.

| Upper limit | Words |
| --- | --- |
| below 2 | a doubling after the average listed call is excluded |
| 2 to 5 | a common strong response, five times as often, is excluded. A doubling is not |
| 5 or more, or fewer than 5 dates with an expected act | the recordings cannot tell |

A rise is called shown only if both lower limits are above 1, and then only as a lead on used dates.

**Why 2 and 5.** Animals known to be moved by sounds:

| Animals and sound | After the sound | Without it | Times as often |
| --- | ---: | ---: | ---: |
| Elephant families leave after sounds of angry bees, within 80 s ([King et al. 2007](https://doi.org/10.1016/j.cub.2007.07.038), playback) | 16 of 17 | 4 of 15 | 3.5 in shares, 9 as a rate |
| Baboons flee from played predator sounds ([2026 study](https://pubmed.ncbi.nlm.nih.gov/42831488), abstract read) | 18% | 10% | 1.8 |
| Meerkats leave a patch after move calls of others ([T-2406](../../theories/current/meerkat-control.md), not a playback) | 50 of 442 | 33.6 expected | 1.5 |

So 5 stands for an alarm that nearly all obey, 2 for an ordinary answer.

## What was looked at before this plan

Only counts of each side alone, by `limit.py structure` ([output](structure.txt)): 22 tags, 14 dates, calls, minutes after calls, and the number of acts per whale. The expected number follows from these. Whether acts followed calls was not computed.

| Act | Minutes after calls | Minutes like them, *day* / *spell* | Acts expected after calls, *day* / *spell* | Dates with an expected act, *day* / *spell* | Largest date, share of the expected |
| --- | ---: | ---: | ---: | ---: | ---: |
| goes down | 135 | 1,077 / 365 | 6.0 / 6.1 | 8 / 8 | 2 March 2015, 36% |
| comes up | 123 | 471 / 92 | 1.9 / 0 | 1 / 0 | 2 March 2015, all |
| turns sharply | 169 | 2,473 / 305 | 88.6 / 118.4 | 14 / 14 | 2 March 2015, 29% |
| swims harder | 176 | 2,618 / 323 | 63.6 / 97.9 | 14 / 14 | 2 March 2015, 26% |

Two things show already. **"Comes up" will end as "cannot tell"**, whatever is seen, because fewer than five dates have an expected act. And for turning and effort more acts are expected from the *spell* than from the *day*. "Expected" uses all acts, those after calls too, so this hints that these acts are more frequent around calls than over the day. It does not say on which side of a call.

**Share of the data that meets the question.** Whales were within W of a listed call for only a few percent of their time. No call is listed while a listener is deeper than 400 m ([T-1653](../listing-share/README.md)), which is where most dives end. This is why *comes up* rests on almost nothing.

## Trial on made-up answers

Each bout of calls (gaps up to 120 s) is moved to a random second of the same whale in the same depth band (limits 2, 10, 100, 400 m), at least 10 minutes away. Movements stay real, so each whale keeps its rhythm and nobody can answer. Then answers of known size are planted by adding acts in the windows. 200 tries each. This used real movement with calls at false times, not the real pairs.

| Planted | goes down | comes up | turns sharply | swims harder |
| --- | ---: | ---: | ---: | ---: |
| nobody answers: middle upper limit | 2.4 | 58 | 1.5 | 1.6 |
| nobody answers: upper limit below 2 / below 5 | 30% / 90% | 0% / 3% | 94% / 100% | 81% / 100% |
| nobody answers: "a rise is shown" | 0% | 0% | 0% | 0% |
| twice as often: "a rise is shown" | 9% | 0% | 96% | 80% |
| five times as often: "a rise is shown" | 94% | 11% | 100% | 100% |
| **upper limit below the truth**, by planted size 1, 2, 3, 5 | 2, 0, 0, 0% | 0% | 4, 1, 1, 0% | 2, 2, 2, 1% |
| the same, three times on half of the dates | 0% | 0% | 0% | 0% |
| the same, three times with calls near the surface unlisted | 2% | 0% | 2% | 2% |
| the same, nobody answers but acts are 3 times rarer around calls | 0% | 0% | 2% | 5% |
| "a rise is shown" when acts are 3 times as frequent around calls and nobody answers | 0% | 0% | 0% | 0% |

So the larger of the two limits fails in at most 5% of tries, also with both artefacts. **Alone, *day* fails**: with a rarer mood around calls its limit lies below the truth in 95% of tries for turning. *Spell* alone is close to right but wider.

**What the first versions got wrong, on made-up answers only.** With depth bands that ended at 100 m, and coarser classes of sinking, the limit for turning lay below the truth in 30% of tries. With a spell of 15 minutes a rarer mood fooled it in 85%. Both were changed before this plan.

**The artefacts.** (1) Calls near the surface left out of the table (listed: 35% down to 2 m, 91% to 200 m, 82% to 400 m). (2) Nobody answers, but acts are 3 times as frequent, or 3 times rarer, for 10 minutes around calls.

**More days like these**, nobody answers, 100 tries:

| Dates | goes down: middle limit, below 2 | comes up: middle limit, below 5 |
| ---: | ---: | ---: |
| 14, as here | 2.35, 30% | 41, 4% |
| 28 | 1.76, 63% | 12.7, 14% |
| 56 | 1.46, 89% | 5.3, 48% |
| 112 | 1.17, 100% | 2.9, 86% |

## Also reported, without a say in the verdict

Acts in the W seconds **before** a call (the mirror in time). After leaving the surface more calls are listed, so for *goes down* this mirror is spoiled and will look high. Windows of 300 s and 10 s. Calls whose caller wears a tag, and among them those whose caller did not start the same act within W. Every date, and the ratio without it.

## Not scored

- **Stops hunting.** Dominica tables of clicks exist, but codas are hardly listed while the listener hunts. [T-2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) (open) has a limit off Hawaii.
- **Closes in.** No open recording gives the distance between a caller and a tagged listener second by second.

## What this cannot show

- The limit is for the **average listed coda** of any kind. An answer to a rare kind, or by few listeners, is diluted: ten times as often after one call in ten is about twice on average.
- It says nothing about calls that the table lacks, whales deeper than 400 m, males, or other seas.
- A low ratio may be a mood and is not proof that calls hold whales back.
- Nothing here can show a cause.

## Notes added after the score, 24 December 2026

Nothing above was changed. Found by a second agent's review ([page](../../theories/current/largest-hidden-effect.md#corrections)).

- **A closer result was missing from "Closest results".** [T-1606](../../theories/failed/silence-before-leaving.md): no whale left within a minute of another whale's coda (0 of 18 rests, 4.4 by chance), and the quiet began one to five minutes before leaving. [T-1577](../../theories/current/next-move.md) and [T-128](../../theories/failed/voice-quorum.md) had asked it before that.
- **Caller known by a tag.** `limit.py` does not follow the rule under "Caller". It takes any coda of another whale within 3 s of the caller's coda and does not compare the gaps: 223 codas. By the rule it is 160. Both counts are on the page.
- **"No call is listed while a listener is deeper than 400 m"** is not exact. One of the 2,319 codas is.
- **How turns and effort are counted, step by step.** @siriusfreak [could not rebuild](https://github.com/DenisSergeevitch/whales2human/pull/2642#issuecomment-8037652055) 150 / 88.6 and 135 / 63.6 from the words above, which leave several steps open. These are the steps of `limit.py`. [from_note.py](from_note.py) is written from this list and gives both pairs of numbers ([output](from_note.txt)).
  1. **Seconds.** Second *s* holds all samples *i* with floor(*i* / fs) = *s*. The last, incomplete second is dropped.
  2. **Direction.** Pitch and heading, with missing values set to 0. For each sample the vector (cos pitch · cos heading, cos pitch · sin heading, sin pitch), then the mean of each part over the second, then length 1. Roll does not enter. The turn of second *s* is the angle between the directions of *s* and *s* + 10.
  3. **Effort, first at the full sampling rate.** Acceleration `Aw` in g (divided by 9.81 if its median length is above 5), missing values 0. For each sample and axis the distance from the running mean over int(10 fs) // 2 samples to each side, the sample included, cut at the ends of the record. The three distances are added. Then the mean over each second. The effort of second *s* is the mean of the ten seconds *s* to *s* + 9.
  4. **Seconds that count.** From 10 s after the tag was on the whale to 41 s before the end of the record.
  5. **High.** In each depth band (limits 2, 10, 100, 400 m, a limit belongs to the deeper band) with more than 200 such seconds, a second is *high* if its value is above the 95% point of all such seconds of this whale in the band, also those after codas. The 95% point is taken with linear interpolation. Smaller bands have no high second but stay at risk.
  6. **At risk and start.** A second is at risk if none of the ten seconds before it was high. The act starts at a second that is at risk and high. So a run of high seconds counts once, and the ten seconds after its last high second are not at risk. Seconds without a start stay in the count, whatever the depth or movement.
  7. **After a coda.** Its end is the listed start plus the listed duration. The first second after it is floor(end) + 1, and W seconds count from there. Windows are joined. Codas that end before the tag was on the whale, or after the record, are left out.
  8. **Left out of the comparison:** seconds in the W seconds after a coda that a companion's tag lists as its wearer's and this tag's table lacks, unless a listed coda of another whale covers them too.
  9. **Kinds of moment.** Depth band of step 5 and the change of depth *p*(*s*) − *p*(*s* − 10) with limits −10, −3, 3 and 10 m (a limit belongs to the upper class). For each whale and kind with seconds on both sides: expected = all starts × seconds after codas / all seconds. The sum over whales and kinds is the expected number.
