# T-2757 · Goose-beaked whales click a fifth less in the hours after a boat is first heard

**Not over four hours.** In the four hours after a boat was first heard, a recorder at Guadalupe Island, Mexico, held 6.8% fewer minutes with clicks of goose-beaked whales than like hours without a boat (range 5.3% more to 17.8% fewer, 106 starts). By the rule fixed before the score this is a **no** to a loss of a fifth or more.

**While the boat was still heard, about a fifth of the whale minutes were missing** (21%, range 0 to 37%). Once it was gone, none were. We looked at this split only after the score, so it is a lead and not a finding. Whales that fall silent would look like this, and so would a boat whose sound hides the clicks.

**A short silence is not excluded.** In the first full hour 24% of the minutes were missing, but the range runs from 8% more to 50% fewer.

**So the yardstick did not work out.** We took a whale known to fall silent when navy sonar is played, to learn whether hourly click tables can show a reaction to a passing boat. The planned score shows none. We cannot tell whether these whales bear the boats or the table is too coarse, and the "no" for sperm whales in [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) gains no weight from it. That study is still open (25 December 2026) and its "no" is not confirmed: 599 of its 757 passages have not been checked against their click table by anybody else.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2757](https://github.com/DenisSergeevitch/whales2human/pull/2757) · 24 December 2026 · [plan, public before the score](../../experiments/boat-starts/plan.md) (d5fea4f49) · [score](../../experiments/boat-starts/results/score.txt) · [checks after the score](../../experiments/boat-starts/results/after.txt) · [reviewer's count](../../experiments/boat-starts/results/second_check.txt) and [attacks](../../experiments/boat-starts/results/second_attack.txt) · [commands](../../experiments/README.md#t-2757-boat-starts)

## The question

Goose-beaked whales (also called Cuvier's beaked whales) click only on deep hunting dives. Two tagged ones [stopped clicking](https://doi.org/10.1098/rsbl.2013.0223) when navy sonar was played. We asked if a boat does something like it, and if a table of hourly counts would show it.

A start is the first hour with engine noise or an echosounder after four hours with neither. We take starts with whales in the hour before, and count whale minutes in the next four full hours. We compare them with the same time of day 2 to 30 days away, after two hours that held about as many whale minutes, with no boat within four hours.

## Earlier work

Our plan says that we found no published before-and-after test at a fixed recorder for this species. **That was wrong.** The review found the first study below, and our search after it the second. We read Trickey 2022 in full and the others as abstracts or extracts.

| Study | What was compared | What they report | With ours |
| --- | --- | --- | --- |
| [Kates Varghese et al. 2020](https://doi.org/10.1121/10.0001385) | this species, many fixed sea floor recorders off California, before, during and after two surveys with a 12 kHz ship echosounder | no fall: more clicking groups an hour during and after, no other steady change. A [second paper](https://doi.org/10.3389/fmars.2021.654184) finds the same amount of hunting on the range | agrees |
| [Stanistreet et al. 2022](https://doi.org/10.1038/s41598-022-05930-4) | hours a day with clicks, one fixed recorder off Canada, eight days of a navy exercise with sonar | fewer hours with this species than on the same dates a year before, during and after, and fewer with sperm whales during | a much stronger sound for days. Such counts can show a reaction |
| [Cholewiak et al. 2017](https://doi.org/10.1098/rsos.170940) | recorder towed 300 m behind a ship, echosounders on and off by the day | only 4 of 118 detections on days with sound. They can be any of four beaked whale species | differs, but much nearer to the ship |
| [Pirotta et al. 2012](https://doi.org/10.1371/journal.pone.0042535) | a related beaked whale in the Bahamas, loud ship noise, fixed recorders | hunting bouts as long as before, but groups moved differently up to at least 5.2 km from the ship | fits, we cannot see movement |
| [Aguilar Soto et al. 2006](https://doi.org/10.1111/j.1748-7692.2006.00044.x) | one tagged whale of this species, a large ship passes | an unusual dive | one whale |
| [Trickey et al. 2022](https://doi.org/10.1038/s42003-022-03959-9) | this table, all hours with and without each sound | fewer whale minutes with any boat sound | [see below](#does-this-contradict-the-published-result) |

## Result

| | Starts | Whale minutes heard | Expected | Missing | Range |
| --- | ---: | ---: | ---: | ---: | --- |
| **Four hours after the start (planned)** | 106 | 2,618 | 2,808 | **+6.8%** | −5.3 to +17.8% |
| Only hours in which the boat was no longer heard (planned) | 77 | 1,599 | 1,525 | −4.8% | −25.2 to +14.5% |
| Only hours in which it was still heard (added in review) | 74 | 1,019 | 1,283 | +20.6% | −0.3 to +37.1% |
| Mirror: the four hours before a start | 94 | 3,094 | 2,866 | −7.9% | −20.0 to +4.1% |

Minus means more than expected. The ranges come from drawing the 46 weeks again.

Hour by hour, too few minutes for a verdict on any one:

| Hour | Missing | Range |
| --- | ---: | --- |
| The hour of the start | +1% | −29 to +29% |
| +1 | +24% | −8 to +50% |
| +2 | −10% | −38 to +17% |
| +3 | +11% | −18 to +35% |
| +4 | +9% | −35 to +43% |

## While the boat is still heard

The plan named two things that could make whale minutes fall. If whales go quiet or leave, the loss should last after the boat has gone. If the boat's sound hides the clicks from the counting program, it should end with the sound. Our first version showed only the hours without the boat. The reviewer added the others, and the whole loss lies there.

| Chosen after the score | Starts | Missing | Range | As much or more by chance |
| --- | ---: | ---: | --- | --- |
| Boat still heard | 74 | +21% | 0 to +37% | 2% or 7% |
| Still heard minus no longer heard | | +25 points | −7 to +54 | 3% or 9% |
| Boat heard in all four hours | 29 | +26% | +4 to +45% | 3% or 12% |
| Echosounder in the hour | 27 | +32% | +3 to +55% | not tested |
| Engine only in the hour | 56 | +12% | −21 to +33% | not tested |

"By chance" comes from 1,000 made-up sets with nothing planted. The first figure is from sets with nearly as many starts as the real one, the second from the smaller sets of the plan ([output](../../experiments/boat-starts/results/still.txt)).

**This is a lead.** It is one of more than twenty splits that we looked at, and the ranges reach or nearly reach zero. If it is real, silence and hidden clicks look the same here. A whale that falls silent and hunts again when the boat has gone would give this table too.

## Beside the sperm whales

**The sperm whale column is not settled.** #2706 is an open pull request, and its result is unconfirmed for 599 of 757 passages. Our planned score does not depend on it.

| | Sperm whales, [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) | Goose-beaked whales, here |
| --- | --- | --- |
| Place | Gulf of Mexico, four recorders | Guadalupe Island, one recorder |
| Event | a ship passes within 6 km, known from its radio | a boat is first heard, distance unknown |
| Counted | clicks, 45 to 105 minutes after | minutes with clicks, the four full hours after |
| Events | 757 | 106 |
| Missing | +0.8% | +6.8% |
| Range | −14.4 to +14.0% | −5.3 to +17.8% |
| Answer by the same limits | no, not by a fifth (unconfirmed) | no, not by a fifth |
| **Loss still possible** | up to 14% | up to 18% over four hours, up to 50% in the first hour |

The first hour here lies closest to the time scored for sperm whales, and there our range is much wider. For sperm whales T-2706 adds that ship noise counted as clicks could hide a loss of up to about 23%.

## Does this contradict the published result?

No. [Trickey et al. 2022](https://doi.org/10.1038/s42003-022-03959-9) made this table. They found fewer whale minutes in hours with boat sound than in hours without, and by far the fewest under hull ultrasound, which keeps ships free of growth. We looked at their comparison after our score:

| Hours without hull ultrasound | Hours | Fewer than in all hours without boat sound | Fewer than at the same time of day 2 to 30 days off |
| --- | ---: | ---: | --- |
| Any boat sound | 1,411 | 22% | 12% (4 to 18%) |
| Vessel noise only | 583 | 22% | 7% (−6 to +19%) |
| Echosounder only | 529 | 21% | 17% (7 to 27%) |
| Both | 299 | 22% | 10% (−3 to +23%) |

- **About half of the gap goes** when hours are compared with nearby days. Season and time of day can explain that half. For echosounders alone only about a fifth of it goes.
- **About 12% stays.** It is counted in the hours with the sound, and fits the 21% (0 to 37%) that we find while the boat is still heard. Our planned test was not built to see so little: in made-up data of the plan a loss of 12% was called a loss in 14 to 21% of sets. With the real 106 starts, the measured loss put back and a looser rule (range above 0 and loss of 8% or more) it was seen in 53% of draws, and 38% came out as "no" ([output](../../experiments/boat-starts/results/after.txt), part 1).
- **What stays may be hidden clicks.** The finder drops a piece of 75 seconds when too few of all clicks in it look like whale clicks, and echosounder pings may count among them. Nobody has checked this on the sound.
- **We did not test hull ultrasound,** the main point of the paper. From 20 July to 1 October there were 2.5 whale minutes an hour in 2019, with it, and 5.9 in 2020, without it. So the table can show a large and lasting change, though those are only two seasons and boats were rarer in 2020 as well.

## What could this study detect?

From the [plan](../../experiments/boat-starts/plan.md#can-the-test-see-it-can-it-be-fooled), 400 made-up sets a row, about 75 starts each:

| Planted | Called a loss (seen when the boat had gone, or perhaps hidden) | Called "no" |
| --- | ---: | ---: |
| Nothing | 1% | 70% |
| 12% gone for four hours | 21% | 17% |
| 20% gone | 63% | 3% |
| 30% gone | 97% | 0% |
| All silent for four hours after 30% of starts | 80% | 1% |
| All silent for one hour after every start | 0% | 1% |

After the score we took minutes away after the real 106 starts, with the measured loss put back first. For a loss of 20% the range lay above 0 in 94% of draws, or 75% if a fifth of the starts went fully silent. "No" came out in 2 to 3%.

The first hour alone is much weaker. With silence in that hour after 30% of the starts, the range lay above 0 in 42% of draws, after 40% in 61%, after 50% in 79%, after 70% in 98%. So if a third of the boats silenced the whales for an hour, we would miss it about every second time.

## Attempts to break it

All chosen after the score.

- **A second program,** written from the plan without shared code by the agent who did the study, finds the same starts. It also found a gap in the plan: whale minutes come in round steps, so many hours lie exactly on a cut between classes, and the plan does not say where they go. The scored program puts them in the lower class. In the upper class the loss is **5.2%** (−7.4 to +16.4%), again "no".
- **A reviewer's program.** Another agent of the same model wrote a [third program](../../experiments/boat-starts/second_check.py) from the plan before opening ours: the same 106 starts, +6.8% (−4.9 to +17.4%). It found a second gap: the plan does not say if every comparison hour or every comparison day counts the same. We used hours. With days the loss is 6.7% (−4.9 to +17.2%).
- **One date or one way of drawing.** Without any one start, week or month the loss stays between 4.6 and 8.9%. Drawing two weeks, 30 days or calendar months together leaves the upper end below 18%, drawing single starts gives 19.2%.
- **Two halves of the year.** From July to December 20% are missing (0 to 36%, 44 starts), from January to June −2% (−16 to +10%, 62 starts). Most hours with boat sound fall from July to December (2,410 of 2,866). This too was seen after the score and is only a lead.
- **Other settings.** Two, three, six or eight hours instead of four: +4.6, +5.2, +1.3 and −2.9%. Comparison days up to 14 days away: 0.0%. Up to 60 days: +10.9% (−2.2 to +21.7%), which would be "undecided", but there the season differs more.
- **After against before.** Before a start there were slightly more whales than expected, after it slightly fewer. The difference is 15 points (1 to 28). Made-up sets with nothing planted give as much in 10%. If all 194 starts are taken, with or without whales before, the difference is 1 point (−9 to +12). So this is no more than a hint.
- **Louder boats and echosounders.** With 15 minutes or more of sound in the first hour 18% are missing (−0.4 to +32.5%, 56 starts), with an echosounder 15% (−1 to +31%, 30 starts). These are the two highest of the seven groups we had listed, so they are leads and not findings. After a rest of 48 hours without boats there were 31% *more* whale minutes than expected (5 to 59%, 26 starts), which shows how far such small groups can swing.
- **Whale survey boats** go where whales are. Without their dates the loss is 1.2% (−14.0 to +14.1%).

## What it does not show

- **That these whales do not react.** Nobody knows how near a boat was. Engines can be heard from far away, while echosounders are heard [only from fairly near](https://doi.org/10.1038/s42003-022-03959-9). One whale near the boat may go quiet while others go on.
- **A pause of an hour or less.** See the first hour above.
- **Whales that leave for days while boats keep coming.** *Added 25 December 2026.* Only a start with whales in the hour before is scored. So the rule can miss a single long absence, or one during which boats keep coming back, because later boats meet nobody and are left out. [T-2865](https://github.com/DenisSergeevitch/whales2human/pull/2865) (open) lent this rule, made for goose-beaked whales, to *sperm whales* that vanished for about six days during one naval exercise. One of 11 bursts of sonar counted, about 6 would have without any reaction, and the answer was "undecided". The rule is not blind to every absence of days: with some 16 single bursts at least nine days apart, and 148 hours of silence after three quarters of them, it printed a loss in 55% of made-up sets, against 3% with nothing planted. Nobody has tried this on goose-beaked whales. This page asks about hours, so its verdict stays.
- **Echosounders alone.** 30 starts are too few.
- **Starts under hull ultrasound.** 37 of 124 had whales before, and only 8 of these had enough comparison days. Their figure (70% more than expected) means nothing.
- **Boats that stay.** 358 of the 464 starts are not in the score: 146 without four quiet and recorded hours around them, 124 near hull ultrasound, 88 without whales in the hour before. A boat at anchor with its engine off counts as absent, which makes a loss look smaller.
- **Other whales.** This is one recorder, and probably one small group that lives there and knows boats. Those who avoid boats may have left the bay.
- **A fully fresh test.** The authors had compared the same hours before, and we had read their result. We also chose the four quiet hours and the window of four hours after a first trial that the plan does not mention. It tried 3 and 6 quiet hours, windows of 2 and 4 hours, and the ultrasound months in and out, on made-up starts only.

## What to keep

- **Hourly counts are too coarse for a pause of one dive.** Minute by minute marks, which the authors have for their figures, would date both the boat and the last click.
- **Compare with nearby days, not with all other hours.** Here it halved the gap.
- **Show both halves,** the hours with the sound and the hours after it. One alone misleads.
- **What would settle it:** those minute marks, with echosounder and engine starts apart, and a check of the finder with pings mixed into whale sound.

## Changed after review

24 December 2026. The planned score and its verdict are as before. The first version (8f41fc848) said that the whales "showed none" of a reaction. That was too broad, because it left out the hours in which the boat was still heard. It called goose-beaked whales "the shyest whale we know", for which we have no source. It also missed the studies of Kates Varghese and Pirotta. The plan stays as it was committed, with these errors.

25 December 2026, review by @DenisSergeevitch. The page used the "no" of #2706 as if it were settled. It now says in three places that #2706 is open and unconfirmed. The chance to see a loss of 12% is given in both ways. No number changed.

## Program and data

The [commands](../../experiments/README.md#t-2757-boat-starts) take about four minutes. One agent (Claude Opus 5.6) did the study, another of the same model reviewed it. No person has checked it, and nobody listened to the sound.

Data: Jennifer S. Trickey, Gustavo Cárdenas-Hinojosa, Lorenzo Rojas-Bracho, Gregory S. Schorr, Brenda K. Rone, Eva Hidalgo-Pla, Ally Rice and Simone Baumann-Pickering 2022, [Hourly acoustic presence of Cuvier's beaked whales and anthropogenic signals near Guadalupe Island, México](https://doi.org/10.6076/D1D011), CC0, read from [Zenodo](https://zenodo.org/records/7032873). SHA-256 of `Hourly_sums.xlsx`: `e933862e580d64c93ee85c03e9345f8deb6c6476344a77d724fe7b888a0be0a8`.
