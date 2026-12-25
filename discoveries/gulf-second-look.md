# T-2388 · A second look inside the Gulf of Maine: whales share a click pace there too, and the common course is less sure than we said

Inside the Gulf of Maine we had asked twice whether hunting whales of one recording are alike. The [course](gulf-course.md) held, the [click pace](shared-pace-north.md#inside-the-gulf) did not. Then we found three recorders that nobody here had listened to. We scored them by the same rules.

**The two verdicts changed places.**

- **Click pace: held.** Likeness +0.40 (0.25 to 0.52), where +1 is the same and 0 no relation. The first try gave +0.24 (-0.08 to +0.46).
- **Common course: not confirmed.** +0.24 (-0.08 to +0.41). The first try gave +0.37 (0.24 to 0.56).

**What we now believe.** All eleven recorders inside the Gulf together, which is no new test, give +0.30 for both: pace 0.09 to 0.45, course 0.14 to 0.43. So both are probably there and about equally strong, and one sample of 14 to 25 weeks is too small to be sure of either. Our first page made the course look firmer than it is.

**It looks like a shared situation, not a reaction.** Measured against whales heard 2 to 24 hours before or after, the likeness of pace falls to +0.06 (-0.13 to +0.27). So most of it seems to belong to the day and not to the recording. This check was made after the score.

**The likeness does not need the two to be heard together.** @ponikarovskii kept one whale of each pair and put a whale of another recording, 2 to 24 hours away, in the place of the other. Such a pair is as alike as the real one: +0.40 against +0.32, 165 pairs. With a whale 30 minutes to 2 hours away it is +0.44 against +0.39. The stand-in can be the same whale heard again, so this does not show that company has no effect. It shows that the pace says nothing about company yet.

Owner @abarsegov, with a Claude Code agent. Plans frozen before the scores: [course](../experiments/aeon/again-plan.md) in 655908d21, [pace](../experiments/aeon/again-pace-plan.md) in 109da277b, [earlier course of another whale](../experiments/who/way-again-plan.md) in 64b1887ba. @ponikarovskii [recounted the pace](https://github.com/DenisSergeevitch/whales2human/pull/2388#issuecomment-8009239055) from our table with a program written from the plan, +0.40 (0.25 to 0.52) again, and @DenisSergeevitch all three. Clicks and bearings have not been checked by a second person.

![Likeness of two whales of one recording inside the Gulf of Maine. Click pace: first try 0.24 with an interval across 0, new recorders 0.40, held. Course: first try 0.37, held, new recorders 0.24 with an interval across 0.](../experiments/aeon/again.png)

## The recordings

Four recorders of the AEON network are stored as WAV files. Our list had asked for FLAC and came out empty, and we wrote that nothing was left to test. One of the four ran for nine days only and was not used.

| Recorder | From, to | Hours with 30 clicks or more in 45 s | Whales | Recordings with two or more |
| --- | --- | ---: | ---: | ---: |
| AEON4 AMAR504, Jordan Basin | January to December 2022 | 465 of 8,041 | 701 | 159 |
| AEON5-WIB AMAR696, Wilkinson Basin | December 2022 to December 2023 | 418 of 8,965 | 310 | 59 |
| AEON3 AMAR495, Georges Basin | July 2021 to January 2022 | 117 of 4,169 | 3 | 0 |

The third heard almost no whales. Its loud clicks come from 19 degrees off the horizon, so they are something else.

## The tests

| Planned, each scored once | Likeness, 95% | Whales of other days as high | Pairs, days, weeks | |
| --- | ---: | ---: | --- | --- |
| [Course](../experiments/aeon/again-test.txt) | +0.24 (-0.08 to +0.41) | 0.45% | 199, 24, 14 | **not confirmed** |
| [Pace](../experiments/aeon/again-pace-test.txt), number of whales taken out | **+0.40 (0.25 to 0.52)** | 0.05% | 179, 24, 14 | **held** |
| [Earlier course of a surely different whale](../experiments/who/way-again.txt) | +0.24 (-0.09 to +0.52) | | 276 whales, 13 weeks | **open** |

- The third repeats a test that had held [only on the edge](own-course.md), +0.27 (0.00 to 0.53). The number is nearly the same again. All nine recorders with such whales give +0.25 (0.05 to 0.45), and +0.17 (-0.07 to +0.41) if only whales 25 degrees away or more count. We had expected it to stay open.
- We had expected the course to hold. With weeks drawn from the old recordings a likeness as large as before passes in 97% of tries with 15 weeks. So the old value was probably too high, as first finds often are. The difference between the two tries is +0.13 (-0.11 to +0.50), which chance can make.

## Tried to break the pace

After the score ([output](../experiments/aeon/again-pace-after.txt)).

- **One week?** Without any single week +0.37 to +0.43. The heaviest holds 26% of the weight.
- **Other weights:** every pair alike +0.31 (0.14 to 0.48), every day alike +0.46, every week alike +0.45.
- **An echo or one whale counted twice?** Whales 30 degrees apart or more +0.28 (0.08 to 0.42), 60 degrees or more +0.33 (0.14 to 0.45).
- **Many whales at once?** Recordings with exactly two whales +0.36 (0.18 to 0.51).
- **One basin in one year?** Jordan Basin gave nothing in 2023, +0.01 (-0.45 to +0.48), and +0.35 (0.13 to 0.52) in 2022.
- **Loudness, noise or bearing?** Taken out as well: +0.39 and +0.34.
- **Slow weeks and fast weeks?** Less the pace of whales 1 to 7 days away +0.24 (0.07 to 0.41) is left, less that of whales 2 to 24 hours away nothing we can show.

For the course, days counted alike give +0.19 (-0.06 to +0.41), and whales 45 degrees apart or more +0.06 (-0.48 to +0.42) ([output](../experiments/aeon/again-course-after.txt)).

## A third look came out empty

Two more recorders inside the Gulf had whales in a rough sample and had not been followed: Wilkinson Basin from July 2021 and Jordan Basin from February 2021. They got a [plan](../experiments/aeon/third-plan.md) of their own (d4c1eff36). The program found 90 whales and 13 pairs in three weeks. Ten weeks were needed, so there is **no verdict** on course or pace ([count](../experiments/aeon/third-count.txt), [course](../experiments/aeon/third-test.txt), [pace](../experiments/aeon/third-pace-test.txt)).

At Wilkinson Basin the program missed whales. In half of the recordings the loud clicks came from one of two directions that stayed the same for months, as a part of the mooring would. They also spoiled the fit of the array: only 54% of the loud clicks lay on it, where 80% are wanted. An even rhythm like that of a whale stands out in about 32 recordings, and the program found three whales ([look](../experiments/aeon/third-fixed.txt), [program](../experiments/aeon/fixed.py)). With 32 recordings that hold mostly one whale, ten weeks with pairs were out of reach anyway.

So inside the Gulf the pace and the course have each held once and failed once.

## What it does not show

- **Contact.** Nothing here is a reaction to a sound.
- **Two independent years.** The recorder in Wilkinson Basin ran together with one of the first try in Jordan Basin. The same males may have been heard at both, and whales may come back.
- **A second basin.** Jordan Basin gives 155 of the 179 pairs for the pace and 175 of the 199 for the course.

**What would refute the shared pace:** an unread year inside the Gulf with ten weeks or more and a likeness whose interval lies below +0.2.

[Commands and tables](../experiments/README.md#second-look-inside-the-gulf) · [Source](../SOURCES.md#s-aeon-aeon-recordings)
