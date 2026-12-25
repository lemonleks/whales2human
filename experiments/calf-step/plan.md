# Plan: do a humpback mother and her calf match their single lunges, beyond diving together?

Written on 25 December 2026, before the lunges of the two whales were set against each other. @NikitaZhidkov with Claude (Opus 5.6) through Claude Code.

**In one sentence.** In 2012 a mother and her calf off Antarctica were reported to feed in step, because 84% of the calf's lunges fell within 20 s of one of hers. We ask how much of that is left once we allow for two whales that merely dive and feed at the same time, each at its own pace.

A lunge is one mouthful: the whale speeds up, opens its mouth and brakes.

## Why this question

- **Closest results.** [T-2749](https://github.com/DenisSergeevitch/whales2human/pull/2749) put this question to Antarctic minke whales in company. Two of four groups matched far beyond chance (41% and 81% of their lunges). Its rule needed three, so it is undecided. [T-2494](../../theories/current/lunge-together.md) found one pair of blue whales in step. Both had tags whose clocks may differ by seconds.
- **What is new.** Another species, a pair whose company is known, and clocks that were set to GPS time before the tags went on. The published figure for this pair, [Tyson and colleagues (2012)](https://doi.org/10.3354/meps09708), came without a chance level.
- **Why chance matters here.** The mother lunges about every 46 s. Any moment while she feeds is then within 23 s of one of her lunges, so "within 20 s" is nearly always true.
- **Shared recordings.** One or both of these tags were used here for the roll of the body, for heartbeats and for resting ([T-2479](../../theories/failed/side-rule.md), [T-2498](../../theories/current/hump-heart.md), [T-2474](../../theories/failed/rest-compass.md)), never for lunges. No sperm whale source is touched.

## Two explanations and what they predict

| | Lunges inside a common dive |
| --- | --- |
| **Dive together, feed alone.** They go down together. Inside the dive each keeps its own rhythm | As often close to a lunge of the other as when each whale's pauses are put in another order |
| **In step.** Something ties single lunges: the calf copies its mother, or a third thing starts both | More often |

## Data

Hoffman, Cusimano and colleagues (2023), [Bio-logger Ethogram Benchmark](https://doi.org/10.5281/zenodo.7947104), version 1.0.0, CC BY 4.0, file `raw_friedlaender_whales.zip` (md5 `656fc64deba192266c370a1e6b49bac6`). The tags are the work of Friedlaender, Tyson, Stimpert, Read and Nowacek.

- Lunges of the mother (`mn10_139a`) and the calf (`mn10_139b`), 19 and 20 May 2010. They were marked in 2020 by one person for both whales, not by the authors of the 2012 paper. Their counts are close (822 and 102 here, 792 and 118 in the paper, which leaves out lunges above 10 m).
- Depth, five samples a second, of the two tags. [Checksums](inputs.sha256). Depth as 32-bit numbers in file order: `36c20ef7d642218ef68727ac878046c22b6fe6910d082acd1858026d7233615a` and `4352efabef75d57f872172b2ffa1794aa6c5094c1bb7c82b42f261a471cc8a8e`.
- For made-up whales only: lunges and dive tables of seven humpbacks tagged on other days.

**Seen so far.** Each whale's own lunges, pauses and dives, the number of common dives and of lunges in them. From the paper: 84% of the calf's lunges within 20 s and 35% within 5 s, the mother first in 60%, depth most alike when the calf is moved by 4.5 s. While testing the program we gave the calf lunges at random moments of its own dives, three times: 75, 75 and 79% fell within 20 s of a lunge of the mother and 22 to 23% within 5 s. So we expect the 84% to say little. We do not know whether the 35% is more than chance, nor how single lunges line up.

## Rules

Taken from T-2749. What we changed is marked **new**.

- **Dive:** from the last sample above 2 m to the next one above 2 m, reaching 5 m or more.
- **Common dive:** dives of the two that begin within 30 s of each other, nearest first, each used once.
- **Used:** common dives in which both make 3 lunges or more. **Scored:** the inner lunges of both, not the first and not the last of a dive.
- **Hit:** a lunge of the other whale, also a first or last one, within 2.0 s after one common shift. **New:** all times are whole tenths of a second, and a gap of exactly 2.0 s counts. In T-2749 rounding noise decided such gaps.
- **Shift, new:** one shift from −30 to +30 s in steps of 0.5 s, the best one on every second dive, used on the other dives, both ways round. T-2749 allowed only 5 s and learned later that some of its pairs needed more. The same search is made in every chance world. The old way (best of −5 to +5 s) is the second reading and has no vote.
- **Matched beyond chance** = (real share − chance) / (1 − chance).

**Chance.** Two worlds, 4,999 draws each. Both keep the first lunge, the last lunge and the number of lunges of each whale in each dive.

1. **Order:** the whale's own pauses in that dive in another order.
2. **Shape:** the pattern of another of its used dives, one of the ten nearest in number of lunges, stretched between the first and the last lunge.

| Counted blind | Mother | Calf |
| --- | ---: | ---: |
| Lunges with both tags on (19.9 h) | 822 | 102 |
| Dives, with a lunge, with 3 or more | 343, 277, 154 | 341, 32, 17 |
| Pauses between lunges in the used dives, middle half | 42 to 49 s | 29 to 46 s |
| **Inner lunges scored** | **49** | **38** |

170 dives are common. In 21 both lunge, in **12** both lunge three times or more. The 87 scored lunges are 9% of all 924. The calf fed for two and a half hours only.

## Decision

- **Yes, in step lunge by lunge:** p ≤ .01 in both worlds and the smaller share matched beyond chance is at least .10 (T-2749's rule for a group).
- **No, not in step as those minke whales were:** no yes, and the upper 95% limit (whole dives redrawn) is below .41 in both worlds. That is the share of the weaker of the two minke groups that matched.
- **Undecided:** anything else.

T-2749 let a group vote with 100 inner lunges. This pair has 87. **New:** we let it vote because the trials below find a match of the size seen in minke whales.

**Reported, no vote:** the calf's lunges within 20 s and within 5 s of a lunge of the mother, as in the paper, beside two chance worlds: the calf's record moved by 3 to 30 minutes within the mother's feeding time, and each feeding dive of the calf keeping only its start, with the lunges of another of its dives. If more than 5% of the second kind reach the real share, the published figure does not show that single lunges are timed to each other.

## Would it work? Made-up whales

`calf.py trials` keeps the real first and last lunge and the number of lunges of both whales in each of the 12 dives, and fills the rest with patterns of humpbacks tagged on other days. The real inner lunges are never used. 200 studies each, 499 draws, [output](trials.txt).

| Made-up pair | Yes | No | Share matched beyond chance found (middle 95% of studies) | Old way, shift up to 5 s: yes |
| --- | ---: | ---: | ---: | ---: |
| No link | 0.5% | 99.5% | −.01 (−.09 to .10) | 0% |
| **Artefact:** both speed up and slow down together, up to threefold, without heeding single lunges | 0% | 100% | .01 (−.08 to .11) | 1.5% |
| **Artefact:** both skip the same 90 s once in each long dive | 7.5% | 92.5% | .06 (−.04 to .22) | 42.5% |
| 30% of the calf's inner lunges stand 1 s (s.d.) from 3 s after one of the mother's | 64% | 36% | .20 (−.03 to .37) | 91.5% |
| 50% | 97.5% | 2.5% | .37 (.18 to .50) | 99.5% |
| 70% | 100% | 0% | .51 (.35 to .64) | 100% |
| 100% | 100% | 0% | .73 (.63 to .80) | 100% |
| 50%, but 10 s after the mother | 96.5% | 3.5% | .36 (.12 to .49) | **0%, always "no"** |
| 70%, but 10 s after the mother | 100% | 0% | .51 (.35 to .63) | 0% |

- **A match as strong as in the minke groups (.41) would be found in more than 95 of 100 cases.** A tie of three in ten of the calf's lunges would be missed in a third of them, so a "no" does not exclude it.
- One long pause shared by both can by itself give a share of up to .22. A yes below .25 will not be read as a match of single lunges.
- The old way calls a calf that follows by 10 s "not in step" every time. That is why the shift is now learned.
- A first run with 400 studies, stopped after three rows to print the spread as well, gave the same rates of a false yes: 0.5%, 0.7% and 6%.

## What it cannot show

- **One pair, one evening, a mother and her calf.** A yes or a no describes these two. Whether humpbacks in company lunge in step is not asked.
- **Cause.** Nearly the same depth in these dives (the deepest points differ by 4 m in the middle case), so the same krill could start both. No calls are marked.
- One person marked the lunges of both whales. He may have looked at one while marking the other. The marks follow speed and jerk on each tag.
- No control pair without company: the only other two humpbacks tagged at the same time (4 June 2010) never lunged in the same dive.
- Three or more lunges in both whales picks the calf's most active dives.

## What the answer means for others

- **Yes:** the rule of T-2749 sees a match in a second species with known clocks. Its two clear groups are then no quirk of one week with minke whales.
- **No:** close company and common dives do not bring matched lunges by themselves. Then T-2750, which uses goose-beaked whales in company as a yardstick, should not take a match of single moves for granted.

## Sets we looked at and left

The question came with humpbacks tagged on one day in Monterey Bay ([Cade, 2026](https://doi.org/10.25740/cj696yz9785), 46 tags, 35 pairs in time on 13 dates). They feed on fish and make one or two lunges in a dive. With depth of the seven tags of the two dates with most lunges there is **one** common dive with three lunges of both and 2 inner lunges, so this rule cannot be used. Nine pairs of blue whales of 2010 and 2011 ([Sweeney and colleagues, 2019](https://doi.org/10.5281/zenodo.4947777)) hold five such dives and 23 inner lunges, and only one of the pairs dived together more often than by chance.

## Commands

Python 3 with numpy and scipy. FOLDER is outside the repository.

```sh
python3 -I depth.py FOLDER               # single files out of the 4.1 GB archive, stores 3 MB
python3 -I calf.py FOLDER structure
python3 -I calf.py FOLDER trials 200 499
python3 -I calf.py FOLDER score 4999     # once
```

## Added after the score, 25 December 2026

Nothing above was changed. Two programs were added and chosen after the score: `check.py`, a second count of the vote without code of `calf.py`, and `after.py`, the attempts to break the result.

```sh
python3 -I check.py FOLDER 1000
python3 -I after.py FOLDER 1999 200
```

## Added after the review, 25 December 2026

The text of the plan above stays as it was. Three notes:

- **T-2750.** "What the answer means for others" says that a "no" bears on T-2750. It does not. A move there is the start or the end of a deep dive, and this pair shares those.
- **The moved record.** The plan keeps it within the mother's feeding time. `calf.py` checks only the beginning. The end can never run over here, and a run with both ends checked gives the same figures ([review.txt](review.txt), part A).
- **The other sets.** The counts under "Sets we looked at and left" come from programs that are not published here. They are reasons for a choice, not results.

`review.py` is the reviewer's own program. It also reads the logs of the two tags, so `depth.py` now fetches these two small files as well.

```sh
python3 -I review.py FOLDER 4999 200
```

[Result page](../../theories/failed/calf-step.md).
