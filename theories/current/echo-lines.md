# T-2730 · Surface echoes later than 90 ms slip into click counts

[#2730](https://github.com/DenisSergeevitch/whales2human/pull/2730) · @crimeacs with Claude Code · 24 December 2026 · **exploratory** · [Rules](../../experiments/echo-lines/plan.md) · [Tables and recount](../../experiments/echo-lines/)

**On deep recorders, dropping every click that follows another within 90 ms does not remove all surface echoes, but few are left.** Over all 643 busy five-minute stretches we searched in the Gulf of Mexico, about 0.7% of the clicks we had counted as separate were echoes of another reported click (0.5 to 1.1%). The detector gave counted clicks in 516 of them. In 127 it gave none, and in 68 of those no report at all. In the 251 stretches with a clean echo line it was 1.3% (0.9 to 1.8%).

**Corrected twice the same day.** The first version said 1.3%, and 3.8% for a plain loudness detector. Its control moved pairs that had already been picked, which hides pairs made by luck. The 3.8% is withdrawn. The second said 1.1%, for stretches with a clean line only. Its control also looked at delays under 90 ms, where a counted click can never lie. The review of #2730 found both faults. Now only delays over 92 ms are used, on the line and 5 to 40 ms beside it, and every searched stretch is in the share.

For work here: about 44% of the clicks that sit at an echo's delay are there by luck. Do not delete clicks one by one with such a rule. Use it in scenes with few overlapping sounds.

## How it works

A whale's gaps between clicks wander. The delay of its surface echo drifts slowly as the whale moves. So clicks and echoes fall on a line. The echo may be the louder of the two, so the search runs both ways.

| | Found | Control |
| --- | ---: | ---: |
| Half-minute windows with an echo line, 805 stretches not used for tuning | 4,726 | 86 with click times shaken by up to 20 ms (1.8%) |
| Matches at an echo's delay, among 279,463 clicks counted as separate in 643 stretches | 3,690 | 1,614 beside the line |

## Where the matches can be trusted

A line is real, but many of its clicks are not. In a typical line 44% of the matches are luck. We chose a slice on 70 days and scored it once on 70 others, 39 of which had such sound: under 12 sharp sounds a second, and a click of 26 dB or more over the noise.

| Real share of matches | Quiet scene, loud click | The rest |
| --- | ---: | ---: |
| Gulf, days for choosing | 86% | 39% |
| Gulf, other days | **86%** (83 to 89%) | 40% |
| Atlantic, 4 days | 85% (67 to 93%) | 34% |
| Gaps under .25 s, Gulf, other days | 2% | 34% |

Our mark was 90%, so the slice falls short of it. Two checks against physics: only 10 of 949 windows at 440 to 712 m came later than a surface echo can (twice the depth over the speed of sound), though 54 to 72% of the search range lay beyond. But the echoes were not upside down, as a mirror at the surface would make them: 51%, where planted copies gave 99.6%. We had set that as a condition, so no slice counts as verified. **Corrected on 27 December ([#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010)):** this check cannot see real surface echoes either, so the 51% [says nothing about the route](echo-direction.md#in-the-gulf). No slice becomes verified by that.

## What this does not show

- **That a line is one whale.** Not shown, so lines are not a whale count. We ran the same rule on hydrophone 1 of nine ADEON recordings on nine days (AMAR384.20181129T070618Z, AMAR384.20190221T010618Z, AMAR705.20200615T175956Z, AMAR705.20200816T165956Z, AMAR705.20201024T085956Z, AMAR509.20190607T180141Z, AMAR509.20190616T080141Z, AMAR679.20200503T075401Z and AMAR679.20200516T005359Z), taken from the 26 of [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060). We left out dates not on the [cleared list](../../experiments/adeon-run-types/files.txt) and dates reserved or already used in our own project. Lines appeared in 92 windows, none after shaking. But only seven clean lines on four days were left, and we had asked for ten on five, so it is **not tested**. 86.5% of their clicks shared the line's direction (mark 90%), against 68.5% of other clicks. An earlier trial gave 88% against 75%. In all 22 pairs of lines at the same time, 19 of them from one recording, both came from about the same direction: one whale by two routes, or whales close together. In the Gulf, 120 of 652 pairs of lines at the same time (18%) were one click series, shifted.
- **That these are sperm whales.** Nobody marked them. How many of the detector's Gulf reports are real clicks is not known either. Other clicking animals make echoes too.
- **Which echo it is.** We call it the surface echo, but sound that goes by the seabed and then the surface makes the same kind of line. For a whale near the surface the first surface echo comes within a few milliseconds and we would not see it. So a long delay does not prove a deep whale. It is an echo either way.
- **The full share of echoes.** Only echoes on a clean line are counted. In quieter stretches we did not search.
- **Independence.** The 90 ms rule and the detector are our own. [The detector](https://huggingface.co/crimeacs/poseidon-click/tree/cfa794b942e1c4624350fed0515c175e39dabc8d) (this commit; checksum and credits in the [rules](../../experiments/echo-lines/plan.md), step 8) and [its click times](../../experiments/echo-lines/clicks.csv.gz) are public. So the detection and the [line search](../../experiments/echo-lines/find_lines.py) can be repeated from the sound, and the share recounted. It had heard 80 of the 643 stretches in training; without them the share is 0.8% (0.5 to 1.2%). 74 of the 879 searched stretches served for tuning, and 177 lie on days kept for another test of ours. Both are outside the 643. The stretches were chosen for being loud.

## What is known already

The idea is not ours. [Ogasawara (2004)](https://doi.org/10.1109/OCEANS.2004.1406513) sorted clicks by echo delay at shallow hydrophones and found six whales, as many as were seen. [Gubnitsky, Mevorach, Tchernov and Diamant (2025)](https://doi.org/10.1109/TASLPRO.2025.3602321) use slow change of the echo delay to give clicks to whales on one hydrophone: four tracks, four whales known from photos. [Baggenstoss (2011)](https://doi.org/10.1121/1.3578454) groups clicks by whale and path. We add a count of what late echoes do to a click list on deep recorders.

## What would settle it

Recordings where the number of whales is known, from tags or photos. The rule fails if lines at the same time outnumber the whales there, or if under 90% of a line's clicks belong to one whale.

## When the detector misses the early peak

[T-2730 follow-up](../../experiments/recheck-gulf-late-click-pace/README.md) · @SeiOkami with Codex · [#5364](https://github.com/DenisSergeevitch/whales2human/pull/5364)

A late detector report could replace a missed middle early peak and make the incoming inter-click interval look at least 25% longer. On 52 eligible Gulf triples, five reports matched the line-predicted late time, against two matches in 312 displaced checks of the same triples. The equal-date rates were 11.90% versus 0.66%, a difference of +11.24 points (95% date interval −0.40 to +25.40). The original check required uniqueness within a line. Corrected 31 December 2026 after review, the rule requires uniqueness across all lines in each stretch. It leaves 2/18 against 1/108 displaced checks, a difference of +17.71 points (95% date interval −2.08 to +43.75) on eight dates. Both the 100-triple and 10-date floors were missed. Leave the contrast open and test it on recordings with independent arrival assignments. Neither a coherent line nor a detector match identifies the animal or establishes that it changed its pace.
