# Rules of the lander test, 27 December 2026

These rules were written on our own computer before each score was read. **They were not public then**, so read everything as exploratory. Times of day are not claimed.

**What had been seen.** `ear` had been run on 41 recordings to predict the angle of a whale from its late copy. No verdict: 8 whales on 3 lander days, 10 on 4 asked. The miss was 14 degrees, and angles swapped between whales did as well in 75 of 100 draws. The question here is why.

## The idea
Hydrophones 1 and 3 of a lander stand .5 m apart, 1 above 3. A copy off the seabed must come later after the click at the upper one, by 2 x (upright part of the arm) x sin(angle) / c, whatever the height of the lander is. Anything that travels with the click comes at the same delay at both.

## Settings
- **Program:** `two-echoes ear SOUND depth=D height=12 clicks=1`, first channel. D is 868 m (AMAR705, AMAR384), 790 (679, 509), 460 (532), 401 (706). The height of 12 m only opens the search for the copy.
- **A whale** is one line of `ear` in one recording. **Clear:** score 4 or more, the bar of T-3251. The same animal can appear in several recordings.
- **Sound:** 48,000 samples a second, 2 to 7.4 kHz (Butterworth, fourth order, both ways).
- **Clicks:** loudest sample within .5 ms, piece of 3 ms, likeness of hydrophones 1 and 3 of .6 or more within .625 ms. 15 such clicks or the whale is out.
- **Copy:** median of its delay over the minutes of the whale.
- **Shift:** loudness curve after each click (squared envelope, mean of 9 samples), in dB from the click's loudest moment. Median curve over clicks, less its own mean over 2 ms. The stretch within .7 ms of the copy at hydrophone 3 is slid over the curve of hydrophone 1, up to 1 ms each way. The best place is the shift, its cosine is the likeness.
- **Speed of sound** 1,500 m/s.

## First look (F)
Slope through zero of shift on twice the arrival difference of the pair, clear whales. 90% range from 2,000 draws of whales. **Seabed:** holds 1 and not 0. **Travels with the click:** holds 0 and not 1. Otherwise undecided. Check of the method: a copy (half as loud, seabed 5 m under the lower hydrophone) planted into the same clicks must give .8 to 1.2, or nothing is read. It is planted only where it comes 1.5 ms or more after the click.

## New recordings (F2 to F4)
Only recordings not used before, and no recorder day with a file that [T-1545](../adeon-coupling-files.csv) holds. Aim: 400 recordings, 120 clear whales.
- **F2:** as F, counted are clear whales with likeness .8 or more and a shift not at the edge (.95 ms). **Whole recorder days** are drawn.
- **F3:** only whales whose real copy would come 2 ms or more after the click (seabed 5.5 m under the upper hydrophone). 10 whales on 5 days, or no verdict. If F2 says "travels" and F3 "seabed", the way works for near whales.
- **F4:** by recorder, with 10 or more counted whales. A description.

## True angles (F5), written after F2 and F3 were read and before it was run
F, F2 and F3 take the lander as upright. The landers lean. So the angle comes from all four hydrophones with the shape and the vertical of @abarsegov ([calibration](../adeon/calibration.json), [verticals](../lander-moved/verticals.json)). Clicks: likeness .6 or more at every hydrophone within .83 ms, length of the direction within 15% of 1, 15 or more. Whales below the horizon are out. Expected shift: 2 x (upright part of the arm) x sin(angle) / c. Same reading, days drawn. **F5 replaces F2 and F3 where they differ.** Steep: 15 degrees or more.

## Changed after the scores
- **44 recordings taken out.** They are among the 335 of the planned test of [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198), which is not scored yet. We noticed it only when we prepared this page, after all scores. We had looked for no call and at no moment in them, only at the mean echo of each whale. Nothing measured on them by whale or recording is shared.
- With them F5 gave −.34 (−.68 to −.01), 121 whales on 37 days: "undecided" by the rule, because 0 was just missed. Without them 0 is just inside. We keep "undecided". The seabed is excluded both ways.
- `check.py` draws days for F, too, and uses other random numbers than our first count. Ends of ranges differ by up to .03.
- The five questions at the end of `check.py` were asked **after** the score. They should have come before it.
