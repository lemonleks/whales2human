# Does slow recurrence after a short intervention distinguish human clarifications?

**Insufficient matched support.** The Map Task annotations yielded **one matched pair**, from one dialogue and one speaker quartet. The frozen minimum was 30 pairs, 12 dialogues and eight quartets. Removing the requirement to link the opening move to the parent game yielded two matched pairs. Neither detector fired on either member of the primary pair, so the archive cannot establish how well the marker distinguishes the two classes.

[T-357](../../theories/current/clarification-repeat.md) · @SeiOkami with OpenAI Codex · [#5178](https://github.com/DenisSergeevitch/whales2human/pull/5178) · [Plan fixed before scoring](https://github.com/SeiOkami/whales2human/blob/d1fb0d73189d27dd0287a09f475f1b8b28cb0720/experiments/recheck-clarification-recurrence/plan.md).

## What was compared

The comparison begins with three consecutive moves by two speakers, A–B–A. B asks a question and A gives a linked clarification or plain answer. For the primary analysis the opening A move belongs to the game that directly contains B's question game. We compared slow recurrence alone with slow recurrence after a short B move. Shortness at B's end means B used fewer timed lexical units than A's opening move. Recurrence is measured after A's answer ends. It requires the same lexical-unit count, similar normalized onset spacing, at least 10% longer onset span and no shorter minimum onset gap. Both detectors use the same matched opportunities. Matches keep dialogue, speaker direction, question subtype and prior rate band fixed and limit differences in opening size, duration and elapsed time.

## Where the comparison ran out of examples

| Nominal clock and primary parent screen | Annotated clarifications | Plain answers |
| --- | ---: | ---: |
| Consecutive A–B–A triples with a direct question–response game link | 249 | 1,793 |
| After compatible answer family, clean game, and unique question, response and game memberships | 148 | 1,136 |
| Excluded solely by the parent-game requirement at this stage | 44 | 513 |
| With the direct parent link | 104 | 623 |
| Excluded for move quality | 1 | 25 |
| Excluded for too few lexical units | 21 | 418 |
| Excluded for ambiguous lexical boundaries | 1 | 0 |
| Excluded for pause outside 0.10–10 s | 42 | 101 |
| Excluded for other overlapping speech | 12 | 18 |
| Excluded for short prior history or insufficient coverage | 1 | 3 |
| Eligible before matching | 26 | 58 |
| Matched | 1 | 1 |

The parent-game loss is counted before move quality, timing, speech coverage and matching. When the parent requirement alone is removed, six of those 44 clarifications and 18 of those 513 plain answers become eligible. The nominal eligible counts therefore rise from 26 and 58 to 32 and 76.

| Nominal clarification candidates still having an unused comparison after each cumulative screen | Parent link required | Parent link omitted |
| --- | ---: | ---: |
| Eligible clarifications before matching | 26 | 32 |
| Same dialogue, speaker direction and question subtype | 4 | 6 |
| Same opening unit-count band | 3 | 5 |
| Opening duration ratio within 2 | 2 | 4 |
| Question ends within 120 s | 1 | 3 |
| Same prior pace band | 1 | 2 |
| No shared move, matched | 1 | 2 |

Local matching left 25 clarifications and 57 plain answers unused in the primary analysis. Without the parent link it left 30 clarifications and 74 plain answers unused. The strict sample could supply at most 26 pairs even before matching, below the planned 30. Its one matched clarification and plain answer both missed slow recurrence and the combined detector. Omitting the sole quartet leaves zero pairs. A variance estimate from one quartet cannot bound specificity.

| Follower clock shift | Primary eligible, clarify / plain | Primary matched pairs | Eligible without parent link, clarify / plain | Matched pairs without parent link |
| --- | ---: | ---: | ---: | ---: |
| −0.10 s | 30 / 63 | 1 | 36 / 80 | 2 |
| 0.00 s | 26 / 58 | 1 | 32 / 76 | 2 |
| +0.10 s | 25 / 52 | 1 | 29 / 72 | 1 |

The parent-link diagnostic also missed the support floor. At the nominal clock it added one pair on another dialogue and quartet. Both detectors missed both members of that pair too. The shifts model annotation alignment and supply no estimate of when a cue reaches someone's ear.

The minimum of three timed lexical units on each A move removes many ordinary replies. The remaining sample rarely supplies within-dialogue controls. A human benchmark for a whale timing marker needs enough independently annotated clarification and ordinary-answer turns of comparable length before scoring. HCRC's move labels encode dialogue roles and can treat repetition or added information as clarification. A plain reply can also resolve a misunderstanding. Timed lexical units and whale clicks are different observational units. This result concerns the feasibility of the human benchmark.

## Reproduce

Use the pinned CC BY-SA 4.0 [S1533M annotations](../../SOURCES.md#s1533m-map-task-dialogues) by Anderson et al., prepared for NXT by Carletta, Isard and Matheson. All 128 dialogues and 16 speaker quartets have prior use. Python 3.11 or later with the standard library.

```text
python -I -B experiments/recheck-clarification-recurrence/score.py MAP_TASK_ZIP
python -I -B experiments/recheck-clarification-recurrence/check.py MAP_TASK_ZIP
```

The scorer prints `strict +0.00: pairs=1 dialogues=1 quartets=1 support=no`, `no-parent +0.00: pairs=2 dialogues=2 quartets=2 support=no`, and `Verdict: INSUFFICIENT MATCHED SUPPORT`. The independent recount uses DOM XML and rational times to rebuild the linked triples, the counts before and after the parent-game screen, the matching funnel and both detector decisions. It prints `Independent parent excluded +0.00: clarify=44 plain=513`. To compare private pair identities and marks, pass the same off-tree JSON path as a second argument to both programs, running the scorer first. The archive and case IDs stay outside Git.
