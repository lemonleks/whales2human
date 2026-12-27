# Does a model that hears sound hear these buzzes?

Written on 27 December 2026, 18:44 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the count.

**Why.** The [807 likely buzzes](../../../tools/whale-buzzes.md) of [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) were judged by two AI models from lists of clicks: when our program picked out a click, and how loud it was. Neither of them heard the sound. @lemonleks asked why no model with ears does it. GPT-6.3 Astra takes sound as it is.

**What it hears** ([moments.py](moments.py), [moments.csv](moments.csv)). 3,028 sounds of 12 s:

- **All 2,222 rows of the table**
- **806 empty moments,** one for each likely buzz but one: the same track in the same recording, with its usual clicks, and no row of quick clicks in any beam from 3 s before to 3 s after. For 74 of these tracks the table names no whale, and for 16 one that lies on another side (71 and 14 of the 777 that count)

All are made in the same way ([listen.py](../by-ear/listen.py)): four hydrophones added up towards the place, 2.5 to 7.6 kHz, the noise equally loud at all frequencies and in all sounds, loud clicks cut off. A row begins between seconds 2 and 9 of its sound, by lot, and near the ends of a recording between 0 and 11.7 (59 rows, 56 of the 2,102 that count).

**What it is asked** ([ear.py](ear.py)): is there a buzz in this sound, and from which second to which? Each sound goes into a new session, without a name, without examples and without tools. The model is not told where to listen, how many sounds have a buzz, or what the readers had said.

**A buzz is heard at the place** if one that the model names overlaps the row, half a second more on both sides. In an empty moment the same seconds count as in the row of its pair. So the empty moments show how often it hits the place by chance.

**What counts.** One row stands for each sound, also if it is in the table in two beams, and which one is fixed here before any answer (column `stands`): 778 likely buzzes, 777 of them with their empty moment, 944 rows between, 380 that both readers call none. If a sound was in the pilot, none of its beams counts. The likely buzzes come from 91 dates of a place.

**The rule,** for the likely buzzes. 95% ranges from draws of whole dates of a place:

- **The ear agrees,** if it hears a buzz at the place in more than half of them, with the whole range, and the range lies above that of the empty moments
- **It speaks against the table,** if it says "no buzz" in more than half of them, with the whole range
- **Else it is open**

Whatever it says goes into the page of the table with its numbers, and what it hears in each row becomes a column. If it speaks against the table, that stands in the first lines.

*Made stricter at 18:49 UTC, when 41 answers had come in and nobody had looked at one.* Our adviser found that a listener who hears no buzz at all would pass this rule: who says "a buzz from second 4 to 8" whenever the last four seconds are quieter than the first three hits the place in 67% of the likely buzzes and in 45% of the empty moments, because the loud clicks stop in a buzz, and because so long a stretch nearly always touches the row. So a second condition: **the model must name the second at which the buzz begins.** Within 1 s of the mark counts. The marks lie by lot, so the same answers are held against the marks of all others as well, and that is chance. The ear agrees only if it names the beginning at least 25 points more often than that, with the whole range. What the listener that hears nothing gets stands beside it. In the pilot the model named it in 23 of 29, 58 points more often than for the marks of the others (44 to 69).

**Also given, without a verdict:** the rows between and those that both readers call none. By the two readers' words. By loudness. For firm rows and others. The pairs. How well the times that it names follow the marks, which it does not know. 200 sounds a second time.

**A reckoning, no proof.** If a share p of the likely buzzes are real, the model hears at most p of them and as many of the rest as it hears where there is none. So p is at least (heard − false) / (1 − false), with the false ones from the empty moments, and from the rows that both readers call none, which are more alike. This holds only if what is no buzz among the likely ones is taken for one no more often than there. Neither comparison shows that.

**The pilot** had 84 of these sounds in this form, which do not count, most of them drawn from dates that the [page for people](../by-ear/plan.md) does not use. It heard a buzz at the place in 25 of 29 likely buzzes, 2 of 19 rows that both readers call none, and 4 of 28 empty moments ([output](pilot-astra.txt)). Before, we had tried three other forms on 48 of these rows: with three examples and little or more thinking, and without examples, each time with the question of the page for people, "between seconds 3 and 8". They gave 18, 19 and 19 of 24 likely buzzes and 2, 1 and 3 of 16 rows that both call none. We took the form that tells the model least. In these three trials we had not checked which model had answered: the program that asks takes another one, without a word, if the one that it should ask is busy. In the 84 and in the count each answer carries the name of the model, and others are thrown away.

**An empty moment is not surely empty.** In the pilot we looked at the pictures of the five in which the model hears a buzz. In two there is a faint one where it says, and our program had missed it. So what counts as false here is partly right, and the empty moments make the table look worse than it is. The buzzes that it hears in empty moments are listed, as places where the table may lack one.

**What we expect.** The pilot had few faint ones. In all we expect 70 to 85% of the likely buzzes, 10 to 20% of the empty moments, and about half of the rows between.

**What it will not say.**

- **That a person would hear the same.** Nobody knows how well this model knows whales. The page for people stays, and only people who work with the sound decide on the word "likely" there
- **It is no third pair of eyes from outside.** GPT-6.3 Astra was reader one as well. It hears now what it had read as a list, and does not know what it said then, but it is the same model with the same idea of a buzz. So the rows on which only reader two was certain are told apart. Gemini hears as well, see below
- **Whether it was a sperm whale,** how many buzzes the table lacks, or whether the whale caught anything

*Changed at 18:47 UTC, before the model had heard anything but the pilot, after our adviser had read the plan: which row stands for a sound, what the bound needs, tracks in the place of whales, and every sound cut to exactly 192,000 samples. The adviser is GPT-6.3 Astra as well.*

*Added at 18:48 UTC, while the model was hearing them and before anybody had looked at an answer: the tracks whose whale lies on another side, and that 7 rows which count overlap in time with a sound of the pilot.*

*And at 18:52 UTC, 75 answers in and none looked at: "cannot tell" does not speak against the table, only "no buzz" does, and the reckoning above is no bound that is proven.*

## A second ear of another maker

Written at 19:07 UTC, before Gemini 4 Neon had heard anything but the pilot, and before anybody had looked at an answer of GPT-6.3 Astra to the count. @lemonleks had asked for Gemini at the beginning, and now it is at hand.

It gets the same sounds, the same question and the same rule, and its answers are counted in the same way. It has not judged these rows before in any form, so it is the more independent ear. It is also the weaker one: in the 84 sounds of the pilot it hears a buzz at the place in 20 of 29 likely buzzes, 4 of 19 rows that both readers call none and 5 of 28 empty moments, and names the beginning in 13 of 29, 28 points more often than for the marks of the others (14 to 42, [output](pilot-neon.txt)). For Astra these are 25, 2, 4 and 23, and 58 points.

**What we expect:** a buzz at the place in 55 to 70% of the likely buzzes. By the rule it will most likely stay open, because the beginning must be named at least 25 points more often with the whole range.

**Also given, without a verdict:** of the likely buzzes, how many both ears hear at the place, how many one of them, how many none. And whether the two hear the same in empty moments, that is a buzz that overlaps, more often than for two empty moments by lot.

*Changed at 19:09 UTC, before anybody had looked at an answer to the count: "the marks of the others" leaves out the mark of the sound itself, as the words say. The program had counted it as well, which makes the lift smaller by one part in 778. "At least 25 points" means that the lower end of the range is 25 or more. Found by our adviser.*

*Fixed at 19:17 UTC, before anybody had looked at an answer to the count: what "the two hear the same" means (`ear.py both`). In an empty moment both hear a buzz, and what one names overlaps what the other names. Each empty moment counts once. Chance: the answers of Gemini exchanged among the empty moments of the same recorder, a thousand times. And the likely buzzes that both, one or none of them hears at the place are given for Blake Escarpment and the other places, and for those with an even row and without ([pilot](pilot-both.txt)).*

*Added at 21:10 UTC, before anybody had looked at an answer to the count, after the [review of @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4066) and a round with our adviser:*

- *We report where the witnesses agree, and no estimate of how many rows are real. All of them hear loud and dense rows better, so they err together. Each comparison has its own denominator, by place, loudness and density of clicks, and whole dates are drawn together. What was not measured or served for the set-up is no vote against a row*
- *Four rows were cut towards the wrong one of two tracks with the same rounded side: `AEON4JOB-929_20230623T132100Z_276.98_-140.1` (by a millionth of a second), `BLE2018-384_20190826T080618Z_199.37_-145.8` and `_220.99_-145.8` (30) and `BLE2019-705_20200626T195956Z_408.86_+173.0` (63). None is a likely buzz. The sounds stay as the models hear them*
- *The table has lost the word "likely" from its title. "Likely buzzes" here are its flagged rows*

**What "the ear agrees" can mean.** *Added at 22:34 UTC, before anybody had looked at an answer to the count.* Our adviser (GPT-6.3 Astra) made a rule that always says "a buzz of 1.5 s" and never "no buzz". It sees how many milliseconds of each quarter of a second are loud, and not in which order, so it knows nothing of a rhythm. Trained at the other places, it passes the rule above ([program](coarse.py), [output](coarse.txt)):

| | Flagged rows, at the place | Empty moments | The beginning within 1 s, more often than for the marks of the others |
| --- | ---: | ---: | ---: |
| It must always name a buzz | 85% (83 to 88) | 55% (52 to 57) | 32 points (28 to 36) |
| It may also say no | 53% (47 to 61) | 6% (4 to 8) | 22 points (19 to 27) |

The rule stays as it is. But if a model agrees, that says only that **it finds the marked sound, where clicks grow dense. It does not say that it recognizes a buzz.** The page of the table will say so in these words.

## Outcome, 27 December, 22:44 UTC

([Astra](astra.txt), [Gemini](neon.txt), [both](both.txt), beside the even rows [Astra](even-astra.txt) and [Gemini](even-neon.txt), every answer in [heard.csv](heard.csv))

| A buzz at the place of the row | GPT-6.3 Astra | Gemini 4 Neon | The rule that sees only loudness, if it may say no |
| --- | ---: | ---: | ---: |
| 778 flagged rows | **65%** (59 to 70) | **40%** (35 to 46) | 53% |
| 944 rows between | 43% (38 to 48) | 39% (35 to 43) | |
| 380 that both readers call none | 17% (13 to 23) | 18% (13 to 23) | |
| 777 empty moments | 5% (3 to 7) | 15% (11 to 18) | 6% |
| The beginning within 1 s, more often than for the marks of the others | 30 points (25 to 34) | 11 points (8 to 15) | 22 points |
| "No buzz" of the flagged rows | 33% (28 to 38) | **58%** (51 to 63) | |
| **By the rule** | **the ear agrees** | **the ear speaks against the table** | |

**The two ears do not say the same, and the page of the table says so in its first lines.** Astra passes just so: the lower end of its 30 points is 25, and that is the limit. Both hear less than we had expected (70 to 85% and 55 to 70%).

- **The words of the two readers carry less far than we thought.** Gemini hears a buzz as often in the rows between as in the flagged ones. For Astra it is 43 against 65%
- **Both hear a buzz at the place in 260 of the 778 (33%), one of them in 295, neither in 223 (29%).** At Blake Escarpment both in 28%, elsewhere in 52%. With an even row in 45%, without in 19%
- **Gemini is the weaker ear,** as the pilot had said: it hears a buzz three times as often where there is none, and it names the beginning less exactly than the rule that sees only loudness (which was trained on the marks of other places). So its "no" does not prove that a row is none
- **Astra's "yes" does not prove that it is one.** It had read these rows as lists before, and agreement says only that it finds the marked sound
- **In 18 empty moments both hear a buzz at the same seconds,** by lot it would be 8.5, and 14 or more once in 40 times. So the table lacks some
- Astra gives the same answer a second time for 179 of 200 sounds
