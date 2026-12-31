# Plan: teach a click detector "no" as well as "yes"

Our plan of 28 December 2026, copied below with one change, the heading line (`# Plan: real Hawaii …` became `## real Hawaii …`). The exact locked file is [plan.locked.md](plan.locked.md). It was locked by checksum on our own computer before the first training (SHA-256 14f5c22f50367b454e7a9ca4d8d3f48f4f1cce38432306d95959a336a1973cf5) and became public after the score. The files and folders it names are ours and mostly not public. The arm "real" is an earlier training of ours, of 25 December; the [result page](README.md) gives its numbers.

## real Hawaii minutes laid over other sound, with that sound marked "no"
28 December 2026, before any new network was scored. Ideas 1 and 2 of `../IDEAS.md` (BirdCODE; synthetic scenes).
**18 September was read before. A pass means "better on development sound" only.** No count, no adoption, no fresh test exists.

## Question
The arm "real" of `coda-ocean/three/ARRAY_PLAN.md` found .45 to .56 more Hawaii clicks at the strict cut, and gave 8.3 and 3.5 times the control's false clicks in dolphins. Its real windows had weight only on listed clicks (`array_run.py`, `real()`): they taught "yes" and never "no". Does it keep the gain and lose the false clicks if each real minute lies over dolphins, shrimp, sonar or quiet sea, and that sound's own peaks count as "no"?

**Done before?** Closest: ARRAY_RESULT.md, and TAIL_PLAN.md (real echo tails, no help in crowds). whales2human: its LOG.md and a search of pull requests show no such training. New here: "no" marks inside real minutes.

## Arms (seeds 1 and 2)
| Arm | Difference |
|---|---|
| control, planted, real | stored networks and scores of 25 December, not trained again |
| **mixed** | as "real", but the noise laid on each real window (10% of windows) is a piece of the training pool: dolphin 1/3, quiet 1/3, shrimp 1/6, sonar 1/6 (their shares in ordinary windows), half of them around a known false click |
| **second** | as "mixed", and half of the ordinary windows get a second real background: half ocean, a quarter shrimp, a quarter quiet, -15 to +5 dB against the first |

Same start (`run4.pt`), 12,000 steps, settings, maker seeds. All arms draw the same ordinary windows for a seed. Held-out days (`held3.json`), test days and the two bad minutes stay out, as before.

**Marks in a mixed window** (`mixed_run.py`, `lay`; made-up cases in `test_lay.py`):
- Loudness of the overlay as in "real": it takes 0 to 20 dB away.
- "Yes": listed click, 3 dB over the noise of the mixture, and 3 dB over an overlay peak within 2 ms if there is one. Otherwise weight 0.
- "No": peaks found in the clean overlay, 12 dB over its own noise and over the mixture's, 5 frames (13 ms) or more from any listed click.
- **A whale nobody listed:** a "no" also needs the overlay to be 6 dB louder than the Hawaii sound at that moment. So a loud unlisted click never becomes "no"; one hidden 6 dB under a dolphin click can.
- Overlay peaks without a nameable source (`mined1_named.pkl`) get weight 0. All else weight 0.
- Seen in 400 training windows (`look.txt`): 19 to 23 of 25 listed clicks stay "yes"; median 124 "no" frames with dolphins, 510 to 821 with the others; 1 to 8% of windows have none.

## Score
Reader of 25 December (`array_read.py`, `dev3.py`), wrapped in `read_mixed.py`. Cuts: loose 10, strict 1 false a minute in the worst kind, set for each network.
Against the control of the same seed:
1. 18 September, clicks of 12 dB and more, luck taken off: strict +.05 or more with range above 0; loose no worse than -.02. Both seeds.
2. Planted Gulf hunting clicks and coda clicks, loose: no worse than -.04. Both seeds.
3. **Changed before scoring.** False clicks at the control's loose cut, both seeds added: dolphins at most 1.5 times the control; quiet sea at most 1 a minute more.

Mark 3 of ARRAY_PLAN.md (each seed, at most a quarter more) is printed beside it and decides nothing. A pass of the changed rule alone will be called that.
**Verdict for each arm alone; "mixed" is the main one.** "second" less "mixed" is exploratory: the wobble of .065 between trainings hides less than about .1.
Also reported: part of the gain of "real" kept; result without each 10-minute block and without each dolphin day.

## Five questions (`power.txt`, `rule.txt`; stored networks only)
1. **Could a perfect answer pass?** Yes, 100% of 2,000 made-up studies.
2. **Would it fail if nothing were there?** Passes 1.4% (two arms: under 3%). One seed alone would not do: control 1 against control 2 passes all three marks (+.055 strict).
3. **Would a real effect pass?** Gain +.25 with the control's false clicks: 85%. With the old mark 3 only 21%, because quiet sea has 11 false clicks in 14 minutes and trainings differ by about a quarter in dolphins. That is why it was changed. A gain of only +.12 passes 52%: a failure would not rule it out. False clicks truly twice the control's: 4% pass; the old "real": 0%.
4. **Does the baseline beat a constant?** The control finds .213 and .158 at the strict cut after luck (.012, .008) is taken off. Yes.
5. **Groups.** 18 September: 23,535 clicks, 117 minutes, 15 blocks of 10 minutes, largest 17%; but one day and one group of whales, so ranges do not speak for other days. Dolphins: 33 minutes on 2 days. Quiet: 14 minutes on 1 day. Every click and every minute counts the same.

## What would make it fail, and the strongest rival
- The "no" peaks push all scores down and the gain goes with them: marks 1 or 2.
- **Rival for a pass:** the network still learns this ship or these whales, only better separated from dolphins. The same ship made two of three training days and the test day. This test cannot tell; no new Hawaii day is free.

## Checks before training
- All 39 files of `array_sha256.txt` unchanged (28 December).
- `pool.npy` and `real2.npy` had been deleted; rebuilt by `remake.py` after REMAKE.md: every length equal. Stored control 1, scored again on them: the same reports in all 603 scenes and 125 Hawaii minutes, score difference 0 (`repeat.txt`).
- Not checked: that all training windows are the same bytes as on 25 December (samples were, on 27 December).

## Time (measured)
250 steps take 56 s, so 45 minutes a network, 3 hours for four, 4 minutes to score each: about 3.3 hours plus waiting in the queue. Order: mixed 1, mixed 2, second 1, second 2. Scores are opened once, after all have run; if the queue does not allow "second", "mixed" is read alone.
Networks: `nets/array_*.pt`, each with a `.README` (never on `hawaii_100` or the blind coda sample, never a start for network three, not for counting).
