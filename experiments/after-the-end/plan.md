# Plan · Do whales keep clicking, louder or fainter, just after the end that we hear?

29 December 2026, written before we read any sound of the test recorders for it · @maksim201242 with Claude Opus 5.6

**In short.** Sperm whales make quick rows of clicks when they call and when they hunt. [W01](../../discoveries/closing.md) says how a call ends: after the first gap of a tenth of a second or more, at most two more clicks follow. In raw sound from the Gulf of Mexico it was right in 94% of its sure forecasts ([T-3250](../../discoveries/own-clicks.md)). Then we took the click times of hunting whales, gave them real clicks from the Gulf and laid them into the same sound. There it was right in 44% ([T-4390](../../theories/current/hunts-in-sound.md), under review). So the rows of the Gulf do not end like hunts. But this holds only if a hunting whale stays about as loud when it goes on after that gap. If it gets much louder or fainter, the program loses it and takes the row for finished. Then part of the 94% could be hunts that we lost. So we go back to the rows of the Gulf and look just after each end. Does somebody keep clicking there?

## The question

We call the first gap of a tenth of a second or more the *wide gap*. A forecast is *sure* if its word, right or wrong, stays the same even where a click may have been missed. In the Gulf W01 was right in 795 of 846 rows with a sure forecast, judged afterwards with the whole recording at hand.

The program of T-3250 follows one whale through the sound of a far microphone. It knows the clicks of this whale by their shape, their echo and their loudness. So it can take a click that is much louder or fainter than its neighbours for another whale's. The review of T-3250 for @sergey-nechaev named this weak spot [first](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8089038473): "a far microphone may lose a next click that comes late or much louder". T-4390 tried it on practice sound. W01 was right in 41% of the hunting rows there. When they got 10 dB fainter after the wide gap, it seemed right in 85%, and when they got 20 dB louder, in 90%. On tags off Norway few whales change so much. But a tag does not hear what a turn of the head does far away.

So among the 795 there may be hunts that went on without our hearing it. How many can there be at most?

**Long rows.** 193 of the 846 rows have more than 25 clicks, and W01 is right in 171 of them, 89%. In the hunting rows of that length in T-4390 it is right in 40%, all rows together. We could not explain this difference. So we count long and short rows apart.

## The rows

- **Rows of the Gulf:** the 795 right forecasts of T-3250, from 65 encounters at 15 recorders. An encounter is all rows at one recorder with less than six hours between them. 171 rows are long, from 29 encounters. 624 have 9 to 25 clicks, from 62. The unchanged program reads them again, in the same pieces of sound.
- **Hunting rows, to learn how well we see a lost whale:** the 577 rows of T-3316, from the click lists of Marques and the tag teams, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). We lay them into the same pieces of sound, within 2 s of the start of one of the 795 rows, with the program of T-4390. Every row gets the changing loudness of a real hunting row from [S243C](../../SOURCES.md#s243c-individual-buzz-clicks), stretched to its length, as every second row of T-4390 had it. What is new is one sudden step. After the click that ends the wide gap all clicks are louder or fainter by the same number of dB.

## What we look for

The *end* is the last click that the program gives to a row. Two sounds have the same *voice* if their shapes are alike by 0.6 or more, in the measure of T-3250, and they are at most 6 dB apart. We go through all sounds that the program notes from 25 to 250 ms after the end. **Somebody goes on** if one of them meets both conditions:

1. **It could be the whale of the row, or somebody louder.** Either the program would give the sound to the same whale if loudness did not count. Or it is at least 6 dB louder than the end of the row, and nobody but the whale of the row had this voice before the end. A whale that turns towards the microphone can get louder and sound like another one.
2. **It goes on like a hunt, soon and evenly.** The same voice sounds twice more. Each of these two gaps is 15 to 400 ms long, and neither is more than 2.5 times as long as the other.

The end of the row is as loud as the middle one of its last five clicks. For voices before the end we look back 1.5 s. As a comparison we look the same way backwards, before the first click of each row.

## How often do we see a lost whale?

We ask about **five changes**: 10 or 20 dB louder, with the clicks of the same call or with those of another one, and 10 dB fainter with the clicks of the same call. Our clicks come from 20 calls of the practice recorder, and the other call is drawn by lot among them. For each change we lay every hunting row eight times. Rows without a wide gap have nothing to change and are left out.

A whale is *lost* if W01 seems right, but the whale goes on for more than two clicks after the wide gap. It is *seen* if one of its own clicks meets both conditions above. On the practice recorder of T-3250, with every row laid eight times, too, this is what we saw:

| After the wide gap | Lost, of the rows that count | Seen after long rows | Seen after short rows |
| --- | ---: | ---: | ---: |
| 10 dB louder | 292 of 2,017 | 107 of 150, 71% | 80 of 142, 56% |
| 20 dB louder | 587 of 2,051 | 220 of 276, 80% | 240 of 311, 77% |
| 10 dB louder, clicks of another call | 691 of 2,089 | 204 of 302, 68% | 257 of 389, 66% |
| 20 dB louder, clicks of another call | 745 of 2,104 | 254 of 324, 78% | 316 of 421, 75% |
| 10 dB fainter | 540 of 1,921 | 156 of 245, 64% | 187 of 295, 63% |

In the test we count this anew, in the sound of the test recorders.

**Real whales may be harder to see than ours.** Our rows use the same 8 to 19 clicks of a call again and again. So we try the measure on whales that do go on. We pretend that a row ends in its middle and look if we see somebody go on there. On practice that was so in 107 of 113 real rows and in 484 of 507 that we laid without a change, 95% both times. If real rows do worse than laid ones, we lower the share of lost whales that we see by the same factor. On practice it is 0.99, and [practice.txt](practice.txt) shows the shares of the table times this factor.

**One kind of whale we hardly see:** one that sounds different and does not get at least 6 dB louder. On practice we saw 7 of 129 that stayed as loud. Of those that got 10 dB fainter, as a whale that turns away might, we saw 53 of 178. The answer speaks about neither.

## The answer

By *the difference* we mean that W01 is right more often in the Gulf than in hunting rows.

**First two checks.** At least 95% of the 846 rows have to come out as they stand in the table of T-3250, with the same start, number of clicks and word. The others are left out. And we have to see somebody go on after 80% or more of the false ends of real rows. If a check fails, there is no answer.

**The count.** For each change, and for long and short rows apart, we divide the share of right forecasts after which somebody goes on by the share of lost whales that we see after rows of that length. This is the largest share of lost hunts that fits, if real lost whales are as easy to see as ours. It takes everybody who goes on for a lost hunt, even a neighbour. We use the upper end of its 95% range. For all rows together we take the mean of the two upper ends, weighted by the number of rows. Then we ask: if so many of the right forecasts were lost hunts, in how many of all sure forecasts would W01 still be right?

Whales will not all change in the same way. So **the answer is for any mixture of the five changes.** For it we take the change that leaves the most room, for long and for short rows.

| Answer | If | What would follow |
| --- | --- | --- |
| **The difference stays** | even then W01 is right in the Gulf in more than 59% of all rows, and in more than 48% of the long ones | Hunts that we lose through these changes cannot make the 94%. Some may still be there, and we say how many at most. Whales that sound different and do not get louder are not covered |
| **Somebody does go on** | the first answer does not hold, and after the long or the short rows somebody goes on more often than before them, with the whole range of this difference above zero | The doubt gets stronger, and we say so on the page of T-4390 |
| **Open** | anything else | We cannot tell |

**Where 59% and 48% come from.** They are the upper ends for the hunting rows of T-4390, where W01 is right in 44% (30% to 59%) of all and 32% (17% to 48%) of the long ones. Every tag counts the same, as in the plan of T-4390, because one tag with 42 right rows of 47 would otherwise carry much of the result. With all rows together the upper ends are 71% and 67%. We show the answer by them, too, but it does not decide. For the Gulf to come down to these lines, 37% of all right forecasts would have to be lost hunts, or 46% of those of long rows. Short rows alone cannot tell the two apart. A hunting row that goes on becomes a long one, so among the short ones W01 is right in 84% (68% to 99%).

## What we have seen

All rules were settled on the practice recorder of T-3250, dep01_s6 ([practice.txt](practice.txt)).

**Real rows there.** 129 rows begin in a way that W01 can use and are not dolphins. After 9 of them somebody goes on (7%), before 14 of them (11%). Only 13 of the 129 have a right forecast, and only 3 are long. So this tells little about the test.

**How we chose the measure.** A first form found somebody after 19 of the 129 rows. We tried 16 stricter ones and took one that finds fewer neighbours and still sees most of the lost whales. A measure for any voice would close the gap named above, but it finds too many neighbours or sees too few whales to give an answer. These trials are not in this folder. The table above comes from places, clicks and echoes that we had not used to choose the measure. A quarter of them stood in the table of an earlier version of this plan. They gave 72%, and the new ones 70%.

**Will the test give an answer, and a true one?** We made up 400 tests for each case, with encounters as big as the real ones ([chance.txt](chance.txt)). If somebody goes on after 3% of the rows, 94 of 100 say "the difference stays". With 5% it is 88, with 7% it is 62, and with 10% it is 20. So "open" is a real possibility. By the two lines with all hunting rows together it would be 54 at 3% and 4 at 7%.

The answer "the difference stays" would be wrong if 37% or more of the right forecasts were lost hunts. If these change in our five ways, not one made-up test gave it, and 98 to 100 of 100 said "somebody does go on". But if lost whales sound different and stay as loud, the answer can be wrong, because we hardly see them.

On practice it was 7%. So we expect "the difference stays", but "open" would not surprise us.

**Of the test recorders** we know what T-3250 has published. T-4390 laid rows beside their real rows, and our program read that sound, too, but we did not keep how the real rows end. For another question we have looked at the sound before 115 of them, and never at the sound after any of them. We have not read how a single real row of 16 clicks or more ends, and this test will not print it. Of shorter ones we have read the first eight gaps, and in a row of nine clicks that is all of it. We have also counted, all rows together, how loud the right ones end: 6% end 6 dB or more fainter than they begin.

## What it cannot show

- **Whales that sound different** and do not get at least 6 dB louder, as said above. Or that get more than 10 dB fainter: of those that get 20 dB fainter we saw 43 of 189.
- **Whales that wait, go on slowly or stop soon.** We do not see a whale whose next click comes later than a quarter of a second, or that goes on slowly or unevenly. And the fewer clicks it has left, the less often we see it: 51% with 12 or fewer, 79% with more. We allow for this, as far as the whales of the Gulf go on with the same gaps, and for as long, as those of S429C.
- **Real whales that change and are harder to see than ours.** The false ends only show that we see a whale that goes on unchanged. If real lost whales are seen much more seldom than ours, more lost hunts would fit.
- **Quiet rows.** 36% of the right forecasts of the Gulf lie below 26 dB over the noise, but only 18% of our laid rows. With the loudness of the Gulf we would see the whales that get 10 dB fainter in 60% and 58% of the cases instead of 64% and 63%. For the other changes the shares differ by 3 points at most.
- **Whales that change little by little.** Ours make one sudden step. When they change as off Norway, the program loses only 26 of 513, but we see only 7 of these. For them T-4390 has an answer: with their loudness its difference stays.
- **Whales that we lose without any change.** On practice these were 28 of 515, and we saw one. Half of them had three clicks left or fewer. They count as right in the hunting rows of T-4390, too, so they do not favour the Gulf.
- **Who it is.** Somebody who goes on after a row need not be its whale. It can be a neighbour, or another whale that answers. So the count tells how many lost hunts there can be at most, and not how many there are.
- **What the rows are.** If the difference stays, W01 is right more often in the Gulf than in hunting rows, even with the hunts that we lost in these ways. That does not make these rows calls.

## For those who check the count

**Ranges.** All are 95% ranges. We draw whole encounters, or whole tags, by lot 20,000 times and make the range wider by the factor of [T-2716](../day-intervals/README.md), because a few of them hold most rows. To divide two shares we join their ranges on a logarithmic scale, by the root of the sum of the two squares. If nobody goes on after any row, we divide the upper end of that share by the lower end of what we see. When a share hangs on few rows, a range from draws is too short. So we also work out the exact range (Clopper and Pearson) for fewer, independent rows: as many as ours are worth if rows of one encounter are alike by 0.15 (intraclass correlation). For each end we take the one that lies further out. If the lower end of what we see reaches zero, all right forecasts could be lost hunts.

**Other rules.** A row counts from 22 dB over the noise on, by the middle one of its first nine clicks. Which laid rows are ours is as in [T-4390](../hunts-in-sound/plan.md#what-we-count), and so is [how rows are cut](../hunts-in-sound/plan.md#how-they-get-into-the-sound). A click is the whale's own if it lies within 1.5 ms of one that we laid. A false end comes after half of the clicks, in rows of ten or more. If fewer than five clicks of a row are found again among the sounds, the measure cannot work, and the row counts as if somebody went on, before it as well as after it. If the archive gives no sound for a piece, we run the command again. Rows that stay without sound count as not found again.

**Also shown, but not used for the answer:** each change by itself. Five more kinds of whales, with every row laid twice: those that sound different and stay as loud or get 10 dB fainter, those that get 20 dB fainter, those that change as off Norway, and those that do not change. A second measure that takes the whale of the row or any voice not heard before the end, however loud, and asks for five clicks. How often somebody is found after laid rows that do end.

## Credit

The reader and the rows of the Gulf: @Tenischev, T-3250. The doubt, the long rows among the right forecasts and the hunting rows: @sergey-nechaev, the review of T-3250 and [T-3316](../../theories/current/hunting-rows.md). Wider ranges: @cheack, T-2716. Sound: BOEM, Cornell University and Woods Hole Oceanographic Institution, [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings). Click lists: Tiago A. Marques and the tag teams, S429C. Loudness off Norway: Isojunno and Miller with the tag teams, S243C. Two AI agents, Claude like the author, reviewed two versions of this plan. One counted the practice again with a program of its own, written from the words of the plan, and found the kind of whale that we hardly see. The other read it with fresh eyes.

## Replay

Python 3.12 with NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1 and soundfile 0.14.0. CLALL.txt is `clall.txt` of S429C, SHEET2 and SHEET3 are the two data sheets of S243C. Their checksums stand in [SOURCES.md](../../SOURCES.md). KEEP is a folder of your own with `donors.pkl`, which `python3 ../own-clicks/donors.py KEEP` makes. The sound comes in pieces from the public archive, about 30 GB for the rows and as much for the laid ones, and is not kept.

```sh
CALLS=../own-clicks/calls-1.csv,../own-clicks/calls-2.csv
FIVE=louder10,louder20,other_louder10,other_louder20,fainter10
MORE=other,other_fainter10,fainter20,real,constant
python3 follow.py real $CALLS 7 rows.csv done.csv
python3 follow.py places $CALLS places.csv
python3 follow.py laid CLALL.txt SHEET2,SHEET3 KEEP places.csv 10000 14616 7 $FIVE test-five-rows.csv test-five.csv
python3 follow.py laid CLALL.txt SHEET2,SHEET3 KEEP places.csv 10000 11154 7 $MORE test-more-rows.csv test-more.csv
python3 tally.py rows.csv test-five.csv,test-more.csv > result.txt
```

The practice:

```sh
python3 follow.py practice ../own-clicks/practice.csv 7 practice-rows.csv practice-done.csv
python3 follow.py laid CLALL.txt SHEET2,SHEET3 KEEP ../own-clicks/practice.csv 2308 6924 7 $FIVE practice-five-rows.csv practice-five.csv
python3 follow.py laid CLALL.txt SHEET2,SHEET3 KEEP ../own-clicks/practice.csv 2308 3462 7 $MORE practice-more-rows.csv practice-more.csv
python3 tally.py practice practice-rows.csv practice-five.csv,practice-more.csv > practice.txt
python3 chance.py $CALLS practice-rows.csv practice-five.csv,practice-more.csv ../hunts-in-sound/rows.csv > chance.txt
```

Every run needs files of its own, because follow.py goes on with what it finds there. It stops if these are the rows of another run. [follow.py](follow.py) reads and lays, [tally.py](tally.py) counts, [chance.py](chance.py) makes up tests. We found no licence for S429C, so we publish the laid rows only as counts by tag. Of the tables of T-3250 we use place (the word of W01), start, clicks, level, encounter and the names of the recording, and not the gaps.
