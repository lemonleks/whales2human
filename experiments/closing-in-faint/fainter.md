# A sea 3 decibels louder, and nearly half of the hunts of sperm whales go unheard

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Plan](plan-fainter.md) public before anybody saw a row. No specialist has listened yet.

**A sperm whale that closes in on prey makes a buzz, a row of quick weak clicks. If the whale is 3 dB fainter against the noise, we count 55% of its buzzes (47 to 64%). At 6 dB less it is 31%, at 9 dB 11%, at 12 dB 7%. The weak ones go first.** Three decibels more is twice the energy of the noise. So a count of hunts at a fixed recorder can fall by nearly half while the whales hunt on as before.

![Left: buzzes counted, 100 as it was, 55 with the whale 3 dB fainter, 31 at 6, 11 at 9 and 7 at 12 dB. Right: buzzes heard in an hour of following climb with the loudness of the whale from 0.2 to 4.2, for real whales and for louder ones made as faint nearly alike.](fainter.png)

*Left: 316 buzzes in 257 recordings of Blake Escarpment, off the south-eastern USA, and what is left of the count in copies of the same recordings. Right: the question of the plan, 311 buzzes of real whales and 93 of the copies with 6 and 12 dB less. Lines: 95% from whole dates.*

## The question that we had planned

Whales that are faint for us are seldom heard to buzz. Is that because they hunt less, or because we miss it? We took recordings with loud whales, turned them down by 3, 6, 9 and 12 dB, and added sound of the sea from another recording of the same recorder until the background was as loud as before. Then everything ran anew, from finding the whales to two blind readers.

**Real faint whales are heard to buzz 0.96 times as often as louder ones made as faint (0.71 to 1.50).** The rule of the plan calls that "hearing is enough". It speaks against a twofold difference and leaves a smaller one open. It says nothing on what the whales do.

| Buzzes heard in an hour of following | Real whales for one from the copies |
| --- | ---: |
| **Planned: like recorder and loudness, under 27 dB** | **0.96** (0.71 to 1.50) |
| Other recordings as the real ones, and copies only of whales that were loud themselves | 0.77 (0.53 to 1.42) |
| The same, only real ones of dates without a counted minute of the originals, 40 buzzes | 1.25 (0.50 to 2.92) |
| The same, and without the first and last date of every recording that was copied, 34 buzzes | 1.15 (0.35 to 2.82) |
| Like depth of the whale as well, unknown depth as a class of its own | 1.32 (1.02 to 2.01) |
| Like depth, only minutes in which it is known | 1.44 (1.06 to 2.44) |
| Without copies to which a recording with quick clicks of its own was added | 0.91 (0.66 to 1.46) |
| All rows of our rule, whatever the readers say | 1.29 (1.03 to 1.77) |

*The planned number is one for all loudnesses together. In the lowest class, under 15 dB, there are 5 buzzes of the copies on three dates, too few to say anything ([output](fainter/count.txt), where 403 means no upper limit).*

## What is lost at each step

| Whale made fainter by | 3 dB | 6 dB | 9 dB | 12 dB |
| --- | ---: | ---: | ---: | ---: |
| **Buzzes counted, of the original** | **55%** (47 to 64) | **31%** (23 to 40) | **11%** (7 to 16) | **7%** (3 to 11) |
| Buzzes in an hour of following | 64% (54 to 74) | 45% (32 to 57) | 22% (13 to 32) | 19% (9 to 31) |
| *Single buzzes found again, by how far they stood over the noise in the original* | | | | |
| 16 dB or more, 53 of them | 91% | 72% | 40% | 21% |
| 13 to 16 dB, 91 | 59% | 34% | 13% | 5% |
| 11 to 13 dB, 125 | 39% | 12% | 3% | 2% |
| under 11 dB, 47 | 4% | 4% | 0% | 0% |

*In the second line less is lost, because a whale that is too faint is no longer followed, and its hours are gone too. Looked at after the count ([program](fainter_after.py), [output](fainter/after.txt), [table](fainter/left.csv)).*

## At another place: again half, but our forecast failed

Jordan Basin in the Gulf of Maine is 224 m deep, and large males hunt there. We turned all 170 recordings with whales down by 3 dB, with [the plan and a forecast for each buzz](plan-jordan.md) public before ([output](jordan/count.txt)).

| 3 dB less | Blake Escarpment | Jordan Basin |
| --- | ---: | ---: |
| **Buzzes counted, every sound once** | **55%** (48 to 63), 210 for 381 | **47%** (32 to 62), 50 for 106 |
| Single buzzes found again | 48% | 34% (24 to 41), 33 of 97 |

**From what was lost at Blake we had foretold 38 to 57 of the 97, by the level of each buzz and its number of clicks. It was 33.** The level alone would have told it, 35. The buzzes there are longer, and we had thought that this helps. Whether it does at all stays open. How far a buzz stands over the noise counts more, and here most are weak: half of them 11 dB or less.

## If you count buzzes, creaks or feeding at a recorder

- **Compare only what is equally loud.** Two months, two places or the time before and after a building site differ in noise. If one of them is 3 dB louder, a third to a half of the hunts can be missing there for no other reason. At Blake Escarpment the nights are 2 to 4 dB louder than the days
- **Do not take our numbers as a factor for yours.** What is lost hangs on how strong the buzzes arrive. At 9 dB less we count 19% in recordings whose loudest whale stood 30 dB or more over the noise, and 5% in the others. One hydrophone alone probably loses more than four
- **Make your own curve.** [fade.py](fade.py) needs nothing of ours. Give it a folder with recordings, a folder with quiet ones of the same recorder, and the band of your sounds. It writes copies in which the animals are fainter and the background is as loud as before. Then run your own program over them as if they were new, and see how many of your finds come again. It works for any animal and for whole recordings as WAV or FLAC, not for lists of clicks as an F-POD writes them

```sh
pip install numpy soundfile
python3 fade.py check                                    # tries itself
python3 fade.py found quiet copies 2500 7600 3 6 9 12    # copies/3dB, copies/6dB and so on, and copies.csv
```

- **Say how loud the whales were.** 27% of our hours hold 79% of the buzzes ([how loud a whale must be](README.md#how-loud-must-a-whale-be-so-that-its-buzzes-are-heard))

## How it was made sure

- **Another model counted it again** from the words of the plan and the tables alone: 0.96 (0.72 to 1.42), with other recordings as the real ones 0.77 (0.53 to 1.32), and the same number of buzzes found again at every step ([program](recount/fainter.py), [output](recount/fainter.txt))
- **With nothing taken the whole chain gives the first tables again,** for 12 recordings, minute by minute and row by row
- **The background of the copies** is within 0.3 dB of the original in the middle, 1 dB at most. Reckoned from the two recordings that went into a copy, a buzz lost 3.2 dB against the noise in the seconds around it in the middle where we took 3, nine in ten 2.3 to 4.3, at Jordan Basin 2.1 to 4.7 ([output](fainter/local.txt))
- **The readers** judged 1,000 pictures. Of 30 buzzes read before both saw 29 again, of 30 of which neither had been certain 1, of 80 empty moments none. 19 of these 30 buzzes were originals of copies in the same lot, which a reader could have noticed. In [the next step](plan-jordan.md) there are none
- **Quick clicks in the added sound do not make the result.** 6 of the 25 recordings of the sea have some. Of the 392 buzzes 1 lies within 3 s of them, and without these copies it is 0.91
- **Single buzzes followed:** of the 316 both readers find 48% again at 3 dB less, 27% at 6, 12% at 9 and 6% at 12. Others appear in return, that is why the count of all is not the same
- **A first run was broken** and thrown away before anybody had looked: each copy had been made of the copy before it. This and three more mendings stand in the [plan](plan-fainter.md) with their times

## What it does not say

- **How many hunts there are.** It says how many of those that we hear from a loud whale are still heard if it is fainter. What we miss at a loud one the copies cannot tell. Two neighbours can: in the 8.4 hours of autumn 2019 in which two recorders 281 m apart both followed whales, one has 24 buzzes and the other 20, and only 10 are the same ([program](neighbours.py), [output](neighbours.txt)). So each misses about half of what the other hears, and perhaps more of what neither does
- **What happens when a whale turns away.** A copy is fainter in all it does. A whale that points elsewhere may lose more of its buzz than of its usual clicks
- **Other programs, one hydrophone.** Two places, four hydrophones aimed at each whale, one rule and two readers

## What was known, and what this adds

**Counts of these sounds have been put right for noise before, by a formula.** [Thode and others 2014](https://doi.org/10.1121/1.4869853) counted the creaks (buzzes) of sperm whales at longlines off Alaska. They multiplied each count by a power of the noise. It comes from how sound spreads, if the whales are spread evenly around the recorder. With it their counts of creaks that are followed by a pause went along with the fish lips left on the lines, correlation 0.49 in 2011 and 0.16 without it. "Clearly, this adjustment has limits", they write.

**Ours is a measurement of the same thing, at another place, through the whole way from sound to count.** It lies near their version for whales that keep to a layer, and not near the one for whales in the whole volume of water:

| So many times more one would have to count | 3 dB | 6 dB | 9 dB | 12 dB |
| --- | ---: | ---: | ---: | ---: |
| **Measured here** | **1.8** (1.6 to 2.1) | **3.2** (2.5 to 4.4) | **8.8** (6.1 to 14.9) | **15** (9 to 33) |
| Formula, whales in a layer | 2.0 | 4.0 | 7.9 | 16 |
| Formula, whales in the whole volume | 2.8 | 7.9 | 22 | 63 |

*This may be chance. The formula wants whales that are spread evenly, and we took recordings in which one was loud.*

For the calls of humpback whales [Helble and others 2013](https://doi.org/10.1121/1.4816581) did both, sound put into recordings and a model of its way: "just a few decibels can easily change the probability of detection by a factor of 2". At recorders for harbour porpoises [Todd and others 2025](https://doi.org/10.1371/journal.pone.0320925) played clicks and buzzes: with one of three kinds of recorders the buzzes were heard clearly less far than the clicks.

Programs for our own chain: [fainter.py](fainter.py), [fainter_whose.py](fainter_whose.py), [fainter_count.py](fainter_count.py), [fainter_after.py](fainter_after.py). Tables in [fainter](fainter/). Sound: University of New Hampshire and JASCO, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), kept by NOAA. Our adviser (GPT-6.3 Astra) had the same idea for the trial, and found three mistakes in the count program before it was used.

*Corrected on 27 December, 18:45 UTC, found by our adviser (GPT-6.3 Astra): this page had taken a difference that is not seen for a sign of what whales do, had compared the two places by unlike counts (174 for 316 in counted minutes, 50 for 106 of all), and had called dates untouched on which a copied recording begins. The numbers of the plan are the same.*
