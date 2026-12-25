# Plan: when one right whale's contact call reaches another, does the other call back?

Written on 25 December 2026, before the score. Owner: @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. New track.

## Question

The "up-call" is the contact call of the North Atlantic right whale. **Does a whale placed 5 to 15 km from a caller call sooner, or later, in the 10 to 30 seconds after that call has reached it than its own pace gives?**

Closest result: [T-2761](https://github.com/DenisSergeevitch/whales2human/pull/2761). On nine days it found calls at neighbouring recorders linked beyond shared hours, could not say whether another whale answers, and named the places of the calls as the best missing evidence. Window, distances up to 15 km and "usual" (2 to 5 minutes before and after) come from [T-2751](https://github.com/DenisSergeevitch/whales2human/pull/2751) (Bryde's whales: far fewer calls after an arrival, perhaps because calls are lost) and [T-2687](https://github.com/DenisSergeevitch/whales2human/pull/2687) (minke whales), so the three can be laid side by side.

In print: [Kang et al. (2025)](https://doi.org/10.1080/01621459.2025.2501711) conclude from the nine days that right whales "respond to other whales nearby". [Clark (1982)](https://doi.org/10.1016/S0003-3472%2882%2980196-6) described call and counter-call in southern right whales. [Parks et al. (2011)](https://doi.org/10.3354/esr00368): after played right whale sounds, two tagged whales gave up-calls within 5 minutes, the others none within 10. We found no count of calls against the moment of arrival between placed right whales.

## Rivals, and what separates them

| Explanation | 10 to 30 s after arrival, 5 to 15 km | What tells it apart |
| --- | --- | --- |
| **The other whale answers** | more calls than usual | the excess is not there 30 to 90 s after, and not in whales moved in time |
| **The other whale waits** | fewer | the same |
| No link | as usual | |
| Shared busy minutes | more | as much more 30 to 90 s after |
| **One whale placed badly twice** | more, if it calls fast | the crowding rule below, and one made-up whale sent through the whole chain |
| Calls lost soon after another call | fewer | we do our own placing, and tested it on two made-up whales |

**What the test cannot do:** callers have no names. "Another whale" means a second place 5 to 15 km away.

## Data

Yack, T. M. and others (2026), *Validated acoustic dataset for North Atlantic right whales in Cape Cod Bay*, [Zenodo 10.5281/zenodo.20059427](https://doi.org/10.5281/zenodo.20059427), CC BY 4.0. No request to be asked before use. Seven to twelve recorders on the sea floor with one clock, 7 to 10 km apart, springs of 2007 to 2013. We read three tables a year from inside the archive: every sound that the authors' finder took for an up-call, for each recorder; the places of the recorders; the authors' own placed calls. [Checksums](inputs.sha256). Nobody here listened to the sound.

**Years are split before any timing was looked at.**

| Use | Years | Why |
| --- | --- | --- |
| Choosing everything | 2009, 2010, 2012 | Already used in print or here: 2009 (Kang et al. 2026), nine days of 2010 (T-2761), four days of 2012 (Urazghildiiev and Parks 2014) |
| **Scored once** | **2007, 2008, 2011, 2013** | Only totals and couples 120 to 300 s apart were looked at |

## Why we do not use the authors' placed calls

Found on the three choosing years:

- **A blind spell of 20 to 30 s.** The authors' program first groups sounds of all recorders and places a call after that. In three years, 1 of 3,259 gaps between 1 and 40 s is shorter than 8 s, and few are under 20 s, at every distance between the calls. That is the very window of the question, and the hole T-2761 met.
- **Wrong places.** We placed 3,341 of their calls again. In 446 (13%) the two places lie over 4 km apart. There, 3.2 to 3.6 recorders have a sound when their place says so, and 5.4 to 6.1 when ours does.

So we go one layer down, to the sounds at single recorders, and place the calls ourselves.

## From sounds to calls

1. **Arrival:** a sound at one recorder. Sounds that start within 1 s of the one kept before count as one.
2. **Place.** Take each arrival as the first of a call. Try places every 0.5 km up to 8 km from that recorder, sound at 1.45 km/s (it gave the smallest misfit in 2012). A recorder fits if it has an arrival of like pitch (mean frequency within 30 Hz) within 0.5 s of the moment due. The place with most recorders wins, then the best fit, then the place is refined by least squares. No recorder may be off by more than 0.25 s. At least 4 recorders.
3. **Each arrival serves one call.** Calls with most recorders are taken first, then those that fit best.
4. **Use a call** if 5 or more recorders placed it, it lies under 6 km from a recorder, and no break of over 30 minutes in all sound lies within 330 s.
5. **Crowding rule:** use it only if at most 2 of its recorders had another arrival within 9 s of it.

**Why step 4 asks for 5 recorders.** With every recorder moved by its own minutes, so that no true call is left, exactly 4 recorders still "place" 23, 17 and 64% as many calls as in the real years 2009, 2010 and 2012. With 5 or more it is 1, 1 and 6% ([output](chain.txt)).

**Why the crowding rule.** A whale that calls every 4 s sends its next call before the last has reached the far recorders. The sounds can then be joined wrongly, and one whale appears all over the bay. In 2010, 10 to 30 s after an arrival, we saw 772 calls where 343 were due; with the rule 15 where 17.4 were due ([output](choosing-years.txt)). One made-up whale calling every 3.7 s gives 352 false couples without the rule and 1 with it ([output](one-whale.txt)). The rule cannot remove a couple because its two calls are close: in a couple 10 s or more after arrival, the two calls are 10 s or more apart at *every* recorder.

**Does the chain lose the second call?** Two made-up whales with no link, 6 to 14 km apart: 969 couples in the window, 965.6 due (four kinds of day: 252 of 259, 208 of 227, 241 of 231, 268 of 249). Not in this trial: a recorder catches a call a little less well for some 10 s after its last sound (2012: 67% of calls 5 to 8 s after it, 68% at 12 to 20 s, 70% at 40 to 80 s; 2010: 37, 45 and 50%; 2009: 53, 62 and 58%, [output](chain.txt)). In our window at least 10 s have passed. What is left can only lower the ratio a little, so it works against "sooner" and could help "later".

## Measure

- **Couple:** two used calls, 5 to under 15 km apart. Arrival = the earlier call's time + distance / 1.45 km/s.
- **Seen:** couples whose second call comes 10 to under 30 s after the arrival.
- **Usual:** couples 120 to under 300 s before or after the arrival, scaled to 20 s.
- **Worlds without a link:** calls within 3 km and 10 minutes of each other are chained into one source. Each source is moved by its own 5 to 15 minutes, either way, with its arrivals, and the crowding rule is applied anew. 999 worlds.
- **Ratio** = seen / usual, divided by its mean in these worlds. **Due** = usual times that mean.
- **Unit:** the day (UTC minus 5 hours). The 95% range comes from drawing whole days and whole weeks again, 2,000 times each, and taking the wider end.

**Mirror in time.** Every couple has an earlier and a later call and no names, so swapping roles gives the same number: the main count has no direction to test. We print a mirror for the ends of spells: calls 10 to 90 s after a call that *opens* a spell, against calls that *close* a spell 10 to 90 s after another whale's. An answer raises the first more. It does not decide.

## Counts, blind to the answer

| Year | Placed, 4 or more recorders | 5 or more, near, away from breaks | Not crowded: **used** | With another whale 2 to 5 minutes off | Couples usual in 20 s | Days with any |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2007 | 3,789 | 306 | 189 | 7 | 0.6 | 2 |
| 2008 | 16,307 | 5,838 | 4,412 | 1,173 | 100.6 | 58 |
| 2011 | 5,727 | 2,220 | 1,396 | 402 | 39.2 | 20 |
| 2013 | 6,522 | 3,114 | 2,209 | 641 | 61.4 | 35 |
| **Scored** | 32,345 | 11,478 | **8,206** | **2,223 (27%)** | **201.8** | **115** |

2007 had seven recorders and adds almost nothing. The claim concerns the 27% of calls with another caller about. Silent whales are not in the table.

## Rule

- **They answer (sooner):** ratio at least 1.15, range above 1, at most 2% of worlds as high, at least 1.08 without the day and without the year that carry most, and at least 1.05 times the ratio 30 to 90 s after arrival.
- **They wait (later):** ratio at most 0.80, range below 1, at most 2% of worlds as low, at most 0.87 without that day and that year. As in T-2751.
- **No change that matters:** the whole range lies between 0.80 and 1.25.
- **Undecided:** anything else.

## What could this study detect?

Made-up seasons from the four scored years with every source moved in time, so no real timing is used. 400 runs with no link, 100 of each other kind, 49 worlds each ([output](made-up.txt)).

| Made-up season | Sooner | Later | No change that matters | Undecided | Ratio, mean (middle 90%) | 30 to 90 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No link | 1% | 0% | 80% | 19% | 1.00 (0.90 to 1.10) | 1.02 |
| 5% of calls placed 5 to 15 km wrong | 2% | 0% | 80% | 18% | 1.03 (0.92 to 1.14) | 1.06 |
| 10% placed wrong | 7% | 0% | 76% | 17% | 1.07 (0.95 to 1.16) | 1.10 |
| 20% placed wrong | 3% | 0% | 61% | 36% | 1.10 (1.01 to 1.18) | 1.14 |
| Shared busy spells of about 1 minute, half the calls outside them missing | 0% | 0% | 38% | 62% | 1.02 (0.91 to 1.15) | 1.02 |
| The same, 3 minutes | 5% | 0% | 27% | 68% | 1.05 (0.91 to 1.20) | 1.04 |
| The same, 10 minutes | 2% | 0% | 40% | 58% | 1.03 (0.87 to 1.15) | 1.04 |
| **3 of 100 heard calls get an answer** 10 to 30 s after | 19% | 0% | 42% | 39% | 1.11 (1.00 to 1.25) | 1.02 |
| **5 of 100** | 72% | 0% | 5% | 23% | 1.22 (1.10 to 1.33) | 1.03 |
| **10 of 100** | 100% | 0% | 0% | 0% | 1.35 (1.25 to 1.46) | 1.02 |
| 20 of 100 | 100% | 0% | 0% | 0% | 1.56 (1.46 to 1.65) | 1.03 |
| 10 of 100, but 30 to 90 s after | 2% | 0% | 81% | 17% | 1.01 (0.91 to 1.12) | 1.13 |
| **30% of calls due in the window come 20 to 90 s later** | 0% | 21% | 7% | 72% | 0.84 (0.75 to 0.94) | 1.04 |
| **50%** | 0% | 86% | 0% | 14% | 0.72 (0.63 to 0.81) | 1.06 |
| 70% | 0% | 99% | 0% | 1% | 0.59 (0.51 to 0.68) | 1.08 |

**False yes:** 0.75% (3 of 400) with no link, at most 7% with the planted faults. **Found:** 5 answers to 100 heard calls in 72%, 10 in every run. T-2761 put about 10% of calls down to a neighbour's; if those came within 10 to 30 s, this test would see it. **A "no change that matters"** comes in 5% of seasons with 5 answers in 100 and in none with 10, but in 42% with 3. Waits are seen less well: when half of the calls due are put off, 86%.

The ratio is no share of calls answered: 10 answers to 100 heard calls give 1.35 here.

## Planned rows that do not decide

Steps after the arrival (10-15, 15-20, 20-30, 30-45, 45-60, 60-90, 90-120 s); distances (0-2, 2-5, 5-7.5, 7.5-10, 10-15, 15-30 km); up to the end of March, before most humpbacks sing, and April and May; only calls with a second call within 2 km in the hour before or after; crowding rule at 0, 1, 3 and without it; ends of spells; every year. After the score: the three choosing years and the nine days of T-2761, scored apart.

## What was seen before this plan

On the choosing years everything ([output](choosing-years.txt)). Their main ratios: 0.95 (41 seen, 42.9 due), 0.86 (15, 17.4) and 0.99 (60, 60.4). On the scored years the counts above. The rule changed on made-up seasons. "Sooner" first asked for 1.25 and found 5 answers in 100 calls in only 26 of 100 runs, so it now asks for 1.15. And the ratio is divided by worlds without a link since a trial with two steady callers showed that the crowding rule alone can lower it to 0.6.

## What it cannot show

- An answer within 10 s of arrival, or a slow one spread over minutes.
- Answers over less than 5 km, where one whale and two cannot be told apart. T-2761 cites a reach of about 3.8 km.
- What happens in the busiest minutes: the crowding rule drops them.
- That a call means something, or anything about sperm whales.

## Run

`IN` and `WORK` lie outside the repository. Python 3.14, numpy.

```sh
python3 -I places.py fetch IN
python3 -I places.py build IN WORK 2007 2008 2009 2010 2011 2012 2013
python3 -I places.py counts WORK 2009 2010 2012 2007 2008 2011 2013
python3 -I places.py chain IN WORK 2009 2010 2012
python3 -I places.py one-whale IN
python3 -I places.py made-up WORK 100 1 2007 2008 2011 2013
python3 -I places.py score WORK 2007 2008 2011 2013
```
