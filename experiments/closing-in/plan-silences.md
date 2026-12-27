# Second plan · Do large sperm whales run into their silences, and do small ones?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), after [the first count](into.txt) and before any silence was looked at.

## Why

The [first count](plan.md) read 53 buzzes that a program had heard on the sea floor. **Whales under 11 m ran into 4% of theirs (0 to 10), whales of 11 m or longer into 67% (33 to 100).** The three buzzes of whales of 14 m have 6, 6 and 4 short gaps among the last eight, 23 of the 30 buzzes of small whales have none. But only eight buzzes are of longer whales, on six days, and they had no vote in the first plan.

**More whales can be asked if the buzz itself need not be heard.** After its usual clicks a whale falls silent for us, if only for the time of the buzz. So we ask what comes before every silence of 5 to 40 s, and compare the whale with itself: with the clicks that end 17 clicks earlier. The two pieces share no gap. On tags the same reading finds ([tags-silences.txt](tags-silences.txt)):

| Tags | Run into | 17 clicks earlier | Difference | A tenth of the clicks lost |
| --- | ---: | ---: | ---: | ---: |
| 36 on males off Norway | 30% | 8% | **+22 points** | +21 |
| 1 off Dominica, 13.7 m | 30% | 3% | **+27** | +29 |
| 3 on males off Kaikōura | 20% | 7% | +13 | +11 |
| 6 in the Mediterranean, 8.4 to 10.8 m | 58% | 24% | +35 | +28 |
| 7 off the Azores, small | 22% | 7% | +15 | +11 |
| 4 on females off Dominica | 10% | 3% | **+8** | +9 |

## The test

**The whales:** those at the [stations of the pace study](../pace-and-size/stations.md) whose length was read from the pulses in their clicks there, joined where both tables give the same side to 0.1 degrees. **Only loud ones, 25 dB or more over the noise in the middle.** The detector takes 11.8 dB, so a last click that is 13 dB fainter lies at its limit. If the last four clicks all fade by 13 dB, half of the final ones are lost and only a quarter of the runs is read, if they fade step by step, three quarters. No more than a tenth of the clicks lost by the count of double gaps, and no second whale in the row (unevenness under 10%, [T-2986](../whale-minutes/)). **Days of the lists of the first count are left out** at Blake Escarpment and Savannah Deep.

**A silence** is a gap of 5 to 40 s with 34 gaps before it. Both halves must be readable: none longer than 3 s, the first nine of seventeen close together. **It is run into** if two or more of the last eight gaps lie between 0.35 and 0.8 of the usual one, as in the first plan. **The number: the share of the silences that are run into, less the share that would be, had the whale fallen silent 17 clicks earlier.** [silences.py](silences.py). Every day at a recorder has one vote, 95% by drawing days.

1. **Do whales of 12.5 m or longer run into their silences?**
2. **Do whales under 11 m?**

For each: lower end over 5 points: **yes.** Upper end under 5 points, and at least 60 days: **no.** Otherwise it cannot be told. With fewer days a row of zeros says little, and drawing them again hides that: if one day in 20 had a run, 47 days would show none of them in 9 of 100 tries. So small whales, with 47 days at most, can only get a yes or "cannot be told". The limit lies under the +8 of the females off Dominica, because at a distance a whale also falls silent when it turns away, and such silences water the share down.

**There is no verdict on size.** Large and small whales are heard at different places, the loud large ones mostly in Jordan Basin and the small ones at Blake Escarpment, and hardly ever on the same day. So the difference between the two is shown, but it may be the place, the prey, the pace or the sex.

Without a vote: nine steps of length from under 2.7 to over 7 ms, three steps of the usual gap, each place.

**We expect** +12 points for large and +2 for small.

**What we know already:** the first count, and length, loudness and usual gap of these whales. By the lengths alone, before losses and silences are looked at, a loud whale of 12.5 m or longer was followed 222 times at these stations. One under 11 m was followed 77 times on 47 days that are not in the lists of the first count, only 11 times on five days of them at Blake Escarpment.

**It is counted once.** SHA-256 of silences.py `87cf02b33ed6b1a95254466417f97e3e869d72d5294b39b23942bab94eb6e6bb`, of into.py `aa7e2914c6646de07eac08b6b5a0e5f970bca24a6fb00c4044456c79bb78b739`.

## What it cannot say

- That a silence is a catch
- That small whales never run. A "no" only says that no excess of 5 points was seen, at this distance and with these losses
- That it is the size, see above
- How a whale goes into one buzz. Whales off the Azores are small and run late
