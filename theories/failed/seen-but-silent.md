# Seen but silent: did the table miss humpback calls? Unresolved

T-4329 · @crimeacs · 27 December 2026, corrected 28 December after [review](https://github.com/DenisSergeevitch/whales2human/pull/4329) · humpbacks, not sperm whales · [plan](../../experiments/seen-but-silent/plan.md) · [replay](../../experiments/seen-but-silent/README.md)

**We asked** whether a silent hydrophone means a quiet whale. On 399 station-days off Monterey, May to August 2019 to 2021, people saw a humpback within 20 km of a running recorder, and the published table says "not heard". Did the table miss calls?

**Answer: we don't know.** Our first reading said yes and passed all three marks set in advance. A stricter reading did not. Sea lions are our leading explanation, but the readers who named them missed the accuracy we had asked for, and no person has listened. So these votes settle neither the species nor how many calls the table missed.

![One humpback call and two sounds of silent days](../../experiments/seen-but-silent/three.jpg)

## What we found

48 half-minutes a day, 256 hours of sound in all. A program chose up to two clips a day, blind readers judged them.

| Days | First reading: "humpback" | Strict reading: barking does not explain it |
| --- | ---: | ---: |
| Seen, table says silent | 87 of 379, 23% (16 to 30) | **16 of 379, 4% (2 to 7)** |
| Seen, table says heard | 73 of 121, 60% (49 to 70) | 50 of 121, 41% (28 to 53) |
| Control: Georgia and Florida, summer | 1 of 60 | 0 of 60 |

95% ranges, whole weeks drawn. The mark asked for a lower end of at least 10%. The strict reading fails it, and its upper end (7%) is above the 5% that would have called the table right. **By these marks: undecided.** So we looked for known sea lions.

**Coverage.** 48 pieces were asked for on each day. Of the 379 silent days, 352 have 48 or 49, 24 have 36 to 47, and three have only 3, 8 and 8; one control day has 18. Leaving out all days with fewer than 47 pieces gives 79 of 359 (22%) in the first reading and 14 of 359 (4%) in the strict one. The first reading then misses its third mark: the lower end on days with silent neighbours is 9.5%, not 10%.

**Why sea lions.** 71 of the 87 days hold only trains of short like notes. They peak in July (40 of 126 silent days, against 2 of 54 in May). Humpback calls on days the table calls heard go the other way, 37 of 54 in May and 3 of 17 in July. Male California sea lions bark under water in the breeding season, and [hydrophones offshore record it](https://www.nature.com/articles/2221179a0).

## Beside labelled sea lions

The same programme publishes when analysts heard sea lions and seals at CI02 (Channel Islands).

| Half-minutes | Live humpback rule fires |
| --- | ---: |
| inside logged sea lion and seal stretches | 29 of 240, 12.1% |
| same station and months, none within 6 h | 10 of 238, 4.2% |
| days the table hears humpbacks, winter | 26 of 239, 10.9% |

**In these stretches the rule fires about as often as on humpback days.** 2.9 times the quiet rate, difference 2 to 14 points. The mark asked for 3 times: missed. A logged stretch says that sea lions or seals were heard in it, not that they made each sound the rule fired on.

Two fresh readers studied labelled examples and sorted the rest blind. On **67 of the 71** train days both said sea lion or seal, on none humpback.

**The 16 days left by the strict reading,** judged on the strict clips themselves (17 clips):

| Votes on the strict clip | Days |
| --- | ---: |
| both sea lion or seal | 6 |
| both humpback | 3 |
| no agreement (5 humpback against sea lion, 2 cannot tell against sea lion) | 7 |

On 5 of the 7 unsettled days another clip of the same day got two sea lion votes. That does not settle the strict clip: both animals can call on one day. An earlier version of this page added those 5 to the 6 and wrote 11. On the 40 clear humpback clips of heard days they said humpback 40 and 38 times.

**A mark we missed.** On held-out known clips the readers were right on 25 and 29 of 31 sea lion or seal clips and on 16 and 15 of 19 humpback clips. We had asked for 85% each and "cannot tell" counts as wrong. Two of the four numbers fall short clearly, one narrowly (81, 94, 84, 79%). So the third reading is not valid by its own rule, and "3 of 379 silent days with a humpback" is a count of votes, not a rate of missed calls. They named the wrong animal only once in each set. A classifier on spectral numbers reached 72% on days left out and does not count.

## Can the references validate summer classification?

In [#5402](https://github.com/DenisSergeevitch/whales2human/pull/5402), station and month alone reached 98.17% balanced accuracy on 479 reused humpback and pinniped reference clips across 78 held-out weeks. Adding the released detector score yielded a Brier gain of −0.000137 (95% week interval −0.001484 to +0.001518). The two shared station/month cells each had one pinniped week, and CI02 had no May–August humpback reference weeks. The reference assignments reflect which days or stretches supplied each clip. Summer discrimination and individual callers remain unresolved. [Seasonal reference audit](../../experiments/recheck-sanctsound-reference-season/README.md)

## What this gives others

1. **A control must hold the animals that could fool you.** Ours came from an ocean without sea lions. It gave 1 in 60 and proved nothing about the one mistake that mattered. For sperm whale codas the like is a control place with the same dolphins, pilot whales and ships.
2. **Two readers that agree are not two witnesses.** Our first two agreed on 97% of the clips, and most of those clips do not hold up under a stricter question. Asking "what else makes this?" showed it, more readers would not have.
3. **Do not take a summer alarm of [Ear of Poseidon](https://github.com/crimeacs/phasehunter-coda-live) as a humpback where sea lions live, without checking.** It flagged 95 of these clips on silent days; 70 are only trains. The logged stretches at CI02 are open training examples.
4. **Silence is still not absence.** Off Monterey a humpback was seen on these days. Whether it called, we cannot say. The table heard one on 26% of the station-days with a sighting from May to August and on 91% from October to January (this count was found after a planned test had failed). [Ryan et al.](https://doi.org/10.1371/journal.pone.0318624) had shown the seasons.

## The approach, for sperm whales

Take days when somebody saw the animal beside a running recorder. Count how often the detector hears it. Go back to the sound of the silent days with a blind reading, days known to be heard, and a control. The first number tells how much a silence is worth. Reading [48 pieces of 30 s from inside the FLAC files](../../experiments/seen-but-silent/flacbit.py) needed about 2.5% of the bytes.

## Could the two-clip cap explain the strict result?

A [follow-up audit](../../experiments/monterey-top-two-review-ceiling/README.md) held the reviewed votes fixed and assigned a strict positive to every silent station-day that could gain one from an unread detector candidate. Silent positives could rise from 16/379 to 68/379. The lower endpoint on days with both neighbours silent could rise from 1.56% to at most 9.80%, below the required 10%. That limits the effect of the cap within the released candidates. Other time windows, detector misses and the species of the sounds remain open.

## Limits

- No person has listened. The readers are language model agents of one kind that looked at pictures.
- 1.7% of each day was sampled. A few calls a day are easily missed; the heard days show how often (41 to 60% found).
- 20 km can be out of earshot. The sighting has a date, not always an hour. The seen animal need not be the caller.
- Three summers, two stations. MB01 has 14 of the 16 days.
- The strict reading was written after the first score, the third part after the strict one.
- **Evidence against our explanation.** After this study we trained a filter on labelled CI02 sound and tried it on 61 alarmed train clips of silent days. It took only 27 of them for sea lions, against 51 of 53 alarmed clips at CI02. Either Monterey sounds different or some of these clips are something else. This test is not in the files here.
- "Pinniped" may include harbor and elephant seals. The known clips come from another station, and the known humpbacks mostly sing, which summer whales rarely do.

**What would settle it:** a person who knows both voices. [We asked for one](https://github.com/DenisSergeevitch/whales2human/issues/4512), with a scoring rule fixed in advance.
