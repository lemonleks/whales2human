# Tenth step · Are whales heard to hunt more by night?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before any buzz was put beside an hour of the day.

**Why.** Squid and fish of the deep come up by night. Do sperm whales hunt more then? For the whales of the western Atlantic the main study with tags could not say: "The majority of tags were deployed in the morning or early afternoon and were retrieved in the evening. Therefore, diurnal variation in diving and foraging behaviour will not be addressed in this study" ([Watwood and others 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x)). A recorder on the sea floor hears night and day alike.

**What is counted.** Blake Escarpment, 868 m deep, two recorders, November 2018 to October 2020: every minute in which a whale clicks in the recordings read here ([how they were taken](far.md)), each whale once ([tracks.csv](tracks.csv)), without days of other animals and recordings in which the array does not fit. 98 hours of 1,141 whales on 47 dates, 54.5 by night, that is with the sun under the horizon, and 43.6 by day. In them lie 316 [buzzes for both readers](buzzes.md). These hours and the number 316 are all we have looked at ([output](night-hours.txt)).

**The question.** How many buzzes are heard in an hour by night for each one by day?

**Like with like.** It is louder there by night (-74 against -78 dB, middle), and what we hear depends on that. So night and day are compared only among minutes of the same recorder, the same month and the same third of the loudness of the whale over the noise. 88.6 hours lie in classes that have both. If whales go deeper by day, that is part of the answer and is not taken out.

- **More by night,** or **more by day,** if the whole 95% range is on one side of 1
- **Neither twice as often,** if the whole range lies between 0.5 and 2
- Else it stays open

The range comes from 2,000 draws of whole dates, for both recorders together, because they lay 89 m apart and hear the same whales.

**Would it see it?** With made-up buzzes put into these minutes a doubling by night is recognised in 169 of 200 tries, one and a half times in 98. If there is no difference, 10 of 200 say that there is one and 105 say "neither twice as often" ([output](night-try.txt)).

**Also given, without a verdict:**

1. The same without regard to loudness, and among whales at a like distance and depth as well
2. How deep the whales are by night and by day
3. Checks: like noise in place of like loudness, only buzzes in which the usual clicks of the whale stop, only nights and days of the same date, without the second recorder where both ran at once, without twilight, without the date with the most
4. The rate for each three hours of the sun

**What it will not say.** That they hunt more or less, only that they are heard to. A buzz may be heard better from a deep whale, and most of all from a near one. And it is one place, 47 dates in three years, mostly October, November, June and July.

Program: [night.py](night.py). Our adviser (GPT-6.3 Astra) read the plan before it was public and asked for whole dates, for the depth to stay in the answer, and for the checks of the noise.

*Put right on 27 December, 14:50 UTC, after the count: the two recorders lay 281 m apart and not 89, as [T-3512](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/two-landers.md) by @abarsegov shows from the arrival times of clicks. The 89 m are from the archive. And 1,141 is how often a whale was followed, not how many whales there were. Nothing in the count depends on either.*

*Corrected on 27 December, 18:08 UTC: the clock times on this page were written by hand, and some are later than the commit that holds them, by up to 12 minutes. Our adviser (GPT-6.3 Astra) found it. The commits have the right ones (UTC), and the order is as said: plan 13:34:00 (67aa8f3d76), the distance of the two recorders put right 14:45:05 (241c73be0c).*
