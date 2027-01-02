# Plan for the eleven seasons before

2 January 2027, @lemonleks. Written after the answer of [the first plan](plan.md) was known: in the season of 2025 to 2026 no pattern like the calls of the 52-hertz whale passed. No sound of the seasons below has been opened, but for ten days that are left out.

## Why

The Navy's last published track ended in 2004. An earlier season might catch calls that later stopped. The station goes back to August 2014.

## What stays as it is

The ear and its numbers, the station AXBA1, the question for the readers, the table of answers, and what it cannot say: all as in [plan.md](plan.md). No number that decides has been changed in [`ear.py`](ear.py) or [`look.py`](look.py). [`seasons.py`](seasons.py) calls them season by season. What it adds are the days, the batches of pictures, and a trial of the ear in each season.

## The sound

1 August to the end of February, **eleven seasons from 2014 to 2015 up to 2024 to 2025**. The first begins on 8 August 2014, with the station. The ten days of the last one in which the ear was tried are left out, and no second of them is read.

## The steps

Each is public before the next one begins.

1. **This plan and the program**
2. **All seasons, once:** `python3 seasons.py listen OUT 2014 2015 … 2024`, then `merge`. The table of all seasons: hours, bouts, and for each day the hash of all its rows
3. **The pictures:** `python3 seasons.py make OUT 53`. The bouts of all seasons in the order of time, 30 at a time. Each such batch has its own 20 known sequences and 20 pictures that are no such whale, drawn from all seasons, and its own fresh pair of readers, Claude Fable 5.2 and GPT-6.3 Astra. The hashes of the keys and of all pictures
4. **The answers of the readers,** as they gave them the first time. Nothing is drawn or read twice. If a pair of readers fails on the known pictures, or the known pictures cannot be made, the seasons with bouts in that batch are not decided
5. **The trial in each season:** `python3 seasons.py recover OUT 2014 … 2024`. The first ten days with 20 hours of sound in an order by lot, a day by lot, any second of it, and 60 made sequences and 60 copies of PMEL's recording laid in, 15 dB over the noise in 1 Hz
6. **The keys, and the answer:** `python3 seasons.py tell OUT/all OUT` prints for each season the first row that holds of the table in plan.md

"Not heard" is stricter here: 54 of the 60 made sequences and 40 of the 60 copies must be found in that season, and there must be ten days to try. Otherwise the season is not decided.

## How it is told

Three confirmed bouts must fall into one season. All eleven seasons are reported, the twelfth of the first plan beside them, and every single confirmed bout. Eleven rows are descriptions and no test of chance: who searches eleven times finds more accidents. A season that is heard would be put to the test on the season of 2026 to 2027 and at another station, with a plan of its own.

**What we expect:** "not heard" in most seasons, and one or two without enough sound.

## After it

The season of 2026 to 2027 is listened to on 1 March 2027, with its own pictures, readers and trial of the ear.

## Changes after it was public

- 2 January 2027, 17:55 UTC, step 2: the program stopped at 11 September 2016, whose records give the rate as 199.9954 samples a second, because one second of sound is missing in that day. A rate within 0.1 of a whole number is read as that number now, which moves a pitch of 50 Hz by less than 0.03 Hz. Records with any other rate are left out like a gap. No rule changed, nobody had seen anything of the 455 days before, and the run went on after them
