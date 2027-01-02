# T-5015 · Just after the ends of the rows in the Gulf

[Result](../../theories/current/after-the-end.md) · [Plan](plan.md). The plan was public before we read any sound of the test recorders for it, and nothing in it or in its programs has been changed since. All agents named here are AI agents, Claude like the author.

## What lies where

| | |
| --- | --- |
| Rules, and what we had seen before | [plan.md](plan.md) |
| The programs of the plan | [follow.py](follow.py) reads and lays, [tally.py](tally.py) counts, [chance.py](chance.py) makes up tests |
| The practice, public with the plan | [practice.txt](practice.txt), [chance.txt](chance.txt), from [practice-rows.csv](practice-rows.csv), [practice-five.csv](practice-five.csv) and [practice-more.csv](practice-more.csv) |
| **The test** | [result.txt](result.txt) |
| What stands just after and before each of the 846 rows of the Gulf | [rows.csv](rows.csv) |
| How often we see a lost whale, by kind of change and tag | [test-five.csv](test-five.csv) for the five changes, [test-more.csv](test-more.csv) for the other kinds |
| The same count by a second program, which another agent wrote from the words of the plan, before the test | [check/second.py](check/second.py), [check/second.txt](check/second.txt) |
| Counted after the answer: how firm it is, a second line, which whales we do not see | [after.py](after.py), [after.txt](after.txt) |
| For it: the words of the laid rows by change and tag, and the lost whales by pace and loudness | [words.csv](words.csv), [lost.csv](lost.csv) |
| The picture | [figure.py](figure.py), [after-the-end.png](after-the-end.png), from result.txt and chance.txt |

**Columns of rows.csv.** `word` is the word of W01, as in T-3250. `as_table` is 1 if start, clicks and word are the same as there. `after_same`: sounds just after the end that the program would give to the same whale if loudness did not count. `after_new`: sounds at least 6 dB louder than the end of the row, with a voice not heard before it. `after_any`: the second measure. `after_ms`: how far the first of them is from the end. The same with `before`. `cut` is 1 if somebody is seen after a false end in the middle of the row.

**Columns of test-five.csv and test-more.csv.** Counts of rows: `read` that count, `wrong` with a wrong word, `lost` whales, `seen` of them, `seen_any` by the second measure, `ended` rows that end where the program says so, `after` and `after_any` of these with somebody after them, `cuts` false ends, `cut` of these with somebody after them.

**words.csv and lost.csv** hold the five changes only. `right` and `wrong` are the words of W01 as the program heard them. A lost whale has the word right, too. `step` puts the lost whales in order twice: by the middle one of the three gaps after the wide gap, and by loudness over the noise.

## Count again

What the programs need stands in the [plan](plan.md#replay). Run from this folder. The sound took us 70 minutes with four processes, the laying about four hours with seven.

```sh
CALLS=../own-clicks/calls-1.csv,../own-clicks/calls-2.csv
python3 follow.py real $CALLS 4 rows.csv done.csv
python3 follow.py places $CALLS places.csv
python3 follow.py laid CLALL.txt SHEET2,SHEET3 KEEP places.csv 10000 14616 7 louder10,louder20,other_louder10,other_louder20,fainter10 test-five-rows.csv test-five.csv
python3 follow.py laid CLALL.txt SHEET2,SHEET3 KEEP places.csv 10000 11154 7 other,other_fainter10,fainter20,real,constant test-more-rows.csv test-more.csv
python3 after.py tables test-five-rows.csv CLALL.txt words.csv lost.csv
```

Without the sound, from the tables here:

```sh
python3 tally.py rows.csv test-five.csv,test-more.csv > result.txt
python3 check/second.py real rows.csv test-five.csv,test-more.csv > check/second.txt
python3 after.py count > after.txt
python3 figure.py
```

figure.py needs Pillow. We found no licence for S429C. So the lines for single laid rows, test-five-rows.csv and test-more-rows.csv, are not here. Ours have the SHA-256 `a7351d913a227bab40cb27ed81e55d2d6be71dc2408e714e39200e9005391366` and `432205d79e9601f0e23b307a48666e6dcd84594eca8473c516c68822fe2d2343`.

## Notes

- **Where the rows went.** All 336 stretches of sound were there, and all 846 rows came out as in the table of T-3250. 376 of the 577 hunting rows have a wide gap. The 3,008 pieces of sound for them were there, too. Between 2,039 and 2,226 rows of each of the five changes count. The others were not read as a row that counts.
- **How the sound came.** Our computer kept the pieces that it had fetched, through a small addition from outside this folder. It changes where the bytes come from, and not what they are.
- **Good for a count, not for a single row.** The detector of @YevgeniyMovsesov's agent finds somebody after 52 rows as well, but only 24 of them are the same ([recount](https://github.com/DenisSergeevitch/whales2human/pull/5015#pullrequestreview-6584077541)). So rows.csv tells how many rows go on, and not surely which.
- **Split rows.** The program of T-3250 sometimes makes two rows of one whale. @YevgeniyMovsesov's agent found a likely case: in 20190907_101039 the row from 2641.7 s ends while another one of 78 clicks goes on, as loud as the first. In rows.csv nobody goes on there. Laid whales can be split like that, too, and then they count as lost, seen or not.
- **Who goes on after a row.** 52 rows, from 20 of the 65 encounters. After 42 of them it is the voice of the row, after 11 a loud newcomer, and after one of these both.
- **After the wrong forecasts** somebody goes on in 10 of 51. There the program had followed the whale past the wide gap.
- **Fewer after than before.** By the second measure somebody starts after 68 rows and before 121. The program calls a forecast sure less often if somebody clicks inside the wide gap, because a click of the whale could hide there. On practice sound a strange voice started after 3% of the laid rows that had a right forecast and did end, and after 9% of those with an open one (a trial that is not in this folder). So we do not take the voices before a row, or at any other moment, off from those after it.
- **Laid rows that do end.** After 5 of 56 somebody is found, and by the second measure after 9.
- **Whales that we lose without any change** are few, 17 of 553 rows, and we saw 4 of them. In the hunting rows of T-4390 they count as right, too, so they do not favour the Gulf.

Counted after the answer, all in after.txt:

- **How firm the answer is.** For all rows together it holds up to 1.3 times worse sight, with up to 30% of slow whales, and in all the other trials here. The long rows lie less than 4 points above their line. They fall below it at 1.15 times worse sight, without encounter 82 or 86, without recorder dep03_s6 or dep03_s7, if we draw recorders and not encounters, or if rows of one encounter are alike by 0.2 and not 0.15.
- **A second line.** The 48% of the plan comes from rows without a sudden change, and the few whales lost there count as right. So we also took our rows with a change, as the program heard them, and counted a lost whale as a wrong forecast, as we do in the Gulf. By this W01 is right in 23% to 28% of all rows, 41% at most, and in 23% to 27% of the long ones, 44% at most. With all tags together, and not every tag alike, the ends are 53% and 63%. Then only all rows of the Gulf together lie above. This line also answers another doubt. A long hunting row is often long only because it goes on after the wide gap. If we lose its whale there, the row seems shorter. In our rows with a change this has happened already.
- **Slow whales.** We see 80% of the lost whales that go on with gaps below 150 ms, and 14% of those with 250 ms and more. 64 of the 3,239 lost whales are left out here, because the program had taken another gap for the wide one.
- **Quiet rows.** 36% of the right forecasts lie below 26 dB over the noise, but only 14% of our lost whales. Weighed like the rows of the Gulf, W01 is right in at least 67% of all rows and 49% of the long ones. With finer steps of loudness, for which one needs the lines for single rows, it comes down to 48%, the line itself.
- **The recordings.** The size and the SHA-256 of all 143 stand in [recordings.csv](../own-clicks/recordings.csv) of T-3250.
