# Plan: do two minke whales that dive together also stay in step lunge by lunge?

Written on 24 December 2026, before the lunges of one whale were set against those of another. @NikitaZhidkov with Claude (Opus 5.6) through Claude Code.

**In one sentence.** Antarctic minke whales in company are reported to make 64% of their lunges within 5 s of each other. We ask how much of that is left once we allow for whales that merely go down together and then feed each at its own pace.

A lunge is one mouthful: the whale speeds up, opens its mouth and brakes.

## Why this question

- The project asks whether one whale's act tells what another does next. For sperm whales, [T-1357](../../theories/failed/stay-in-step.md) found that companions start hunting together and **no adjustment dive by dive**. That test has never been tried on whales known to move together. If it says no here too, its no means little.
- **Closest results.** [Allen and colleagues (2024)](https://doi.org/10.1007/s00265-024-03481-4) give the 64%, without a chance level. They chose the pairs because their tracks and dives moved together. At night these whales lunge every 10 to 25 s, so a lunge of the other is often within 5 s by luck. [#2494](https://github.com/DenisSergeevitch/whales2human/pull/2494) finds a pair of blue whales in step in 91% of lunges against 8% by chance. Its chance moves one whale by 3 to 30 minutes, which also undoes the common dive.
- **Shared recordings:** none with any sperm whale source. Not used in this project before.

## Two explanations and what they predict

| | Inner lunges of a common dive |
| --- | --- |
| **Dive together, feed alone.** The whales leave the surface together, feed for about as long and come up. Inside the dive each keeps its own rhythm | As often close to a lunge of the other as when each whale's pauses are put in another order |
| **In step.** Something ties single lunges: they watch each other, or a third thing starts both | More often |

**What it cannot tell.** Whether the tie is the companion or the prey. We had hoped to use dives in which the two feed at different depths. There are 5 of 331 with 10 m or more between them, so that is not possible. It also cannot tell who follows whom: the clocks of two tags may differ by seconds, and a test of who makes up for a gap found a pure follower in only 5 to 22% of made-up sets, so we dropped it. No calls are marked in these tables, so nothing here is about sound.

## Data

- **Lunges and depth:** Cade, Kahane-Rapport, Gough, Bierlich, Linsky, Calambokidis, Johnston, Goldbogen and Friedlaender, "Minke data", [Stanford Digital Repository pm378wm1385](https://purl.stanford.edu/pm378wm1385), CC BY-NC-SA 4.0. Files `AntarcticfeedingIndices.zip` and, of `Antarcticprhfiles.zip`, only depth. Checksums in [inputs.sha256](inputs.sha256). The lunges were marked by hand on each tag.
- **Who was with whom and when:** Table 1 of Allen and colleagues. Its dates run one day ahead of the tags: event D is given as 27 February 2019, 19:37, eleven minutes after the first tag was put on on the 26th. One day earlier, our counts of lunges match theirs within 3% in the four long events (C 374 and 410, theirs 376 and 412; E 504 and 564, theirs 504 and 566) and within 20% in the short ones, where a few minutes more or less count.
- Allen's own table of data asks for permission before any new use. **We did not open or use it.**

**Seen so far:** each whale's own lunges, pauses and dives, the number of common dives and of lunges in them, the mean depth difference of common dives. Published and known to us: the mean gap between lunges of the two whales in each event (1 to 24 s) and the 64%.

## Rules

- **Dive:** from the last moment above 2 m to the next one above 2 m, reaching 5 m or more (5 m is Allen's rule, 2 m is ours).
- **Common dive:** dives of two whales, inside an event, that begin within 30 s of each other (Allen's rule). Nearest first, each dive used once. In a trio every pair counts.
- **Used:** common dives in which both whales make at least 3 lunges.
- **Scored:** the inner lunges, not the first and not the last of a dive, of both whales.
- **Hit:** a lunge of the other whale, also a first or last one, within **2 s**, after one common shift for the pair and event. The shift is the best of −5 to +5 s in steps of 0.5 s. The same search is made in every chance world.
- **Unit:** the group of whales. Events D, E, F are one group, so are G, H, I and J, K, L.

| Group | Events | Common dives used | Inner lunges |
| --- | --- | ---: | ---: |
| 1 | A | 2 | 24 |
| 2 | B | 1 | 6, not scored |
| 3 | C | 53 | 189 |
| 4 | D, E, F | 124 | 1,015 |
| 5 | G, H, I | 132 | 1,106 |
| 6 | J, K, L | 19 | 162 |

Events with a single used dive (B, G) cannot be scored, because the second chance world needs another dive. So 8 of the 1,106 fall out. Scored lunges are 44% of the lunges counted once for every pair in the events. The rest are first or last ones, or fall in dives with fewer than 3 lunges or without a partner.

**Chance.** Both worlds keep, for each whale and dive, the first lunge, the last lunge and the number of lunges. 4,999 worlds each.

1. **Order:** the whale's own pauses in that dive in another order. This is the test of T-1357.
2. **Shape:** the pattern of another dive of the same whale (one of the ten nearest in number of lunges), stretched between the first and the last lunge. It keeps a habit such as short pauses first and long ones later.

**Tied share** = (real share − chance) / (1 − chance).

## Decision

A group **passes** if p ≤ .01 in both worlds and the smaller tied share is at least .10. Only groups with 100 inner lunges vote: 3, 4, 5, 6.

- **Yes, in step lunge by lunge:** at least three of the four pass.
- **No:** in groups 4 and 5 the upper 95% limit of the tied share (whole dives redrawn) is below .10 in both worlds.
- **Undecided:** anything else.

**Also reported, no vote:** hits within 1 s and 5 s; group 1; the published measure on four steps (`ladder.py`): the other whale moved by 3 to 30 minutes, the two chance worlds, the real record.

## Would it work? Made-up whales

`planted.py` keeps the real frame of every common dive (first and last lunge, number of lunges of both whales) and replaces everything between with patterns of whales tagged on other dates. The real inner lunges of the pairs are never used. 40 studies each, 199 worlds, output in [planted.txt](planted.txt).

| Made-up whales | Yes | No | Undecided | Tied share found, by group |
| --- | ---: | ---: | ---: | --- |
| No link | 0% | 100% | 0% | −.01 to .00 |
| **Artefact:** both speed up and slow down together, up to threefold, without heeding single lunges | 0% | 93% | 7% | .02 to .04 |
| 10% of B's inner lunges stand 1 s (s.d.) from one of A's, clocks 3 s apart | 0% | 10% | 90% | .04 to .06 |
| 20% | 65% | 0% | 35% | .10 to .14 |
| 30% | 100% | 0% | 0% | .20 to .22 |

The artefact alone gives p ≤ .01 in some sets, therefore the limit of .10. A tie in one lunge in ten would stay undecided. The tied share found is about two thirds of the share planted. 40 studies leave a yes rate of up to 9% possible where we saw none.

## Limits known now

- Four groups, one species, two bays, two weeks of one season. This describes these groups.
- The pairs were chosen by Allen and colleagues because they moved together. A yes says how closely such pairs lunge, not how often minke whales do so.
- Keeping the last lunge and the number of lunges in the chance worlds hides a part of any real tie. The tied share is a lower figure.
- No statement on sperm whales, on sound, or on who leads.

## Commands

Python 3 with numpy and scipy. FOLDER holds the unpacked `AntarcticfeedingIndices.zip`.

```sh
python3 depth.py FOLDER          # makes FOLDER/depth, reads about 4.7 GB over the net, stores 60 MB
python3 rows.py FOLDER           # structure
python3 planted.py FOLDER 40 199 # made-up whales
python3 step.py FOLDER 4999      # the vote
python3 ladder.py FOLDER 300     # the published measure
```

## Added after the score, 25 December 2026

The rules above are unchanged. "Within 2 s" did not say what happens to a gap of exactly 2.0 s, and `step.py` left it to rounding noise. Lunge times stand on a grid of 0.1 s, so such gaps are common. Read as "2.0 s or less", group 4 falls from 10.1% to 9.9% and the verdict from yes to undecided. Without them it fails too. `check.py` and `check_ties.py` (a second agent) and `again.py` show it. See the [result page](../../theories/current/lunge-step.md#correction-of-25-december-2026).

The plan says that a dropped test of who follows whom found a pure follower "in only 5 to 22% of made-up sets". Its program and output were not kept, so please do not rely on that figure. It decided nothing in the score. @DenisSergeevitch noticed the gap.
