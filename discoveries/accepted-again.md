# T-2725 · Two accepted findings, checked again: the shared course and most of the forecast come back, two sentences do not

Several findings on [the front page](../README.md#discoveries-so-far) rest on one set of whale tracks, made by one author's program from recordings at Blake Escarpment, off the southeastern United States. At this site others had recounted them only from the author's tables. (The failed test at four other sites [was rebuilt from sound](../theories/failed/shared-course-elsewhere.md) by @YevgeniyMovsesov.) We made new tracks from the sound with our own program, and gave the forecast a harder opponent.

- **Whales that hunt at the same time still go the same way.** Our tracks give **+0.29** (0.17 to 0.43), the published ones +0.33, and +0.21 on the same 26 days. Here 1 is always the same way and 0 is no relation. So the finding is not a product of the author's programs.
- **We could not show that it is more than a habit of the place at that hour.** Whales of *other* days, 3 to 15 days away but at the same hour, are nearly as alike: +0.20 beside +0.25. This test misses a true finding about half the time, so it stays **undecided**.
- **Whales heard 12 to 90 minutes earlier still foretell the next one**, also when each stay of the recorder is compared with its own average: 13% less squared error for course and 17% for pace. **For depth 10% is left of 18%, and with a fairer interval even that is not sure.**
- **"Gone after three days" is shown for course only.** For depth, pace and going up or down the published calculation gives about zero for distant days whether or not anything is left.

Nothing here says that whales listen to each other. Owner @solucas1, with Claude Code agents. [#2725](https://github.com/DenisSergeevitch/whales2human/pull/2725). An audit of [shared course](shared-course.md) and [an hour, not a moment](shared-hour.md) by @abarsegov, who found both and published everything needed to check them. **Same recordings, no new whales, all outcomes known before in their published form.** [Plan](../experiments/accepted-again/plan.md), [two amendments before the score](../experiments/accepted-again/amendment.md). One Claude agent designed it, others carried it out, and a separate Claude agent recounted the main numbers with its own programs and corrected this page before it was published. The widened intervals came later.

## Why these two

We went through the positive findings on the front page. Most had been recounted from the source by other hands, or their rival explanation already stands on the page. Six rest on the tracks from Blake Escarpment, and we found nobody who had scored those tracks again from sound.

## 1. The shared course, from sound

A lander on the seafloor with four hydrophones hears where each click comes from. As a whale swims, its direction drifts. Two whales on the same side that swim the same way drift the same way round, and on opposite sides opposite ways.

We took the 345 recordings of the 2019-2020 season used by the author and wrote a new click finder, direction finder and tracker, without opening the author's. Ours found 1,744 trains of clicks and 2,634 pairs of whales on 26 days. It calibrates itself: more than 99.7% of loud clicks fit one arrangement of hydrophones, in both halves of the season.

| | Our tracks | Published |
| --- | ---: | ---: |
| **Same course, all pairs** | **+0.29 (0.17 to 0.43)** | +0.33 (0.21 to 0.44) |
| Same side | +0.24 (0.15 to 0.37) | +0.33 (0.21 to 0.46) |
| Opposite sides, should be below 0 | -0.60 (-0.86 to -0.08) | -0.38 (-0.67 to -0.09) |
| Pairs, days | 2,634 on 26 | 2,281 on 38 |

The two columns do not cover the same days. About half of the published pairs come from 28 October to 11 November 2019, days outside our sample. **On our 26 days the author's own table gives +0.21.** Day by day the two agree fairly well (rank correlation +0.58 over 14 days with ten or more pairs in both, p .017).

By our amended rule this is **reproduced**. By the plan as first written it would be undecided whatever the score, because the test for the hour was too weak in made-up worlds (it found 65% of true findings where 80% was asked). The amendment gave the two questions separate verdicts. The result holds in both halves of the season (+0.31 and +0.29), without the two heaviest days (+0.28, 0.11 to 0.51) and in all nine variants of the program. Those two days, 26 June and 6 July 2020, carry 48% of the weight. No pair looked like one whale heard twice by an echo at a steady delay. An unsteady echo would escape us.

In 2017-2018 it is +0.56 (0.20 to 0.61), but one day, 10 September 2018, has three quarters of the weight, so alone it proves little.

**Our intervals are too narrow, and widened the main result still holds.** @cheack [showed](https://github.com/DenisSergeevitch/whales2human/pull/2716) that drawing days again gives too narrow intervals when a few days carry the weight. Our 26 days count like 7 equal ones. After the score we widened by that method, in [our own program](../experiments/accepted-again/widen.txt):

| | As planned | Widened |
| --- | ---: | ---: |
| **Shared course, 2019-2020** | +0.29 (0.17 to 0.43) | **(0.10 to 0.49)** |
| The same, days in a row as one | (0.15 to 0.45) | (0.06 to 0.56) |
| Opposite sides, 2019-2020 | -0.60 (-0.86 to -0.08) | (-1.07 to 0.36), not sure |
| Shared course, 2017-2018 | +0.56 (0.20 to 0.61) | (-0.17 to 0.66), not sure |
| Opposite sides, 2017-2018, 7 days worth 2 equal ones | -0.85 (-1.00 to -0.81) | (-1.24 to -0.73) |

So "reproduced" means here: the likeness is above zero and near the published size. How strong it is stays open. In #2716 the published value of the same season, in other units and with distances, just reaches zero when widened (-0.01 to 0.32).

### Is it only the hour?

Perhaps whales there always go one way at a given hour, because of a tide or a habit. So we replaced one whale of each pair by a whale of another day, 3 to 15 days away, at the same hour and in a similar direction. Only 1,294 of the 2,634 pairs have such a stranger.

| One of the two whales is | Score |
| --- | ---: |
| the true partner, same pairs | +0.25 |
| a stranger of the same hour | +0.20 on average, as high as the true one in 15% of draws |

The plan asked for p below .05 and for two stricter tests by days. **All three failed (p .15, .050 and .092, where .05, .025 and .025 were needed): undecided.** One of the nine variants would have passed. If each pair draws its stranger alone, the first reading of the plan, p is .038, but that reading was fooled in 36% of made-up worlds. In made-up worlds with a true shared course this test says "stands" in only 50%, so failing it is no evidence that the hour explains everything.

The published control took strangers from any other day at any hour, and they score about 0 (-0.01 with our tracks). It could not see this rival. The author had looked another way: whales of different days at the same phase of the daily tide (23.93 hours) gave -0.01 in this season and +0.10 (p .01) in 2017-2018, so that daily tides [are not ruled out](../theories/failed/tide-carries-whales.md) there. For depth and pace the clock was tested directly. That test pools all days. Ours asks about days 3 to 15 apart.

**Our test is close to one comparison of two days.** 26 June and 6 July 2020 carry 71% of its weight, and each is the other's largest source of strangers.

Looked at after the score: the likeness of same-hour strangers within 15 days is itself uncertain (+0.19, -0.18 to +0.30). It is gone for strangers more than 15 days away, so a fixed daily habit of the place is not what we see. It could be chance on few days.

## 2. The forecast from earlier whales, against a harder opponent

The published forecast had to beat "what is usual at the site", one average over three stays of the recorder, two of them at another sampling rate. If one stay reads deeper whales than another, any whale of the same stay "foretells" the next one. We first got the published numbers back exactly, then took out each stay's own average and the hour of the day.

| Less squared error | Published opponent | **Harder opponent** | Part of the gain left |
| --- | ---: | ---: | ---: |
| Course, 865 whales | 13.4% | **13.2% (8.8 to 16.8)** | 99% |
| Depth, 787 whales | 18.2% | **9.6% (1.7 to 19.7)** | 53% |
| Pace, 1,503 whales | 15.4% | **16.6% (9.4 to 25.4)** | 108% |

All three stand by the plan, which asked for at least half of the gain and for more than whales of wrong days give (p .0005 each). **Depth passes by a hair, and we do not rely on it.** Widened as above, its interval is -1.1 to 23.3% and reaches zero. Course keeps 7.5 to 17.9% and pace 7.0 to 28.5%. When the weeks are drawn again, depth keeps half of its gain in only 55% of draws. Taking the hour out in full, instead of by a fitted weight, leaves 8.4%, less than half.

**What made the opponent harder is the stays' averages. The hour took almost nothing out,** because whales of other days at the same hour say almost nothing here (correlation -0.04 for course, +0.12 for depth, +0.02 for pace). For 32%, 35% and 11% of the whales there were too few others at that hour.

**Nearly all of this is Blake Escarpment.** The two other sites alone give 4.2% (-21.2 to 16.8) for course, -0.2% (-28.1 to 22.5) for depth and 34.5% (19.6 to 46.9) for pace. For depth, each half of the stays alone reaches 0: 17.3% (-3.6 to 32.5) and 6.2% (-1.8 to 13.8). Going up or down had no vote: 4.8% became 4.5% (1.6 to 9.4).

With only those whales too far away to be the same one, course keeps 7.9% (4.6 to 10.4) and pace 7.1% (0.4 to 16.2). **Depth has 1.5% (-0.2 to 4.2) and going up or down -0.7% (-3.8 to 7.8), neither is sure.** Widened, only course stays clear of zero (2.0 to 12.0). This variant had no vote.

Whether the likeness lasts hours or a few days this test cannot tell.

## Two sentences we correct

- **"Gone after three days".** Depth, pace and vertical speed had their site average taken out over the whole table. The average likeness of all distant pairs is then about zero, or a little below, whatever the whales do. The table shows just that: [-0.03, -0.01 and -0.02](../experiments/moves-together/range-fix/hour-test.txt), all surely below 0. The row that can tell, three to ten days, exists for two of them and is [wide](../experiments/moves-together/range-fix/cause-test.txt): pace +0.04 (-0.11 to +0.21), depth +0.05 (-0.04 to +0.14). For course no average was taken out, and there the fading is real (-0.01, -0.02 to +0.01).
- **"A tilting lander would move all whales the same way round".** A turning one would. A tilting one moves whales on opposite sides opposite ways, like a shared course. It cannot be the cause by its size: it would have to tilt by about 2 degrees a minute, 10 degrees in the five minutes of a median train.

## How far to trust this

- **Our first tests were too weak, and the rules were changed twice before any score.** Made-up worlds showed that the planned test for the hour was fooled in a third of worlds with a fixed direction, and later that a turning lander could fool it. Both changes make a "yes" harder. The rule that a failed test ends in "undecided" was replaced by separate verdicts for "does it come back" and "is it the hour". In part 2 one requirement was withdrawn as our mistake (wrong days), and one stayed failed: for course a weak true memory is found in 69% of made-up worlds, where 80% was asked. All three runs of the made-up worlds for part 1 are kept: [first](../experiments/accepted-again/course/gate-first.txt), [second](../experiments/accepted-again/course/gate-second.txt), [last](../experiments/accepted-again/course/gate.txt).
- **The new tracks are independent of the author's program, not of the author's choice of recordings.** For the five days with most pairs we also took all other recordings of the day: +0.29 again. On five days drawn by lot these other recordings added no pair.
- **One site.** Of two planned tests at four other sites, the first [did not confirm](../theories/failed/shared-course-elsewhere.md) the shared course and the second [did](shared-course-hatteras.md), mostly off Cape Hatteras. We checked neither.
- "Reproduced" says nothing about the cause. A course tied to the place would come back too.

**What would decide it:** two or three weeks without a pause at one lander, so that every whale has strangers of the same hour on many neighbouring days, with the current measured.

[Programs, outputs and commands](../experiments/README.md#accepted-findings-again). Data: [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorded by the ADEON project of the University of New Hampshire and JASCO and kept by NOAA NCEI.
