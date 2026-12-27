# Eighth step · From how far away does a recorder on the sea floor hear a hunt?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before any buzz was put beside a distance.

**Why.** Whoever wants to know from sound where sperm whales feed has to know how far a buzz carries. It is some 15 to 20 dB weaker than a usual click. From levels it was worked out to be heard at 6 km ([Madsen and others 2002](https://doi.org/10.1007/s00265-002-0548-1)), at "between 3.3 and 10 km, depending on sea state and animal orientation" ([Mathias and others 2012](https://doi.org/10.1121/1.4726005)), or at a seventh of the distance of usual clicks ([Mathias and others 2013](https://doi.org/10.1121/1.4816565), figure 12). That is how far it can be heard at best. How many are heard at 1, 2 or 4 km we have not found anywhere.

**The idea.** A whale does not know where the recorder stands. So it hunts as often near as far, and if in an hour of following fewer buzzes are heard from far whales, that is the hearing. Counts of animals from a line or a point rest on the same thought.

**What is counted.** All whales that were followed in the 735 recordings read here and whose distance was calculated from the echoes of their clicks ([how](../../tools/whale-minutes.md)), if no other whale was followed within 8 degrees of them. Those are 502 at 14 recorders on 92 days, 48 hours, 42 of them at Blake Escarpment in 868 m of water. The distance is the straight one to the recorder, depth included. A buzz counts if both readers say B ([plan](plan-look-rest.md)) and it comes from the side of that whale.

| km to the recorder | up to 1.5 | 1.5 to 2 | 2 to 2.5 | 2.5 to 3 | 3 to 3.5 | farther, up to 5.1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hours of following | 13.1 | 8.1 | 7.1 | 5.2 | 5.3 | 9.6 |

These hours are all we have looked at.

**The question.** How often is a whale 3.5 km away heard to buzz, for each time that one at 1.5 km is? One number from a smooth fall (each recorder with a rate of its own, the same fall in every kilometre), with the 95% range from 2,000 draws of whole days.

- **Far whales are heard less than half as often,** if the whole range is under 0.5
- **Far whales are heard more than half as often,** if the whole range is over 0.5
- Else it stays open

**Would it see it?** We put made-up buzzes into these hours, with days and whales that differ as much as they like ([program](far.py), `try`, [output](far-try.txt)). With 150 buzzes a fall to 0.2 is recognised in 87 of 100 tries, a fall to 0.35 in 35, no fall at all in 69. The range holds the truth in 89 to 95 of 100.

**Also given, without a verdict:** the rate in each class of the table. The same number within the same day, within the same ten minutes, with all rows of the rule whatever the readers say, with firm buzzes only, at Blake Escarpment alone, with loud whales only, with whales deeper than 300 m only, and without the busiest day. How the level of the buzzes falls with the distance.

**What it will not say.** How far a buzz can be heard at best. How often whales hunt. And it holds for four hydrophones that are aimed at one whale, 16,000 samples a second and noise as it is there. A single hydrophone hears less far. Whales that are too faint to be followed are not in it at any distance.
