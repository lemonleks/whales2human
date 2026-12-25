# Plan: do right whales answer each other across Cape Cod Bay, or are neighbouring recorders just busy together?

Written on 24 December 2026, before any count of links between recorders was made on the real calls. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

[Kang et al. (2025)](https://doi.org/10.1080/01621459.2025.2501711) ([preprint](https://arxiv.org/abs/2404.12583v1), the version read here) studied the "up-call", a contact call of the North Atlantic right whale, on ten recorders in Cape Cod Bay. They conclude that whales "respond to other whales nearby": a call at one recorder raises the rate of calls at the others for some minutes. Because the recorders are at least 7.1 km apart and a whale swims about 3.7 km an hour, they write that this "likely indicates communication between different whales". If so, one whale's sound tells when another calls. That is the question of this project, in a baleen whale.

No caller is known in these data. A call belongs to the recorder that heard it first. **Three explanations give different numbers:**

| Explanation | Calls linked to a neighbour's earlier calls | The same with time run backwards |
| --- | --- | --- |
| **Answers**, as in the paper | many | clearly fewer: a bout begins after the neighbour's, but does not end with it |
| **Busy together.** Neighbours have calls in the same hours, nobody answers | about none, once the test may say "none" | about none |
| **One whale, two recorders.** The nearest recorder misses a call, the next one gets it | many | as many |

**Why the published method cannot tell them apart.** Read from the paper and the released program, not from any new count:

- It has one curve of shared activity for the whole bay. A group that calls for an hour between two recorders can only enter as "answers".
- Answers across recorders are tied to a whale's own bouts: strength × exp(−phi × distance), with phi at most 3/7.1 km = 0.42. So the method can never report "none". In our made-up bays without answers it still reports 130 to 230.
- The decay of an answer may not be slower than 3/20 = 0.150 a minute. The published value is 0.151 (0.150 to 0.154), at that limit. The supplement gives the limit openly as a belief that a whale takes at most 20 minutes.

## Closest results

- Kang and others analysed located calls of 2009 in the same bay with a wider limit and got about 15 to 20 minutes ([preprint of October 2026](https://arxiv.org/abs/2610.27619)). They read it as an answer time as well. Other recordings, no test against shared activity.
- [Parks et al. (2011)](https://doi.org/10.3354/esr00368): tagged right whales call in bouts with long silences between.
- Here: [T-2381](https://github.com/DenisSergeevitch/whales2human/pull/2381) found that turns in dwarf sperm whales rested on directions at the end of the scale. [T-2573](../../theories/failed/hump-answer.md), humpback answers, was left open between one whale and two. Nobody here has used right whale calls, or this paper.

## Data

[Released repository](https://github.com/bokgyeong/WhaleCallHawkes/tree/cabeef2fea3b6882718c9fe282a90cab0926e610) at `cabeef2f`, `real/data/ccb.RData`, SHA-256 `2f2b92328cc8224da2acd6e920f9bcb4f1c1ae98fca679f584727bfa6b24ba63`. No licence is stated, so link only. The file is read by a small reader of our own that evaluates nothing (`rdata.py`). The authors' R and C++ code was read as text and not run.

2,750 up-calls, 2 to 10 April 2010, 12,930 minutes, times to the millisecond, one recorder each. By recorder 1 to 10: 402, 204, 212, 413, 413, 122, 184, 440, 165, 195. By day: 462, 328, 389, 233, 311, 233, 217, 337, 240. Noise for every recorder and minute, none missing. 18 of 45 pairs of recorders are closer than 10 km (7.1 to 9.1), the rest 10.3 or more. **One bay and nine days in a row: one encounter in the sense of this project.**

## Seen before

The paper with its estimates. Our own fit of the published model to the real calls, needed for the gate and to give the made-up bays real rates. It includes the published kind of count, 371 "answers" across recorders, and phi 0.32. **Not looked at:** our linked count, the count backwards, the noise slope, the decay without its limit, how far shared activity reaches, and any count of lags between recorders.

## Gate, passed

[Output](rebuild.txt). Background only: −2 log likelihood 24,406, published 24,408 at the mean of the parameters. With pulls: 22,024 (22,064), and the decay stops at its limit, 0.150. Full model: phi 0.316, published 0.32 (0.29 to 0.35). There our −2 log likelihood is 21,683 against 21,516, because we use one strength of the shared curve for all recorders (0.6, the best of six) and the authors one for each.

## The numbers

**The model** (`model.py`). Rate at recorder k = background + own bouts + links. Background: exp(level + noise + sine and cosine of 24, 12 and 8 hours + 0.6 × a random curve shared by the bay, memory 60 min), set every 20 minutes with straight lines between. Own bouts: each earlier call at k adds a_k × exp(−0.151 × minutes since). **Links, our change:** each earlier call at a recorder closer than 10 km adds g × exp(−0.151 × minutes since it could be heard, sound at 90 km a minute). g is one number and may be zero. All values are the most likely ones. Weak penalties only stop idle parameters from running away.

1. **Linked:** expected number of calls that come from links.
2. **Difference:** linked, minus linked with time run backwards.
3. **Noise slope** (`who.py`): how the links change with the noise at the recorder of the *first* call, per standard deviation. Own bouts, links and their slopes on the noise at the second recorder are fitted along. If the nearest recorder misses calls in noise and the next one gets them, the slope is above zero. For answers it is not.
4. **Decay without the lower limit:** the published model with decays .02, .04, .075, .11, .151, .25, .5.

## Rule

- **The claim stands** if linked ≥ 100 and the difference ≥ 55.
- **Not the kind of answer the paper assumes** if linked ≥ 100 and the difference < 55. This is what one whale at two recorders gives. A conversation that both whales begin and end together would look the same.
- **No link beyond shared activity** if linked < 100.
- Added to a "stands" or "not the kind": **misses in noise play a part** if the 95% range of the noise slope lies above zero.
- Separately: **the published answer time was set by the limit** if the best decay is below 0.15 and twice the gain in log likelihood is at least 3.84.
- **Undecided** instead of any of these if linked lies between 80 and 120, or, with linked ≥ 100, the difference between 45 and 65.

Also reported, without a rule: the same numbers in 100 bays matched to the real calls in which nobody answers. Their shared activity (strength, memory, reach) is measured from pairs of recorders at lags of 40, 60 and 80 minutes between 20-minute bins, so at least 20 minutes apart, where answers hardly reach. Linked calls by day and by recorder. The number of pairs at neighbours closer in time than sound travels between the recorders, which cannot be answers. The share of calls with a neighbour's call in the 5 minutes before.

## What could this study detect?

80 made-up bays for each of 18 kinds, with the real rates, noise and distances ([all rows](trials.txt), seed 2657). Share of bays with each verdict, before the undecided bands:

| Made-up bay | Linked, mean (90% range) | Difference | "Stands" | "Not the kind" | "No link" |
| --- | ---: | ---: | ---: | ---: | ---: |
| Answers as published, activity shared by the bay | 264 (182 to 349) | 126 (51 to 198) | **91%** | 9% | 0% |
| Answers as published, activity shared by neighbours | 257 (189 to 339) | 117 (62 to 208) | **100%** | 0% | 0% |
| Quick answers, mean 2 min | 317 (263 to 397) | 99 (44 to 143) | **92%** | 8% | 0% |
| Answers, and misses in noise | 291 (210 to 366) | 92 (23 to 154) | **85%** | 15% | 0% |
| Nobody answers, shared activity lasting 5 to 120 min, seven kinds | 0 (0 to 1) | 0 | 0% | 0% | **100%** |
| Nobody answers, sudden shared bursts | 14 (0 to 37) | 3 (−15 to 23) | 0% | 0% | **100%** |
| *Planted fault:* 5% of calls split on two recorders | 18 (0 to 79) | −1 (−28 to 31) | 0% | 0% | **100%** |
| *Planted fault:* one whale, 10, 20, 40% of calls missed at random | 81, 133, 183 | −4, −6, 0 | 2, 1, 4% | 24, 74, 91% | 74, 25, 5% |
| *Planted fault:* one whale, misses follow the noise closely / loosely | 61, 169 | −3, −4 | 1, 4% | 8, 89% | 91, 8% |

So the claim is found in 85 to 100% when true, and wrongly in at most 4%. The noise slope is found in 90% when misses follow the noise closely, in 31% when loosely, and wrongly in 1 to 8%: weak evidence if it is flat. The decay falls below its limit in none of the bays with answers.

An earlier version counted lags between neighbours against shifted calls. It was dropped on made-up bays: it found true answers in 25% and gave false alarms in 10 to 82%. A second one compared the *published* count with matched bays and was dropped when the floor in that count was understood.

## What it cannot show

- Who called. Even "stands" means a link with the direction in time of an answer, not two identified whales.
- Something that sets off two recorders one after the other, such as a passing ship, looks like an answer.
- Calls at the same recorder. The published method puts most of its "answers" there, where a whale that repeats itself looks the same. They are not tested.
- The final journal text was behind a wall. Its numbers may differ from the preprint. The program released with it has the same limits.
- Right whales are not sperm whales, and this is nine days in one bay.

## Run

```sh
python3 -I rebuild.py ccb.RData fits.npz
python3 -I replies.py trials ccb.RData 80 2657
python3 -I replies.py score ccb.RData
```

Python 3.14, numpy 2.5.5, scipy 1.18.1.
