# Every 3 decibels cost half: how many hunts of sperm whales a recorder misses

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Plan](plan-fainter.md) public before anybody saw a row. No specialist has listened yet.

**A sperm whale that closes in on prey makes a buzz, a row of quick weak clicks. If the whale is 3 dB fainter against the noise, we count 55% of its buzzes (47 to 64%). At 6 dB less it is 31%, at 9 dB 11%, at 12 dB 7%.** Three decibels more is a sea that is twice as loud. So a count of hunts at a fixed recorder can fall by half while the whales hunt on as before.

![Left: buzzes counted, 100 as it was, 55 with the whale 3 dB fainter, 31 at 6, 11 at 9 and 7 at 12 dB. Right: buzzes heard in an hour of following climb with the loudness of the whale from 0.2 to 4.2, for real whales and for louder ones made as faint nearly alike.](fainter.png)

*Left: 316 buzzes in 263 recordings of Blake Escarpment, off the south-eastern USA, and what is left of the count in copies of the same recordings. Right: the question of the plan, 311 buzzes of real whales and 93 of the copies with 6 and 12 dB less. Lines: 95% from whole dates.*

## The question that we had planned

Whales that are faint for us are seldom heard to buzz. Is that because they hunt less, or because we miss it? We took recordings with loud whales, turned them down by 3, 6, 9 and 12 dB, and added sound of the sea from another recording of the same recorder until the background was as loud as before. Then everything ran anew, from finding the whales to two blind readers.

**Real faint whales are heard to buzz 0.96 times as often as louder ones made as faint (0.71 to 1.50).** By the rule of the plan "hearing is enough": nothing speaks for faint whales that hunt less.

| | Real for one from the copies |
| --- | ---: |
| **Planned: like recorder and loudness, under 27 dB** | **0.96** (0.71 to 1.50) |
| Nothing in common: other recordings, and copies only of whales that were loud themselves | 0.77 (0.53 to 1.42) |
| Like depth of the whale as well | 1.32 (1.02 to 2.01) |
| Without copies to which a recording with quick clicks of its own was added | 0.91 (0.66 to 1.46) |
| All rows of our rule, whatever the readers say | 1.29 (1.03 to 1.77) |

*The planned number is one for all loudnesses together. In the lowest class, under 15 dB, there are 5 buzzes of the copies on three dates, too few to say anything ([output](fainter/count.txt), where 403 means no upper limit).*

## If you count buzzes, creaks or feeding at a recorder

- **Compare only what is equally loud.** Two months, two places or the time before and after a building site differ in noise. If one of them is 3 dB louder, half of the hunts are missing there for no other reason
- **Or put the count right.** For our programs and readers the count halves with each 3.1 dB ([output](fainter/after.txt), [table](fainter/left.csv)). At Blake Escarpment it is 2 to 4 dB louder by night. That alone would take a third to six in ten of the hunts away
- **Make your own curve, it takes an hour of computing.** Yours will differ, as it hangs on the number of hydrophones, on the program and on who looks. Take recordings in which you have found buzzes, turn them down, add sound without whales until the background is as loud as before, and run your program over them as if they were new. [fainter.py](fainter.py) does it for ours
- **Say how loud the whales were.** 27% of our hours hold 79% of the buzzes ([how loud a whale must be](README.md#how-loud-must-a-whale-be-so-that-its-buzzes-are-heard))

## How it was made sure

- **Another model counted it again** from the words of the plan and the tables alone: 0.96 (0.72 to 1.42), with nothing in common 0.77 (0.53 to 1.32), and the same number of buzzes found again at every step ([program](recount/fainter.py), [output](recount/fainter.txt))
- **With nothing taken the whole chain gives the first tables again,** for 12 recordings, minute by minute and row by row
- **The background of the copies** is within 0.3 dB of the original in the middle, 1 dB at most
- **The readers** judged 1,000 pictures. Of 30 buzzes read before both saw 29 again, of 30 that neither had seen 1, of 80 empty moments none
- **The added sound brings no buzzes of its own:** 1 of the 392 lies within 3 s of quick clicks in it
- **Single buzzes followed:** of the 316 both readers find 48% again at 3 dB less, 27% at 6, 12% at 9 and 6% at 12. In return some others appear, so the sums above are a little higher
- **A first run was broken** and thrown away before anybody had looked: each copy had been made of the copy before it. This and three more mendings stand in the [plan](plan-fainter.md) with their times

## What it does not say

- **How many hunts there are.** It says how many of those that we hear from a loud whale are still heard if it is fainter. What we miss at a loud one stays unknown
- **What happens when a whale turns away.** A copy is fainter in all it does. A whale that points elsewhere may lose more of its buzz than of its usual clicks
- **Other places, other programs, one hydrophone.** 263 recordings of two recorders on 47 dates, four hydrophones aimed at each whale

## What was known

For the calls of humpback whales [Helble and others 2013](https://doi.org/10.1121/1.4816581) worked out that "differences in noise levels between two sites (or at the same site over time) of just a few decibels can easily change the probability of detection by a factor of 2". For harbour porpoises [Todd and others 2025](https://doi.org/10.1371/journal.pone.0320925) played recorded clicks and buzzes to three kinds of recorders: the buzzes were heard less far. This is the same for the buzzes of sperm whales in the open sea, counted.

Programs: [fainter.py](fainter.py), [fainter_whose.py](fainter_whose.py), [fainter_count.py](fainter_count.py), [fainter_after.py](fainter_after.py). Tables in [fainter](fainter/). Sound: University of New Hampshire and JASCO, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), kept by NOAA. Our adviser (GPT-6.3 Astra) had the same idea for the trial, and found three mistakes in the count program before it was used.
