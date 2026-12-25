# Plan: does a hunting whale's beat keep step with another whale's slow clicks?

Written on 24 December 2026, before the hunting clicks of any whale were compared with the slow clicks of its own recording. Owner @maxim-k, with Claude Code (Claude Opus 5.6). Program: [beat.py](beat.py). Self-check: [check.py](check.py).

## Question

A hunting sperm whale clicks about twice a second. Some males also make *slow clicks*: loud ones, one every 5 to 8 seconds, thought to be a signal to other whales. When a male makes a row of them while another whale hunts, **does the hunter's next click come a little later or sooner after each slow click, or does the hunter fall silent for a moment?**

- **Yes:** what one whale does moves the next click of another within seconds. That would be the first listener's reaction in this project.
- **No:** the hunting beat goes on as if nothing was heard, within a stated limit.

**We expect a no.** Air guns do not move the beat ([T-2565](../../discoveries/air-guns.md)), and hunting goes on when slow clicks begin ([T-2038](../../discoveries/slow-click-listeners.md)).

## Why this test can tell listening from a shared place

Whales that hunt together share food, depth, course and the hour. So one foretells another without any listening, and most of our tests struggle with that. Here a shared place cannot help: food and the hour do not come and go every six seconds in step with another whale's clicks.

| If | then |
| --- | --- |
| the hunter reacts to each slow click | its intervals change at one moment of the slow-click cycle, again and again |
| the two only share place and hour | its intervals lie evenly over the cycle, as they do with slow clicks of another day laid over them |
| the slow click hides or adds clicks in our detector | the change lies in the second after the slow click reaches the *recorder* ([check of a yes](#if-the-answer-is-yes)) |

## Nearest work and shared recordings

| Neighbour | What it found | What is different here |
| --- | --- | --- |
| [T-2565](../../discoveries/air-guns.md) @lemonleks | Hunting whales off Canada do not click 8 ms later after each air-gun shot, nor pause after one in 20. Its page asks for this test: "another whale's slow clicks in place of the shots" | **The closest result.** We take over its question and the form of its rule. The sound now comes from a whale. No shared recording |
| [T-2038](../../discoveries/slow-click-listeners.md) @abarsegov | In the minute after a row begins, listeners click as much as in the minute before, −1.0 points (−2.7 to +0.5), and at the same pace. [#2773](https://github.com/DenisSergeevitch/whales2human/pull/2773) corrects how small a silence it could see | **The same recordings, rows and listeners.** It averages over a minute. A shift after every slow click would not show there |
| [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105), [T-2748](../../theories/current/slow-two-ways.md) | Whether clicking goes on in the 15 s after a row begins, and whether an average hides opposite changes | Same tables. Only the first slow click of a row is used |
| [T-1171](../../theories/current/side-by-side.md), [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) @yesetsissenov | One hunting whale's click moves another's by less than about 4 ms off Hawaii. A frozen plan asks the same at our recorder | Hunting clicks against hunting clicks. We do not score that |
| [T-1439](../../theories/current/male-slow-clicks.md) @meowfield | Off Norway, 16 cases, inconclusive | Other place, and the number of clicks in 20 s |

## Recordings

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks): four-channel recordings of the Northeast Channel, at the entrance to the Gulf of Maine, by the University of New Hampshire and JASCO Applied Sciences. T-2038 lists 890 recordings with a row of slow clicks. We take those in which a listed listener has 15 hunting clicks or more during a row.

| | Recordings | Rows with a listener, by the tables |
| --- | ---: | ---: |
| 2023 (AMAR700) | 188 | 340 |
| 2022 (AMAR511) | 211 | 341 |
| 2024 to 2025 (AMAR370) | 163 | 268 |

- **2023 chose the rules**, and only with slow clicks of *another day* laid over the hunting clicks. Nobody has compared the real pairs, so 2023 also counts in the test.
- **2022 and 2024 to 2025** are fetched after this plan is public.
- **Not new recordings.** T-2038, T-2122, T-2619 and others used them. The question is new, and so is every number it needs: no table in this repository holds the times of these clicks.

## Every step

1. **Clicks and directions:** the published programs `slow.py` and `lander.py`, unchanged, with the published `array.json`.
2. **Slow clicks:** those of a published row, by its own rule: short, mostly below 4 kHz, alone in their direction for 2.5 s. At least four must be found again. Where one is missing, the beat of its row fills it in.
3. **Hunting clicks:** all within 6 degrees of the published direction of the listener, 15 degrees or more from the row. Clicks less than 0.2 s apart are one, the first within 6 dB of the strongest.
4. **Case:** one row and one listener with 15 hunting clicks or more between its first and last slow click.
5. **Late or early:** the logarithm of every interval over the median of its two neighbours on each side. Only intervals of 0.25 to 1.6 s count as neighbours. A value beyond ±0.15 is a lost or a foreign click and is left out, about 30% of them.
6. **Pause:** an interval more than 3.5 times and less than 12 times the median of its neighbours. So two lost clicks are no pause. It stands at the click that begins it.
7. **Place in the cycle:** 0 at a slow click, 1 at the next, as they reach the recorder. We do not know how far the two whales are apart, so we do not know when a slow click reaches the hunter. But the extra way hardly changes within a minute. So we ask only whether something happens **at the same moment of the cycle, whichever it is**.
8. **Score of a case:** the values are put on one scale (mean 0, spread 1, cut at 3). Over the first 8 harmonics of the cycle for the delay and 4 for the pause, the squared size of their sum less what the same values in random order give. Later and sooner count the same.
9. **Deaf partners:** the same hunting clicks with the slow clicks of 400 rows of other days, drawn from the same season set and laid from the same beginning. The mean of these scores is taken off. This keeps the hunter's own rhythm.
10. **Score:** the sum over all cases, for each hunting click. The error comes from leaving out each calendar week in turn.

## Rule

Two scores, delay and pause. Each has a one-sided limit of 1.25% (2.24 errors), as in T-2565.

- **Yes:** the score lies more than 2.24 errors above 0, and at most 1.25% of the 400 deaf sums are as high.
- **No:** the planted reaction adds more than the real slow clicks did, by more than 2.24 errors, and the planted reaction itself lies more than 2.24 errors above 0. The planted reaction is made in the same real cases, on top of what is there.
- **Undecided** otherwise, or if both are true for one score.

**Verdict:** yes if a score says yes and passes the check below. No if both say no. If only one says no, we say which. **No verdict** with fewer than 300 cases or 25 weeks.

**The planted reaction**, the smallest we care about: after every slow click the next hunting click and all later ones come **20 ms later**, 4% of the usual interval and about as much as it changes from one click to the next anyway. Or the whale falls silent for 1.5 to 5 s after **one slow click in four**. It comes at a lag of 0 to 10 s that is steady in a case. It is planted in three of four cases, because T-2038 found that up to a quarter of its rows may be chance rows.

### If the answer is yes

A loud slow click could hide or add clicks at the recorder. So a yes must stay above 1.96 errors without the second in which that could happen. For the delay we leave out every interval that touches the time from 0.1 s before to 1.0 s after a slow click *reaches the recorder*, for the pause every click from 1 s before to 1 s after. The deaf partners lose the same ones. If a yes does not hold, that score is undecided.

### Also reported, without a vote

Each season alone; 2022 and 2024 to 2025 without 2023; the louder half of the rows; rows of eight slow clicks or more; without the week that adds most; which other sizes of the planted reaction the numbers exclude; the change of the interval in every half second after a slow click reaches the recorder.

## What could this study detect?

Each line: 40 made-up studies of 900 cases, each drawn from the 168 cases of 2023 that were ready on 24 December, with the slow clicks of another day laid over the hunting clicks. So nothing is there but what we plant. The whole rule is run every time. The share of studies with each answer:

| What we plant in three of four cases | Delay: yes | after the check | no | Pause: yes | after the check | no |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| nothing | 2% | 0% | **88%** | 0% | 0% | **88%** |
| 10 ms later | 15% | 15% | 45% | 0% | 0% | 82% |
| **20 ms later** | **85%** | 70% | 0% | 0% | 0% | 78% |
| **20 ms sooner** | **88%** | 72% | 0% | 0% | 0% | 88% |
| 30 ms later | 100% | 100% | 0% | 0% | 0% | 85% |
| 20 ms later, but the moment wanders by 0.5 s (one SD) | 2% | 2% | 52% | 0% | 0% | 85% |
| silent after one slow click in 10 | 0% | 0% | 82% | 5% | 2% | 48% |
| **silent after one in 4** | 0% | 0% | 80% | **88%** | 48% | 2% |
| silent after one in 3 | 0% | 0% | 68% | 100% | 92% | 0% |

Output: [development.txt](development.txt). What it means:

- **If nothing happens** we get a no in 88% of the studies for either score, and a false yes in at most one of 40.
- **If a reaction as large as the planted one happens** we get a yes in about nine of ten, and a false no in at most one of 40.
- **A yes is weaker after the check,** above all for pauses. Then the likely answer is "undecided", and new recordings would be needed.
- **10 ms or one pause in ten** can end either way. A no to 20 ms does not exclude them.
- **The moment must be steady.** A reaction that comes now half a second earlier, now later, is mostly missed, and half of such studies say no. So a no holds only for reactions at a steady moment after the slow click.
- **The real test may have fewer weeks and more alike cases** than these studies. The 900 cases are a guess from 1.6 cases a recording.

## What it cannot show

- **Whales that stopped.** A listener that falls silent for good, or leaves, gives no intervals. T-2038 covers that for the first minute.
- **One reaction in a row,** or one that comes at a different moment each time.
- **Whether the hunter heard the slow click.** Nobody measured that. The recorder hears both, and slow clicks are thought to carry for tens of kilometres.
- **Who the whales are.** A direction is not a name. The same males may come back.
- **Other reactions:** turning, diving, sounds of other kinds.
- One place, 2022 to 2025.

## After the score

A second program is written from this text alone by an agent that has not seen ours, and it is run on the same click tables. Anything we look at after the score is labelled as such.

## Spelled out before the score

Added on 24 December 2026, before any real pair was scored. The agent who wrote the second program listed 30 places where this text left a choice. Below is what [beat.py](beat.py) does. **Nothing in it was changed.** The second program keeps its own choices, so that a result that hangs on one of them would show. In 2023 the first finds 291 cases, the second 290.

| Place | What beat.py does | What the second program does |
| --- | --- | --- |
| Slow clicks | Within 6 degrees of the published direction, inside the published row ± 0.02 s. Missing ends are not added | Within 4 degrees, ± 0.1 s, missing ends are added |
| Filling | A gap of D seconds is cut into D / (usual gap of the row) equal parts, rounded, at least one | The same |
| Hunting clicks | A group is all clicks within 0.2 s of its first. Clicks up to 8 s before and after the row are kept for the neighbours | Each click within 0.2 s of the one before joins. The whole recording is kept |
| Neighbours | At least two of the four must be usual intervals | The same |
| Where a value stands | At the click that begins the interval, for delay and pause | The delay at the click that ends it |
| Scale | Mean 0 and spread 1 in a case, cut at 3, then mean 0 again | Without the last step |
| Too little in a case | Fewer than 10 values, or no pause at all: the case counts nothing for that score | It counts zero, and its clicks stay in the sum |
| Deaf partners | For each case 400 draws with replacement from the slow clicks of all cases of other days, all scored seasons together. A row that is too short goes on with gaps drawn from its own | For each row, from the same season. A short row is repeated |
| Weeks | Begin on Monday | Begin on Thursday |
| Planted reaction | Each case has it with a chance of 0.75. One lag for a case, even between 0 and 10 s. Delay and pause are planted apart from each other | The same |
| "Adds more than the real slow clicks did" | (Planted score − real score) − real score. Its error is the root of the sum of both squared errors | The same difference, with its own error from leaving out weeks |
| Two answers for one score | Undecided | The same |

**If the two programs differ in the verdict, the answer is undecided.**
