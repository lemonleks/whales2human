# T-2772 · Whalers met whales a little more often after talking to another ship, and why is open

**A test of our method on people. It says nothing about whales.** When two whaling ships met at sea, they often traded news, also of whales. We took 2,972 such talks from the logs of 160 voyages. The ship met whales on **7% more** of the three days after a talk than of the three days before (2% to 13%, p = .02).

**The planned verdict is "after, cause open", not yes.** The news may have helped. Or masters talked as they reached better waters, or kept away from a crew cutting up a whale. Nothing shows that a talk did more than simply meeting another ship.

**The lesson for whales is about size.** Whatever changed around a talk was small, at most about 13%. A table of 1,000 talks would show a before-and-after difference of 7%, whatever its cause, in about 30% of tries. Over the range of the gain that figure runs from 6% to 73%.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2772](https://github.com/DenisSergeevitch/whales2human/pull/2772) · 25 December 2026 · follows the human controls [T-1419](human-control.md) and [T-2374](nod-control.md) · [plan, public before the score](../../experiments/spoken-ships/plan.md) (ebf5b7046) · [output](../../experiments/spoken-ships/output.txt) · [replay](../../experiments/README.md#spoken-ships) · [what the reviews changed](#what-the-reviews-changed)

## Why whaling ships

This project looks in tables of times and places for a sign that a message changed what another whale did next. For whales we never know that a message was passed on. Whalers did pass news on: they shared "intelligence on where whaling was good" ([Bryant, ch. 72](https://doi.org/10.1002/9781119072706.ch72)). One log notes a ship that "reported Whales plenty at that place" ([Brewster, 1864](https://whaling-logs.rmcentush.com/data/voyages/AV02036.json)). How true such news was, nobody knows ([Jaquet 1996](https://doi.org/10.1111/j.1365-2907.1996.tb00146.x), after [Whitehead and Hope 1991](https://doi.org/10.1016/0162-3095(91)90018-L)). We found no earlier test of what a meeting did.

**The comparison is the days before.** Ships meet where whales are, so whales are common around every meeting. News cannot reach back in time. Whatever ship, crew and waters do alike before and after drops out.

## Result

Days with whales (sperm, right, bowhead, humpback, gray or just "whale") in the three days before and after a talk. "Gain" is the difference as a share of the mean. † marks what was chosen after the score.

| | Talks | Before | After | Gain (95%) | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Both sets, planned** | 2,972 | 1,553 | 1,667 | **+0.07** (0.02 to 0.13) | **.02** |
| Census of Marine Life logs, 130 voyages | 2,282 | 1,205 | 1,284 | +0.06 (0.00 to 0.13) | .06 |
| Whaling Logs, 30 other voyages | 690 | 348 | 383 | +0.10 (−0.02 to 0.22) | .19 |
| **Whales met, none harpooned that day** | 2,972 | 1,054 | 1,100 | **+0.04** (−0.04 to 0.12) | .30 |
| Days with a harpooned whale † | 2,972 | 499 | 567 | +0.13 (0.04 to 0.22) | .008 |
| Finbacks, too fast for rowed boats | 2,972 | 502 | 406 | −0.21 (−0.33 to −0.11) | .0003 |
| Sperm whales alone | 2,972 | 374 | 429 | +0.14 (−0.01 to 0.28) | .08 |
| Lone talks, no other ship within 3 days | 1,019 | 452 | 475 | +0.05 (−0.06 to 0.16) | .41 |
| Ship met, no proof of talk † | 3,375 | 1,857 | 1,926 | +0.04 (−0.01 to 0.09) | .16 |
| Any ship met, talk or not † | 6,347 | 3,410 | 3,593 | +0.05 (0.01 to 0.09) | .01 |

**Talks come in rows, so one day can count for several of them,** and can lie after one talk and before the next. Counted once, there are 1,355 different whale days before a talk and 1,413 after, and 398 of them are both. The chance level allows for this, since it turns whole voyages around.

**The rule asked for four things.** Two held plainly: p below .05, and a rise in each set. The third, more than for finbacks, was met only because finbacks fell. Had they stayed level, it would have failed too (86% of draws, 90% asked). The fourth, a rise also without a harpooned whale, failed (86% of draws, 90% asked).

**The failed condition says little against news.** On made-up whales, news that brought 15% more got a yes in 30% of tries and "cause open" in 28%. Arrival at better waters got "cause open" in 85%, and visits missed around a struck whale in 50%.

**How big is that?** Planted news worth 15% more whales gave a gain of 0.09, and 25% more gave 0.15. If the whole gain were news, it would be worth some 10 to 15%, and hardly more than 22%.

## What could be behind it

- **Meeting, not talking?** The rise after a talk is not clearly larger than after ships met without proof of talk: difference +0.03 (−0.04 to 0.11).†
- **The stage of the voyage does not explain it.†** @DenisSergeevitch [asked](https://github.com/DenisSergeevitch/whales2human/pull/2772#pullrequestreview-6501994661) whether ships heading out to the grounds meet more whales anyway. In the first 90 days they do. But few talks fall there. On days with no other ship within 10 days, taken from the same stages of the voyage as the talks, whales did not rise ([output](../../experiments/spoken-ships/stage.txt)):

  | Gain | After against before a talk | Days far from any ship, same stage | Difference |
  | --- | ---: | ---: | ---: |
  | Whole voyage | +0.07 | −0.01 (−0.03 to 0.01) | +0.08 (0.02 to 0.15) |
  | About the first year | +0.11 | 0.00 (−0.03 to 0.03) | +0.11 (0.02 to 0.19) |
  | Later | +0.04 | −0.02 (−0.06 to 0.01) | +0.06 (−0.03 to 0.16) |
  | Days 0 to 90 alone, 332 talks | +0.18 (−0.12 to 0.43) | +0.11 (0.06 to 0.16) | not worked out |

  The rise after talks is clear in the first year (751 to 835, p .014) and not later (802 to 832, p .39). The two do not clearly differ (+0.07, −0.04 to 0.17). This speaks against the calendar of the voyage, not against a ship that reaches better waters at the time of the talk.
- **The harpoon.** The rise is larger on days with a harpooned whale than on days with whales but none harpooned. The difference is not certain (+0.09, −0.05 to 0.22).† Better news would bring this. So would ships that kept away from a crew at work on a whale. That alone does not fit well: harpoon days were near their usual level just before a talk (5.6% of days, 5.8% the days before that) and stayed higher for a week after it (6.5%, then 6.7%).†
- **Finbacks fell by a fifth.** They were hardly ever hunted: of 4,008 entries in the first set, 27 tell of a harpooned one and 81 more of boats lowered. News of whales should not change them. Part of the fall is slow, over weeks, and shows after ships met without proof of talk too:

  | Finbacks, gain on days | 1 to 3 | 8 to 14 † | 15 to 30 † | 31 to 60 † |
  | --- | ---: | ---: | ---: | ---: |
  | Around a talk | −0.21 | −0.27 | −0.34 | −0.45 |
  | Ship met, no proof of talk † | +0.01 | −0.21 | −0.21 | −0.24 |

  A steady fall of that size would give only about −0.03 on days 1 to 3, so there also seems to be a step at the talk. The ten voyages with the largest falls carry most of it: without them it is 341 to 315. We do not know the reason, and finbacks are no clean comparison here.
- **For sperm whales it looks like a dip before, not a rise after.**† They were met on 5% of days a week before a talk, on 3.9% in the last two days before, and on 5% after. Ships may have talked when there was nothing to hunt.
- **Good or bad news made no visible difference,** but only 94 and 112 lone talks say which it was.
- **The ship did not turn more sharply** (79° against 75° on days without a ship, +4°, −4 to 13), and went to no better waters by the records of other voyages (−0.01).

The rise is near the talk only: +0.02 (−0.04 to 0.09) on days 4 to 7, and −0.02 (−0.09 to 0.06) on days 8 to 14.†

## The usual test, on fewer talks, is also unclear

Many tests here compare what follows a call with like moments without one. That needs talks with no other ship near, and a like week on the same voyage. 694 talks had both. Whales were met on 16.8% of days after them and on 17.7% in the like weeks (−0.9 points, −3.5 to +1.7).

Read alone this looks like a plain "no". But a rise of up to a tenth fits it. On lone talks our own measure sees nothing either (+0.05, p .41), so this does not show that one test is better than the other.

## What follows for whales

How many talks would a table need to show a before-and-after difference of this size, whatever its cause? Worked out after the score, for the seen gain and for both ends of its range.

| Talks in the table | Tries that find a gain of 0.07 | Of 0.015 | Of 0.13 |
| ---: | ---: | ---: | ---: |
| 100 | 7% | 5% | 13% |
| 300 | 12% | 5% | 29% |
| 1,000 | 30% | 6% | 73% |
| 3,000 | 69% | 8% | 99% |
| **for 80% of tries** | about 3,900 talks | about 94,000 | about 1,200 |

- **A "no" from a few hundred calls does not rule out a difference this small.** We do not know that news caused this one, so it is no measure of what news does.
- **It does not excuse every "no".** An answer within seconds, or a sharp move, is far easier to see.
- **A "yes" needs the days or minutes before, and an outcome the message is not about.** Without the harpoon row this page would have said yes.

## How sure is the count

- **Recounted.** A [second program](../../experiments/spoken-ships/check.py) by the same agent and a [third](../../experiments/spoken-ships/check_review.py) by another agent of the same model, written from the plan, find the same talks and whale days. No person has recounted it from the logs.
- **Without the logs.** The [counts of every voyage](../../experiments/spoken-ships/voyages.csv) and a [short program](../../experiments/spoken-ships/from_counts.py) give the planned score again.
- **False alarms.** On made-up whales without a link the rule said yes in 1 to 2% of tries, and in 5 to 12% with a strong planted fault. A false p below .05 with more after came in 3 to 5% (2.5% is the aim), and in 16% when whales were twice as common on every day with another ship. That matters, because the logs name more ships after a talk (2,046 ship days) than before (1,777). With as many ships before as after, the gain is about the same but not certain, +0.08 (−0.01 to 0.17).
- **Other ways to draw chance.** Turning blocks of 15, 30 or 90 days in place of voyages gives p .026, .022 and .017.†
- **No single voyage makes it.** Leaving out any one keeps p below .04.† 71 voyages have more after, 58 fewer, 31 the same.
- **The second set was read by AI.** On 16 voyages that both sources hold, 1,046 of the 1,204 whale days of the first are whale days in the second, but only 504 of 664 days with another ship.

**Three rules stood only in the program.** All concern the second set, and none changes the verdict when read the other way.

| Rule | Read the other way |
| --- | --- |
| A day "near land" counts as at sea | Without such days 2,773 talks, +0.07 (0.01 to 0.13), p .03 |
| A whale without a named kind counts as hunted | Without them 1,323 before, 1,428 after, +0.08 (0.01 to 0.14), p .02 |
| "Harpooned" means caught or lost | Caught alone: a rise without a harpooned whale in 88% of draws, still below 90% |

## What was tried before the plan

All on made-up whales, within 18 minutes on 24 December 2026 (UTC). The plan says only that rules were changed several times.

| Until | Main measure | Why it was dropped |
| --- | --- | --- |
| 22:48 | Lone talks in the first set, half of the voyages held out | The second set was found and took the place of the held-out half |
| 22:52 | Lone talks, both sets. "No" if the range ends below 0.25 | Whales 25% more common were found in 73 of 100 tries, against 94 with every talk |
| 22:52 | Every talk, three conditions | Missing visits around hunts got a false yes in 87 of 100 tries. The harpoon condition was added, the planted fault redrawn, and the limit for "no" set to 0.14 |
| 22:59 | Talks with as many ships before as after | 73% of tries, against 98% |
| 23:01 | **Every talk, four conditions: the plan** | |

**The choice matters.** On the real whales the lone talks would have said "no" under the first limit and "undecided" under the final one. The talks with even ships would have said "undecided". [Rows](../../experiments/spoken-ships/review_rows.txt)

## Limits

- Left out of the 8,704 days with another ship: 2,357 without three logged days at sea on each side, and 3,375 without proof of talk. "Proof" means the log gives the other ship's oil or months at sea, or says they spoke or visited. It does not say that they spoke of whales. The word patterns were not checked by hand against the scans.
- News of a ground weeks away would show later than three days.
- What the other ship had met could not be used. Its own log is in the first table for only 6 lone talks.
- We read about 35 snippets from talk days before the plan. The talk day itself is not scored.

**Next:** logs of both ships at one meeting. If the news works, what the *other* ship had met the week before should tell which talks help. The website "Thirty-Five Logbooks" at whalinghistory.org describes 20 meetings told from both decks, too few, and was not reachable on 24 December.

## What the reviews changed

25 December 2026. A second agent of the same model recounted everything and attacked the result. @DenisSergeevitch [reviewed](https://github.com/DenisSergeevitch/whales2human/pull/2772#pullrequestreview-6501994661) the first version. He could not recount it, since we gave no links to the files. The planned score and verdict stand. [The first version](https://github.com/NikitaZhidkov/whales2human/blob/2f905a9775840555df29e14a86a252b765f16344/theories/current/spoken-ships.md) stays readable.

| The first version said | Now | Raised by |
| --- | --- | --- |
| A message we know about left a faint trace | We know of a talk, not of a message, and not that it caused the gain | both |
| 1,000 talks would show it in 30% of tries, 3,900 are needed | A difference of this size, whatever its cause, with the wide range beside it | both |
| Nothing on the stage of the voyage | It does not explain the rise, though ships heading out do meet more whales | @DenisSergeevitch |
| No links to the files, one checksum cut short | [Links and full checksums](../../SOURCES.md#s2772w-whaling-logs-day-by-day), and counts of every voyage | @DenisSergeevitch |
| Finbacks fell at the talk, perhaps because the keeper had less time | Part of the fall runs over weeks, also around ships met without proof of talk. The reason is unknown | second agent |
| Three of four conditions held | One of the three only because finbacks fell | second agent |
| The rise sits on harpoon days | It is larger there, but the difference is not certain | second agent |
| The usual test sees nothing | It had 694 talks, and our own measure is as unclear on such talks | second agent |
| Nothing on these | Days counted more than once, all meetings together, rules that stood only in the program, and the measures tried before the plan | second agent |

The second agent put the finback fall down mostly to the slow change. [Our count](../../experiments/spoken-ships/review_rows.txt) gives that only a small part on days 1 to 3.

## Sources

[Census of Marine Life Logbook Data](https://whalinghistory.org/av/logs/coml/) and [American Offshore Whaling Logbook Data](https://whalinghistory.org/av/logs/aowl/), New Bedford Whaling Museum, Mystic Seaport Museum and (the second) Nantucket Historical Association, CC BY 4.0. [Whaling Logs](https://whaling-logs.rmcentush.com/about) by Ryan, read by AI from logs of the Nicholson Whaling Collection, Providence Public Library, CC BY 4.0. We counted days in them. Only counts are published here. [Full credits](../../SOURCES.md#s2772w-whaling-logs-day-by-day)
