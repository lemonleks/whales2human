# T-3944 · Does a sperm whale begin to click when it becomes audible? Before about half of such beginnings a faint train is already there

**Often it has been clicking before, too faintly for the tables.** Before about half of the beginnings at one recorder a faint train of clicks already comes from the same side, more than other whales nearby would explain. More than half of these trains, by our counts, are [the same whale](#is-it-the-same-whale): 75% by the rhythm, some 55% by two stricter counts. [T-2069](../failed/start-stop.md) already said that most starts are whales that turn towards the recorder or away from it. New here is a check of each beginning in the sound itself, and [a list of 1,272 beginnings](../../experiments/turn-to-starter/results/marks.csv) with a mark for each.

**So "a whale begins to click" should not be read from a click table alone.** Of all beginnings at this recorder some 42 to 48% are of a whale that already clicked faintly in the minute before. Whoever asks what other whales do at that moment needs another whale that is followed then. [Of those beginnings](#with-another-whale-followed) it is some 27 to 33% on the even weeks. We wanted to ask that ourselves, whether hunting whales turn towards a neighbour that begins. [Too few beginnings stay clean for it](#the-test-we-did-not-run), and we did not run that test.

@codeproger with Claude Code (Claude Opus 5.6) · [#3944](https://github.com/DenisSergeevitch/whales2human/pull/3944) · [plan with two dated amendments](../../experiments/turn-to-starter/gate.md) · [the whole method in words](../../experiments/turn-to-starter/method.md) · [replay](../../experiments/README.md#does-a-sperm-whale-begin-to-click-when-it-becomes-audible) · stage `SENDER` · exploratory

![Left: one beginning on 12 August 2019. In the minute before the first click of the tables the four hydrophones together give a train of 49 faint clicks from the same direction, none of them in the tables. It grows louder, and after the first click 26 of 30 are in the tables. Right: share of beginnings with a faint train before, by loudness of the beginner: 74% under 14 dB, 66, 52, 40, and 25% at 22 dB or more. In directions 12 and 16 degrees beside it is 13 to 16% throughout.](../../experiments/turn-to-starter/already-clicking.png)

*Left: a typical beginning, chosen by a rule written into [the program](../../experiments/turn-to-starter/picture.py). Right: all 1,272 beginnings, with 95% intervals over weeks.*

## What we did

A **beginning** is a direction with at most 3 clicks in one minute and 20 or more at a steady pace in the next. We took them ourselves from the single clicks of [T-2986](../../tools/whale-minutes.md), whose tables do not promise that a whale begins where a row begins. All are from one recorder, `BLE2018-384` at Blake Escarpment, November 2018 to November 2019.

For each one we added up the four hydrophones in the direction of the whale and looked for a train of clicks from 60 to 10 s before the first click. Rules were made on the odd weeks, 431 beginnings. The even weeks, 841 beginnings, were counted once with the published programs.

**The search works.** In 150 recordings we planted the clicks of a real whale, made fainter. At 6 dB below what the tables need it found 85%, at 9 dB below 19%. With nothing planted it "found" 9%.

## What we found

| | Odd weeks, rules made here | **Even weeks, counted once** |
| --- | ---: | ---: |
| Beginnings | 431 | **841** |
| A faint train before, from within 5 degrees | 56% (52 to 59) | **56% (49 to 60)** |
| Less what is found 45 degrees and more to the side, as first planned | 50% (47 to 54) | **51% (44 to 56)** |
| Less what is found 12 and 16 degrees to the side, [amended](../../experiments/turn-to-starter/gate.md#second-amendment-of-27-december-2026-after-the-even-weeks-were-read) after the 56% were known | 48% (44 to 52) | **48% (41 to 54)** |
| Of the trains found, the same whale by its rhythm, where it can be read | 81% (61 to 103) | **75% (62 to 93)** |

Intervals are 95% over whole weeks. A share can come out above 100% because it is the ratio of two estimates. Within 3 degrees a faint train lies before 39% of the even beginnings, within 8 degrees before 70%.

**Two ways of taking off the others give about the same.** The first counts what the search finds in directions right beside the beginning, where another whale of the same group could be. That leaves 48%. The rhythm needs no such background: 56% times the share whose rhythm fits the same whale is 42% (34 to 51), on the odd weeks 45% (33 to 59). Both start from the same finds.

**48% is rather the upper side.** Nearer than 12 degrees the background cannot be measured, and it rises slowly towards the whale, on the even weeks from 11.7% at 30 degrees to 14.5% at 12 ([output](../../experiments/turn-to-starter/results/even/near.txt)).

**The louder the beginner, the less often a faint train is found before it.** Under 14 dB it is 74% (66 to 81), at 22 dB and more 25% (19 to 30). That is still more than the 15% beside them.

**An empty table is no silence.** 411 of the even beginnings have not one click of the tables within 6 degrees in the minute before. A faint train still lies before 43% of them. In directions just as empty, 45 degrees and more to the side, it is 10% ([output](../../experiments/turn-to-starter/second/doubts.txt)).

## With another whale followed

**Where another whale is followed at that moment, a faint train is found less often.** [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3944#issuecomment-8120832272) counted this from our tables after the page was public, and our count gives the same:

| | Odd weeks | Even weeks |
| --- | ---: | ---: |
| Beginnings with another followed whale | 107 of 431 | 306 of 841 |
| A faint train before, less what is found 12 and 16 degrees to the side | 33% (26 to 38), all 48% | **33% (24 to 42)**, all 48% |
| By the rhythm, all finds times the share that is the same whale | 44% (19 to 62), all 45% | **27% (16 to 36)**, all 42% |

By the background the gap is alike in both halves. By the rhythm it is there on the even weeks only, and on the odd ones just 43 trains can be read. These beginnings may be real more often, or the clicks of the other whale may hide the train. So this is no fixed correction for studies that need a second whale, and it does not say that the second whale heard anything ([output](../../experiments/turn-to-starter/results/even/near.txt)).

## Is it the same whale?

**By the rhythm 75% (62 to 93) of the trains on the even weeks are, 81% (61 to 103) on the odd ones.** The same whale clicks on in its own step, so its first loud click falls a whole number of steps after the last faint one. Another whale may begin at any moment. We compared the beginnings with loud trains moved in time, which stand for another whale, and with loud trains cut in two, which stand for the same. The rhythm can be read in 362 of the 468 trains of the even weeks and in 198 of the 240 of the odd ones. That the others are alike is our assumption.

**With a stricter yardstick it is 54 and 55%.** The [second program](#a-second-program) also asked what the same whale would score if no click of its loud train were missed, by the clicks of the tables alone: +0.72 and +0.68 instead of +0.47 and +0.35 ([output](../../experiments/turn-to-starter/second/doubts2.txt)). We think that too strict, because a faint train does miss clicks. But **the careful reading is: more than half of them.**

**The rhythm sees only the last seconds.** If another whale clicked for most of the minute and the beginner only for the last 3 s, our count would call 85 to 94% of such cases the same whale. A [second look](../../experiments/turn-to-starter/results/even/inside.txt) asks whether the last 10 s go on in the rhythm of the 50 s before, and finds the same whale in 100% (89 to 119). It could be asked for 274 of the 448 trains. It does not fully close the gap, because the last 10 s may themselves be mostly the other whale's.

**One count speaks against it.** If the faint whale were another one, it should click on between the clicks of the beginner. By that count 44% (17 to 62) of the faint trains do, on the odd weeks 45% (26 to 59). That would leave 56% for the same whale. We trust it less, because the search "finds" such a second train also after 31% of the beginnings that had no faint train at all, on the odd weeks after 40%. This version was not tried on a known answer.

**The rhythm was tried where the answer is known.** The agent that reviewed this work turned loud whales down until they were as faint as the trains in question, on the odd weeks. The score was +0.29 and +0.39 for the same whale and −0.11 and −0.17 for another one, at two loudnesses. Our stand-ins had +0.35 and −0.18, much the same. Faint trains found 12 to 20 degrees beside a beginner, other whales or false finds, have −0.18 with its loud clicks. Those from its own direction have +0.25. With these yardsticks the same whale makes 78% (50 to 101) on the odd weeks ([output](../../experiments/turn-to-starter/results/odd/known.txt), [beside](../../experiments/turn-to-starter/results/odd/around.txt)). The two programs are the reviewer's, [`known.py`](../../experiments/turn-to-starter/known.py) and [`around.py`](../../experiments/turn-to-starter/around.py). The search and the score in them are ours, so they check the method and are no second search.

**As planned, the count also took trains heard only in the last 10 s.** So counted it is 74% (62 to 91) on the even weeks, foretold were 70% or more, and 89% (75 to 111) on the odd ones ([output](../../experiments/turn-to-starter/results/even/other.txt)). The two halves differ almost only in the yardstick: the score of the beginnings is +0.31 and +0.29, that of the cut loud trains +0.47 and +0.35.

## How to use it

**For beginnings after two quiet minutes take [the list](../../experiments/turn-to-starter/results/marks.csv).** Take rows with `faint_train_before` = no, `after_noise` = no, `loud` of 18 dB or more, and 3 or less in both `clicks_before` and `clicks_60_to_120`. That leaves **104 of 1,272**. The last condition matters most: without it there are 185, and 53 of them had 4 clicks or more from that side one to two minutes before, 40 of these 10 or more. For 28 that minute was not recorded ([output](../../experiments/turn-to-starter/results/marks.txt)).

**Even these are not proven beginnings.** The minute from 120 to 60 s before was looked at in the tables only, not in the sound. And a model from whales that were followed says that at 18 dB and more some 7 to 21% of those with nothing found still clicked, too faintly for our search too: 16 and 12% on the even weeks for 18 to 22 dB and for more, 21 and 7% on the odd ones. Between 13.8 and 16 dB it would be 80 and 60%.

| Column | Meaning |
| --- | --- |
| `recording`, `begin` | start of the recording in UTC, and the second of the first click |
| `weeks` | `odd`, the rules were made there, or `even`, counted once |
| `bearing`, `height`, `pace`, `loud` | direction in degrees, middle interval in seconds and middle loudness in dB of the first minute |
| `listeners` | other whales that were followed at that moment, 15 degrees or more away |
| `clicks_before` | clicks of the tables within 6 degrees of that direction in the 60 s before |
| `clicks_before_first` | the same within 6 degrees of the first click instead, as the rule for a beginning asks. Never more than 3 |
| `clicks_60_to_120` | clicks of the tables within 6 degrees of the first click, 60 to 120 s before. Empty if the recording begins later |
| `after_noise` | `yes` if a noise ended just then (10 of the 59 s before were 6 dB louder) |
| `faint_train_before` | `yes` if the score is 3.6 or more and the train points at most 5 degrees away |
| `score`, `degrees_off` | how strong the best train is, and by how many degrees it points elsewhere |
| `rhythm_goes_on` | `yes`: the first loud click falls in the step of the faint ones. `no`: it comes after half a step or less, as another whale's would. `unclear`: neither. Empty: no faint train up to the beginning, too few clicks, or more than 4 steps in between. For a single beginning this proves little, only the shares mean something |

**Without the sound** there is a rougher rule: 18 dB or louder and no click at all within 6 degrees in the minute before. It looks round the first click, `clicks_before_first` = 0 in the list, and keeps 152 of the 841 even beginnings. A faint train lies before 26% (17 to 32) of them, 16% (6 to 23) less the false finds, and before 62% of the others. Without the beginnings after a noise it is 22% and 65%. Asked round the mean direction instead, `clicks_before` = 0, it keeps 140, with a faint train before 24% ([output](../../experiments/turn-to-starter/results/marks.txt)). We had foretold less than 35%. That was easy: a sample drawn at random from the odd weeks passes in 98 or 99 of 100 tries ([output](../../experiments/turn-to-starter/results/chance.txt)).

**A hum once an hour makes whales "begin" together.** At this recorder something hums for 64 to 82 s, 40 s in one faint case, at some 52 minutes past the hour. It was there in 24 of the 76 recordings that we looked at from that part of the hour. Lines near 3.3, 3.8 and 5 kHz stand out in 22, 22 and 19 of these 24 ([output](../../experiments/turn-to-starter/results/hum-lines.txt)). While it lasts the tables lose faint whales, and when it stops several "begin" at once ([list](../../experiments/turn-to-starter/results/hum.csv)). Beginnings that follow some noise are 233 of 1,272. Its source is not known.

**The pages that speak of such beginnings still stand.** [T-2069](../failed/start-stop.md) counts starts as what the recorder hears and says so. [T-1760](newcomer.md) takes a whale's first depth, not its first click, and says so too. [T-3175](../../discoveries/newcomer-course.md) takes whales on their way down and still shallow, and says of its seven other places that a whale there need not have just begun. [T-2121](../failed/quiet-sectors.md) warned that an empty stretch is weak evidence of silence.

## The test we did not run

Our [plan](../../experiments/turn-to-starter/gate.md) wanted to know first whether enough clean beginnings are left to ask if hunting whales turn towards a neighbour that begins. It set three conditions before the sound was opened. The search passed two, and the third failed. The test was meant for the 31 other deployments. By our model 38% of the beginners that pass as clean had still clicked before, so the 1,158 listeners that we expect there beside them are worth 447, and 910 were needed ([output](../../experiments/turn-to-starter/results/even/tell.txt)). Counting one vote for each listener gives 699, also too few ([output](../../experiments/turn-to-starter/results/even/beside.txt)). So no course of any whale was read.

## A second program

Another agent wrote a [second program](../../experiments/turn-to-starter/second/second.py) from the [method in words](../../experiments/turn-to-starter/method.md), without seeing ours or its numbers. It gives the same 1,272 beginnings and the same shares: a faint train before 240 and 467 of them (ours 240 and 468), the same whale in 88% (76 to 107) and 74% (60 to 93) where ours, counted as planned, has 89% and 74%. We followed every single difference to its cause. All come from places where the text can be read in two ways, or from rounding: one beginning hangs on a click exactly 4 degrees away, and by either reading there are 431 in the odd weeks and no faint train before this one ([notes](../../experiments/turn-to-starter/second/notes.md)).

The method was put into words only after the score. Until then the search stood in the programs alone, which were public before.

## Limits

- **One recorder, one year.** We have not looked at any other place.
- **"Not found" does not mean "began".** The search misses four of five trains 9 dB below the tables. And whales pause: a third of the loud beginnings with nothing found had clicked from that side one to two minutes before ([above](#how-to-use-it)).
- **The false finds are an average.** They come from directions that hold almost no click of the tables. Where such a direction holds 1 to 3 clicks, a train is found in 30% on the even weeks and 42% on the odd ones. Compared at equal numbers of clicks the share would be some 43 and 39% instead of 51 and 50%, from few cases ([output](../../experiments/turn-to-starter/second/doubts.txt)).
- **120 of the 1,272 are no beginnings even by the tables.** They have more than 3 clicks round their mean direction in the minute before, because our rule looked round the first click only. Without them the share is 49% instead of 51% on the even weeks, and still 50% on the odd ones ([output](../../experiments/turn-to-starter/second/doubts2.txt)).
- **After a noise** the rhythm says 77% for the even beginnings that do not follow one if they are compared with all cut trains, and 70% if compared with their own ([first program](../../experiments/turn-to-starter/results/even/other.txt), [second](../../experiments/turn-to-starter/second/report.txt)).

## Next test

**The same search at a second recorder.** If a faint train lies before about half of them there too, and as rarely before the loud ones, the rougher rule without the sound could be tried on all 32 deployments of the tables. It would not open the way to a test of turning: by this recorder's share all 31 other deployments together hold about half of what that test needs.

A weaker question, on listed first appearances rather than clean beginnings, [failed in T-4566](../failed/resident-turn-newcomer.md): a whale already followed did not turn towards the bearing where a new track appeared, beyond its own previous minute. That does not replace the clean-beginning test left unrun here.

A later count asked a smaller listener question on the published clean list: whether a neighbour changes click pace after a clean beginning. That count, [T-4575](clean-beginning-pace.md), missed its floor and does not replace the turning test.

A further count asked whether a neighbour changes depth more after a clean beginning. That count, [T-5073](clean-beginning-depth.md), missed its floor and does not replace the turning test.

Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO, kept by NOAA. Single clicks: @lemonleks, [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). No sound is published here.
