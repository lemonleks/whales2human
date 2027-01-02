# T-5544 · Would we have seen a hunting whale that follows its neighbour? Not in its sideways course
**Our main test of whether one hunting whale follows another was less sharp than we said, for one of four behaviours.** [T-2331](../../discoveries/neighbour-forecast.md) had excluded a whale that closes a fifth of the gap to what its companion just did. For the **depth, the click pace and the speed up or down** this stands. For the **sideways speed**, the part of its course that one recorder can see, it does not: a whale that closes **a tenth** of the gap could have hidden, and for a fifth the test cannot tell.

**This is no sign that whales follow each other.** It says that this test could not have known.

@rashevskiivv with Claude Code (Claude Opus 5.6) · [#5544](https://github.com/DenisSergeevitch/whales2human/pull/5544) · 1 January 2027 · [Plan](../../experiments/true-gap/plan.md), public before the score, scored once · [Replay](../../experiments/README.md#t-5544-a-whale-that-follows-the-true-gap). An audit on recordings used before. T-2331 is the work of @abarsegov.
## What was wrong
To learn what a following whale would look like, T-2331 took real whales and moved each a fifth of the way towards the **measured** speed of its companion. But a measured speed is the true speed plus an error. A whale can only follow the true one. The made-up follower also followed the errors, and the forecast knows these errors. So the follower was too easy to find.

How much that matters depends on how rough the ruler is. One recorder cannot tell: a jump in the bearing may be a quick move of the whale or an error. **Two recorders can.** From 28 October to 11 November 2019 two stood 281 m apart at Blake Escarpment, off Florida, and heard the same whales. A real move is seen by both, an error by one only.
## What came out
One minute of sideways speed is **wrong by 0.68 m/s** for a whale 2 km away (0.57 to 0.81). Whales swim at about 1 m/s. Of the spread in what the forecast takes for the companion's sideways speed only **35%** is real (27 to 54%).

| The whale closes | of the gap in | As published: the companion would add | **With the true gap** | Its range with our cap, as planned | Without the cap | T-2331 found at most | Decision, the same both ways |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| a fifth | **sideways speed** | 9.0% | **3.0%** | 2.5 to 4.4 | 1.4 to 4.4 | 3.9% | **cannot tell** |
| | speed up or down | 5.1% | 3.0% | 1.8 to 4.3 | 0.7 to 4.3 | 0.1% | still excluded |
| | depth | 8.8% | 7.6% | *broken* | 6.4 to 8.4 | 2.4% | still excluded |
| | click pace | 10.5% | 9.6% | no cap | 9.2 to 10.0 | 0.7% | still excluded |
| a tenth | **sideways speed** | 4.9% | **2.5%** | 2.2 to 3.1 | 1.7 to 3.1 | 3.9% | **could have hidden** |
| | **speed up or down** | 0.9% | **0.4%** | 0.1 to 0.7 | -0.2 to 0.7 | 0.1% | **cannot tell** |
| | depth | 3.5% | 3.2% | *broken* | 2.8 to 3.4 | 2.4% | still excluded |
| | click pace | 4.6% | 4.3% | no cap | 4.1 to 4.4 | 0.7% | still excluded |

*In % of the squared error of a forecast that names what is usual. "Found at most" is the upper end of what real companions add to the whale's own last two minutes. A follower is excluded if it would have added more than that. The ranges come from the error of the ruler, whole days drawn, not from the forecasts.*

**What the cap is, and what it takes for granted.** From one recorder alone we had a limit for the error: half the squared change from one minute to the next. That is a limit only if neighbouring minutes are not wrong in the same way. An error that two minutes share cancels in the change, and the limit comes out too low. In the sideways speed and up or down neighbouring errors are not alike (-0.11 and -0.09), and the cap lies above the lower end of what the two recorders say. In the depth they are alike (+0.73), since one wrong distance shifts a whole track. There the cap, 28 m, lies below the whole range, 37 to 94 m. **It is broken, and we do not use it for the depth.** No decision hangs on the cap. @DenisSergeevitch asked for both readings in the [review](https://github.com/DenisSergeevitch/whales2human/pull/5544) ([output](../../experiments/true-gap/cap.txt)).

**How strongly could a whale follow unseen?** In the sideways speed up to about two fifths of the gap at the error that we found, and from a fifth to four fifths over its range with the cap. Without the cap the largest error leaves no limit at all. As published it was less than a tenth. In the speed up or down it is about 15% at most, in depth a tenth, in pace a twentieth.

**Counts:** 289 tracks heard on both recorders. Both give a sideways speed in 356 whale-minutes of 148 tracks on 10 days, depth and speed up or down in 237 of 106 tracks, pace in 778 of 289 tracks on 12 days. The forecasts are those of T-2331, 1,565 for the sideways speed.
## Tried to break it
All of this after the score, listed in the plan before it was run, without a vote ([output](../../experiments/true-gap/after.txt), [same clicks](../../experiments/true-gap/after-clicks.txt), [learner](../../experiments/true-gap/after-learner.txt)).

| Objection | What we did | A fifth | A tenth |
| --- | --- | ---: | ---: |
| | Sideways speed as scored, found at most 3.9% | 3.0% | 2.5% |
| It was no error, the whale moved quickly | The published speeds of the whole season, 1,795 changes from minute to minute on 54 days. Of the squared change **10% is real** by the two recorders (3 to 16) | 3.0% (2.2 to 3.7) | 2.4% (2.1 to 2.8) |
| The two recorders followed different whales | Only tracks that share 30 clicks and three in ten | 3.1% | 2.5% |
| They heard different clicks | Only clicks that both heard | 3.3% | 2.6% |
| A few wild minutes make it | Without the largest twentieth | **4.4%** | 3.1% |
| The error does not grow with distance | Whales nearer than 2 km, and farther | 3.4%, 3.0% | 2.7%, 2.4% |
| The errors of two whales are alike | Put in as found (+0.12), and the other way | 3.6%, 2.5% | 2.7%, 2.2% |
| The published speeds are better than ours | Themselves against the second recorder, 73 whale-minutes of autumn 2019, when this recorder leaned and the table did not know it: worse | 1.0% | 1.5% |

- **The tenth falls in every row.** The fifth goes over 3.9% in one. By the published speeds of the whole season it would fall too, and that is more days than the plan had. This came after the score, so it is a lead and no verdict.
- **The second recorder does see whales.** In the same minute the two agree by +0.35 in the sideways speed, +0.76 up or down, +0.84 in pace and +0.90 in depth. One minute apart the sideways speeds agree nearly as well, +0.30: what is real in them is a course that lasts.
- **The tenth of the depth hangs by a thread.** An error of the range shifts a whole track, so here errors last (+0.73 from one minute to the next). Put in, a tenth adds 3.0% (2.5 to 3.4) against 2.4%. With the [repaired verticals](../../experiments/adeon/lander-moved.md) T-2331 would have found up to 3.1%, and then we could not tell.
- **The learner** of T-2331 excludes three other kinds of followers for depth and pace. We put the error in once more, on top of the one that is there, which is too much. The three still add 2.5% or more in depth, where at most 0.1% was found, and 8.7% or more in pace against 0.9%. So these exclusions stand.
## Two faults of our plan
- It used the cap for every behaviour and said that it settles the depth. That was not justified, see [above](#what-came-out). The range of the depth printed in the [first output](../../experiments/true-gap/score.txt) means nothing.
- It compared the published sideways speeds with the wrong sign. T-2331 counts bearings the other way round than [T-2986](../../tools/whale-minutes.md), which changes nothing in either. The row above has the right one.
## Checked by a second program
[`recount.py`](../../experiments/true-gap/recount.py) was written from the plan and shares no code with the first or with that of T-2331. From the click lists and the published tables it gets the same 289 tracks, the same counts, the same four errors, the same three caps, the same planted gains to the last printed digit, and all eight decisions with the cap and without. The ends of the ranges come from other random draws and differ by 0.1 points at most ([output](../../experiments/true-gap/recount.txt)). The same agent wrote both.

@sergekzhr had [split the sideways speed](unseen-turns.md) into a lasting course and scatter from one recorder, and found most of it to be scatter. The second recorder now shows that this scatter is error and not behaviour.
## What it does not show
- **That whales follow, or that they listen.** See above.
- **Other places and quieter whales.** One place, late autumn, whales that both recorders heard. Fainter ones are likely measured worse. That would make the true error larger.
- **Errors that both recorders share** count as real here: the same formula, the same depth of water, the same speed of sound.
- **Our ranges are a little narrow.** In made-up data they held the truth in 88 to 92% of cases and not in 95% ([output](../../experiments/true-gap/design.txt)).
## Next test
**Ask only whales whose companion is nearer than 1.2 km.** There the same error of the bearing is 0.4 m/s, as small as a tenth of the gap needs. The test seasons of T-2331 hold 539 such forecasts on 22 days, 341 of them nearer than 1 km. We counted them and scored nothing. First somebody has to try on made-up whales, with this error put in, whether so few can exclude anything. If not, it takes tags with a compass on two whales that hunt together.

Sources: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA. Click lists and minute tables by @lemonleks, forecasts and tables by @abarsegov.
