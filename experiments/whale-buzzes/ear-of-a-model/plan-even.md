# A witness that is no model: is there an even row of clicks in the sound?

Written on 27 December 2026, 18:58 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the count.

**Why.** So far AI models judge the [likely buzzes](../../../tools/whale-buzzes.md): two by lists of clicks, and one [by ear](plan.md). In a buzz the clicks of one whale follow each other evenly, every 20 to 100 ms or so, and this can be reckoned from the sound itself. Clicks of several whales at once are just as dense, but not even.

**The measure** ([even.py](even.py), the 3,028 sounds of [moments.csv](moments.csv)). How far each millisecond stands out of the 41 around it, cut off so that a loud click counts no more than a faint one. Then, for windows of 0.4 s: how much more like itself this is after one and after two steps than after a half and after one and a half, for steps of 15 to 99 ms. An echo does not make it, because it comes only once.

| Made-up sounds (`even.py try`) | How even | Step |
| --- | ---: | ---: |
| A faint click every 35 ms | 0.60 | 34 ms |
| The same among loud usual clicks | 0.59 | 34 ms |
| As many clicks without order | 0.18 | |
| Usual clicks, each with an echo after 60 ms | 0.16 | |
| Only noise | 0.18 | |

**What is counted.** For each row of the table the most even window at its seconds, and how many of the 777 empty moments are less even at the same seconds of their own sounds. **A row is even, if it is more so than 95% of them.** By chance that is 5%.

- The 778 likely buzzes, the 944 rows between, the 380 that both readers call none: which share is even, with 95% ranges from draws of whole dates of a place. The sounds of the pilot do not count
- The likely buzzes by loudness, and without Blake Escarpment
- The 777 pairs: is the row more even than the empty moment on the same track, at the same seconds? By chance in half
- The step from click to click of the even ones

**No verdict.** The number stands beside what the ear hears, and each row of the table gets how even it is. If fewer than half of the likely buzzes are even, that is said in the first lines of the page.

**And once the ear has heard all:** what it hears in empty moments, is that even? And the likely buzzes that it does not hear, are they? Compared with the empty moments in which it hears none.

**What we have seen before.** The 84 sounds of the pilot. We tried 18 settings on them: windows of 0.4, 0.7 and 1 s, three limits for loud clicks, two shortest steps. In all of them a likely buzz was more even than an empty moment in 91 to 96% of the comparisons. We took the one with 96%. We have looked at no other sound of the list in this way. So we expect that about 70 to 80% of the likely buzzes are even.

**What it will not say.** That it is a buzz of a sperm whale: dolphins and some machines are even too. That a row which is not even is none: a faint one drowns in the noise, one with a changing pace blurs, and steps under 15 ms are not asked for.

## Outcome, 27 December, 19:02 UTC

([output](even.txt), one line for each row of the table: [even.csv](even.csv))

| | Even | More even than so many empty moments, on average |
| --- | ---: | ---: |
| **778 likely buzzes** | **57%** (48 to 66) | 83% |
| 944 rows between | 31% (25 to 38) | 67% |
| 380 that both readers call none | 7% (4 to 9) | 51% |
| By chance | 5% | 50% |

In 82% (79 to 86) of the 777 pairs the row is more even than the empty moment on the same track. From click to click it is 24 ms in the middle of the even ones, a tenth lies under 16 and a tenth over 65.

**Less than we had expected** (70 to 80%), and it is one place that makes the difference: **away from Blake Escarpment 91% of 174 are even (85 to 96), there 47% of 604.** Looked at afterwards ([output](crowd.txt)): against the empty moments of the same places it is 88 and 49%, so this is not the reason. At Blake many whales click at once. With the clicks of an empty moment of Blake over them, 71% of the likely buzzes of the other places stay even in the place of 93%. So the crowd hides a part of it. The rest can be that these buzzes are fainter or of another pace, or that more of the rows there are none. This measure can not tell.
