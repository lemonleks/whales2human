# How far can one trust a mark, and a spacing?

30 December 2026, @lemonleks. The controls of [the table of all days off Oregon](README.md). `python3 facts.py` works out the numbers from the tables ([output](facts.txt)), except where a page is named.

**In one sentence: we know what the program and two AI models find alike, and we do not know how many marks are sperm whales.** No person has listened to them. The only test against a person was not passed.

## A mark

| Asked | Answer |
| --- | --- |
| **A person,** April 2018, 1,510 recordings, by [a plan that was public before](../oregon-seasons/analyst.md). **Two of its three aims were missed** | Marked: 213 of 215 with sperm whales, 287 of 900 with the label "Vocalizations Absent", 39 of 175 with dolphins, 9 of 20 with a ship. If a file stands for those it was drawn from, the person had marked sperm whales in about 13 of 100 recordings that the rule marks. This is how far the two agree, and not how often the rule is right |
| **Two AI models,** each with a picture of 20 seconds and not a word on what it is | Of the 742 marked recordings both say sperm whale for 337, one of them for 140. Of 130 quiet ones that are not marked both say so for none, of 112 with knocking or many clicks for 6 |
| **The same two models, all pictures cut alike.** Above, a picture of a marked recording shows the loudest train that the program found, any other one the 20 seconds with most of the 40 loudest sounds. So it hangs on the answer. Here both are cut as if there were no train | Of 60 marked recordings both say sperm whale for 38, one of them for 5. Of 60 others both for 1. On the first pictures of the same 60 marked ones both had said it for 26 |
| **A second hydrophone beside it,** in 1,113 recordings of 2023 and 2024 ([T-1778](../oregon-pair/README.md)) | This one alone marks 269. The two together find a train in 268 of these, and in 116 more, 38 of them recordings in which this one alone took the sound for knocking. One of the two is the same, so this is no independent proof |
| **Eight loud trains of clicks from 2024, laid into the sound** at four levels, in 18 parts of a year from 2015 to 2023 | Found: 46 to 68% in a part of a year over all levels, 71 to 94% of the loudest, 15 to 42% of the faintest. The last two deployments, 820 recordings, were not tested so |
| **Ships that pass alone,** the five minutes of the passage against the hours before and after, by [a plan that was public before](https://github.com/lemonleks/whales2human/blob/research/oregon-ships/experiments/oregon-ships/plan.md) | **Not answered.** In 320 days of 2018 the radio of ships ([Marine Cadastre](../../SOURCES.md#s3158n-ships-near-the-recorders)) shows 15 such passages within 3 km, and 40 were asked. No mark was looked at. Whoever sets the table beside ship tracks has to ask this first |

The models are GPT-6.3 Astra and Claude Fable 5.2. They check what they are shown, and not the whole five minutes. They were told that ships give no rows of clicks, and that is not so, so a ship may have passed with both of them. Their answers: [`days-judged.csv`](days-judged.csv), [`alike.csv`](alike.csv) and the tables of the folders beside.

## A spacing

A click of a sperm whale is a series of pulses. We take the most prominent peak of the mean cepstrum of the loud clicks of a train, that is the delay that repeats most clearly inside them. There is a spacing if the peaks for all of these clicks, the odd and the even ones lie within 0.08 ms ([`pulses.py`](../oregon-seasons/pulses.py)). It takes 16 clicks that are 12 dB louder than the sound just before them. Below, a spacing is always one of 5 to 10 ms.

| Asked | Answer |
| --- | --- |
| **The person's table of April 2018** ([page](../oregon-seasons/analyst.md)) | Of 100 recordings with a spacing the person had marked about 39 with sperm whales, if a file stands for those it was drawn from. This too is agreement, and not how often a spacing is right |
| **The two models** | Both say sperm whale for 180 of the 236 recordings. In 146 of these the train that they saw has the spacing itself |
| **The two hydrophones together** ([T-4927](../oregon-lengths/README.md)) | 49 marked recordings are also in the tables of spacings there. 26 have a spacing here, and 24 of these the same there, within 0.08 ms. Six have one there and none here. The two that differ: 18 July 2024 at 08:00, 8.9 here and 8.5 ms there, and 22 July at 07:20, 8.5 and 2.9 ms |
| **Other loud sounds,** the 40 loudest of 60 recordings that the program takes for knocking of the station ([`knocks.csv`](knocks.csv)) | Twelve recordings have enough loud ones: five give 2.0 to 3.0 ms, four no spacing, and three 7.6 to 8.5 ms. These three also hold trains that pass the rule, and we did not set the knocks apart from them |
| **The sound between the clicks,** 60 ms before each loud click and 60, 120, 200 and 300 ms after it, without places that hold another loud click ([`between.csv`](between.csv)) | A hum that goes on could show the same peak there. We take the strongest peak from eight windows or more, and do not ask odd and even ones to agree. Of 324 trains with a spacing 70 have such a peak within 0.08 ms in one of the five places or more, 22%. With the spacings mixed among trains of the same instrument and month it would be 13%. An echo of a click carries its spacing, too, so this does not say that the 70 are false. Recordings with at least one train that has it in no place that we could measure: 157 from March to July, 23 from September to February. For four trains the place before the click could not be measured |

**What would settle it:** somebody who knows the clicks of sperm whales listens to marked recordings, near a marked encounter and far from any. And the same rule on a hydrophone where sperm whales hardly ever are.
