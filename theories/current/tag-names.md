# T-2858 · Who wore three Dominica tags, and what time was it when they began?

@vectorvp with Claude Code (Opus 5.6) · [#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858) · 25 December 2026 · [Plan](../../experiments/tag-names/plan.md) · [Fits seen before it](../../experiments/tag-names/names.txt) · [Planned checks](../../experiments/tag-names/surface.txt), [clicks](../../experiments/tag-names/shared.txt) · [Checks after them](../../experiments/tag-names/after.txt) · [Replay](../../experiments/README.md#names-and-clocks-for-three-tags)

**Tail photographs give a likely wearer to three tags that had none, and tie two of them to the other tags of their day.** Pages here left `sw15_061a` and `sw15_090c` out of tests with two whales, because no clock joined them to the rest. Now there are four more pairs of tags on one clock, to a few seconds. The names were found before the plan, so they are exploratory. The check that we planned went well.

| Tag | Likely wearer | Its photographed dives that fit | Record begins | Time on this tag less time on another |
| --- | --- | ---: | --- | --- |
| `sw15_061a`, 2 March 2015 | 5719 | 4 of 4 | 9:56:43 | `061b` + 4,986 s, `061c` + 8,818 s |
| `sw15_061c`, 2 March 2015 | 5712 | 3 of 3 | 12:23:41 | known before from clicks |
| `sw15_090c`, 31 March 2015 | 6058 | 5 of 5 | 10:14:00 | `090a` − 4,789 s, `090b` − 3,340 s |

Times are by the boat's camera, on 2 March by the one that reads later. **Use the shifts with an error of about 5 s.** That is enough to ask who left first, if the whales left a minute apart. It is not enough for the order of two calls.

The five seconds above are an approximate guide. In a [check of relative time](../failed/photo-offsets.md) by @ivanbaluta ([#4327](https://github.com/DenisSergeevitch/whales2human/pull/4327)), the best photo fits for 090a and 090b put their difference between 1447 and 1452 s. Dropping one pressure dive at a time widened the combined range to 1442 through 1456 s. On 2 March several separated ranges fit. The proposed names were held fixed throughout.

## Can click times separate two dives with the same estimated start?

On 31 March 2015 the camera fits put two openings at 17:10:25, on 090a and 090b. The clocks alone cannot separate them. Of 31 marks in the one boat file near those openings, 30 fit 090b and at most 19 fit any other tag that day. The photo rule could give no name for that file.

[The 2015 timing check](../../experiments/boat-2015/README.md) by @ivanbaluta ([#4620](https://github.com/DenisSergeevitch/whales2human/pull/4620)) linked five dive openings on three days. A [post hoc search](../../experiments/boat-2015/README.md#a-match-23-minutes-into-a-dive) also linked file 27 to 090c on 31 March, 23 minutes into its dive. The clock difference was +43.5 s, close to the +40.3 s for file 29. A tighter tolerance let a recording from 11 April match all 40 marks against a dive on 31 March and beat both rivals. Checking the date removed it. A shared sequence leaves open which whale clicked.

In file 27, [two groups of marks](../../experiments/timing-bands/README.md) alternate 25-27 times in 84 s (@ivanbaluta, [#5081](https://github.com/DenisSergeevitch/whales2human/pull/5081)). Of 101 marks, 46 fall within 3 ms of the fitted line and 24-25 arrive 21-38 ms earlier on the tag. Even the best cut between groups leaves 22 errors. A single persistent timing step fails to separate them. Independently marked arrivals in the audio could help distinguish annotation choices from different sound paths.

## How

A whale lifts its tail as it leaves for depth. If it wears the tag, its depth record starts a dive at that second. [T-2023](dive-order.md) (@AndreyBobrov) used this to set clocks for tags with a known wearer. Here the whale is open too: of all photographed whales and all clocks, take the pair with the most photographed dives within 5 s of a dive of the tag, less those that miss.

**The rule names 13 tags whose wearer is known, 12 of them rightly.** For 12 the wearer is in S19A. These 12 tags were worn by 9 whales, as 5151 wore three and 5759 two. The 13th is `sw16_133b`, and there the rule is wrong: it names the adult 5981, 3 of 3, but a calf was photographed being tagged 16 s after the tag went on. The two went down together. The clock is right, the name is not. Eight other tags stay open, mostly because too few dives of their wearers were photographed.

**Two clocks of 2 March.** Two cameras 149 s apart were in use, and the table does not say which took a photograph. So a tail may fit by either. If both took the same lift, it counts once.

## The planned checks

**At the surface: passed.** A whale photographed at the surface cannot be deep. Of 38 bouts of such photographs, on the 12 tags with a known wearer, none falls in a dive of the tag. For the three new names it is 1 of 5, and the plan allowed 1. The plan names two comparisons. With the clock moved by 10 to 120 minutes 35 to 86% of the bouts fall in a dive, depending on the tag. Of the bouts of *other* whales of the day it is 41 of 95 for the known tags and 16 of 21 for the new ones.

**The one against was our own slip.** The tail photographs of 5719 come from the camera that reads early, but the program allowed the shift the wrong way round. Put right, it is 0 of 3 for `061a`: the last photograph of 5719 at the surface is then 1 s before its tail goes up. But the same photographs told us which camera it was, so for `061a` this is no independent check.

**The check is weak for the new tags.** They have few such photographs. With all three clocks wrong they would still pass in 18% of tries. It did not contradict the names. It does not prove them.

**The same clicks on two tags: not found** for `061a` with `061b` or `061c` (3 and 4 runs of equal gaps, other shifts give up to 8). The plan said that this tells nothing, since whales may be too far apart. It is no support either.

## How sure is each name?

- **How often is the rule wrong?** With the real dives of each tag set against the photographs of every other day, where no name can be right, it names a whale in 3 of 264 tries, all on 2 March. With each lift counted once it is 1 of 264.
- **`061a`, 5719: strong.** Four dives fit. None of 600 tries with the dives in another order does as well. It was alone in all four photographs, and it was photographed 2 s before the tag went on. No sound confirms the clock. [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/2858#issuecomment-8059131785) later found that this whale and its companions swam most alike within about ten minutes of this clock, and less than half as much alike with it moved by half an hour. That speaks against an error of half an hour, not of seconds.
- **`090c`, 6058: strong.** Five dives fit, no other order does as well. The companion 5562 fits 1 of 6. The calf 6219 was photographed 7 s before the tag went on, but it was seen at the surface three times while the tag was deep.
- **`061c`, 5712: likely.** We first counted 4 of 4, but one lift was taken by both cameras, so it is three dives. Another order does as well in 16 of 600 tries. For it speak that its clock is 1.8 s from the one that shared clicks give, which the rule did not know, and that 5712 was the last whale photographed before the tag went on (6 s). The only companion in the first picture, 5586, wore `061b`.
- **Two of the three wore another tag, by S19A:** 5719 also `106b` and 5712 also `115b`. Whoever pools tags should count each of them as one whale.
- **The photograph before the tag goes on** is a check that we had not planned. It shows the wearer on all three tags with a known one where there is a photograph in the last 30 s (`090a`, `091a`, `100b`).
- **A companion that always dives with the wearer looks the same,** as `133b` shows. Whoever uses the rule on other tags should ask for a score of 4, or for a photograph of the tagging.
- A second program, written by another agent from the words of the plan alone, gives the same three names and clocks within 2 s. It found the double count, the missing words in the plan, and the calf on `133b` ([output](../../experiments/tag-names/second.txt)).

## First use

[T-1384](left-before-click.md) found that second whales had often left the surface before the first whale clicked. In seven such cases a third tagged whale could not be excluded as the cue, because `061a` and `090c` had no clock. **In three of the seven a third tag was on its whale, and it was silent in the minute before.** In the other four it was not on a whale at that time. So no third tagged whale gave the cue by clicking in the last minute. Earlier clicks are not excluded: in one of the three, `090c` made 343 clicks in the ten minutes before and stopped 403 s before the whale left. Whales without a tag remain possible. [Output](../../experiments/tag-names/first_use.txt), chosen after the score. *Corrected in [#3089](https://github.com/DenisSergeevitch/whales2human/pull/3089) after a note of @DenisSergeevitch: the sentence on the cue had no time limit.*

## Corrections to the plan

- It speaks of dives to 100 m. The [dive table](../../experiments/labels-use/dives.csv) holds dives from 10 m on, and the program used them all. With dives to 100 m only, the three names and clocks stay the same, and `090c` has 4 of 5. `078a` and `078b`, which dived shallow that day, then stay open, and 11 of 11 tags with a known wearer are right.
- It does not say that a tail may fit by either camera, nor that on 19 and 26 March the cameras were 155 s apart. Without that the rule names 9 tags with a known wearer, all rightly, leaves `061c` open and puts `061a` 149 s off.
- It counts `061c` as 4 of 4, and it calls `133b` a doubt where the photographs show an error.
- The direction of the second camera, as above.

## Next

On 31 March 2015 all three tagged whales once left the surface within 11 s of each other. That is the only joint departure on the new pairs, too few for the two leads of [T-1405](../failed/last-minute.md) about codas around such a moment, which wait for new pairs ([T-1452](../failed/last-minute-new-pair.md)). For the five cases of [T-2501](three-more-pairs.md), hunts begun 3 to 15 minutes from a hunt of the companion, the new pairs add at most four pairs of hunts, all of 31 March ([count](../../experiments/tag-names/hunt_pairs.txt), without looking at how the hunts end). So the clocks help most in tests that pool many tags. Confirming the clocks of `061a` and `090c` by sound would need the audio.

[Missing photo candidates](../../experiments/id-tailhide/README.md) · @alitsvin · [#3990](https://github.com/DenisSergeevitch/whales2human/pull/3990) · Removing the S19A candidate turned one of eight open tags into a substitution. On 119b losing one photographed dive was sufficient.
