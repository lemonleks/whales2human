# Plan: which of three pause tests would notice a quick reply?

@vectorvp with Claude Code (Claude Opus 5.6) · 30 December 2026 · public before any reply was planted

**A study of tests on made-up replies. It says nothing new about whales by itself.**

## Why

[T-1268](../../theories/current/shared-pause.md) asks whether the pause before a call tells that another whale calls next. A quick reply would show there. Two later tests compare the recorded pauses with the same calls after each voice was slid in time as a whole:

- **The fitted test** ([#1447](../../theories/failed/pause-phase.md)) failed: 884 of 999 slid tables gained as much as the recording. The page retires the prediction. It does not say what the test could have seen.
- **The count of changes after less than 2.5 s**, a side line there: 259 of 415 in the recording, 261 to 283 in the slid tables.
- **The scan over every cutoff** ([#2649](../../theories/current/switch-distribution.md)), one tag per date.

Half a minute after #1447 was merged, @yesetsissenov [wrote there](https://github.com/DenisSergeevitch/whales2human/pull/1447#issuecomment-7957913247) that the fitted test finds pauses planted near 2.3 s in 183 of 200 trials and pauses planted near 1.5 s or 0.3 s in 4 of 200. No program was given, and neither page mentions it. I ask whether that is right, and whether the other two tests see what the fitted one does not.

## What I know already

All numbers above, and both pages. My program has been run on the recorded calls only (`sight.py check`). It gives the published gain of .006827, 884 of 999 on the published shifts, and 259, 261 to 283. No reply has been planted yet.

## A made-up sea

The 291 runs of T-1268, with their labels, order, durations and 1,049 known starts.

1. **No reply.** In every run each voice is slid once, by the rule of #1447. Whatever tied one voice to another is gone, and each voice keeps its own rhythm.
2. **Single plant (decides).** Go through the run. After each change of label, with probability *share*, the answering call alone is moved. It then starts *delay* seconds after the last call ends, times exp(0.1 z) with z normal. If it would run into the next call or leave a step of more than 10 s, it stays. I report how many were moved.
3. **Whole plant (side reading).** Every run takes, of 200 legal slides, the one whose changes of label come nearest to *delay* in log time. This keeps each voice's rhythm, as the tests themselves do.

Delays 0.3, 0.6, 1.0, 1.5, 2.3 and 3.0 s. Shares 10, 25, 50 and 100% for the single plant. 400 seas for each, 1,000 without a reply. Each sea gets 99 slides of its own. The seeds are in the program.

## The tests

| Name | It fires when |
| --- | --- |
| `fit` | the decision of #1447: gain of the pause in the shared range, one date held out, (1 + slides at or above) / 100 ≤ .05, at least six dates |
| `more` | changes after less than 2.5 s, all tags: as many or more in at most 4 of 99 slides |
| `fewer` | the same, as few or fewer |
| `scan` | one tag per date: the largest difference from the mean count at any cutoff, in either direction, as large in at most 4 of 99 slides |
| `scan-short` | the decision of #2649: the shortage at 2.5 s against the largest differences of the slides |

## Predictions

1. **The fitted test does not see quick replies.** With half of the changes answered (share 50%) it fires in fewer than 20% of seas at each of 0.3, 0.6, 1.0 and 1.5 s. *Reason:* it scores only pauses that changes and repeats share, about 2.2 to 4.1 s.
2. **The plain count does.** At the same four delays and share `more` fires in at least 80% of seas.

Each fails if one of its four delays misses. If a test fires in more than 9% of the seas without a reply, I give no verdict for it. If fewer than half of the chosen calls can be moved at a delay, that delay is reported and does not count.

The smallest share that `more` or `scan` finds in 80% of seas is reported without a prediction, or that no share tried reaches it.

## What may be concluded

- If 1 holds, the failure of #1447 is no evidence against replies within 1.5 s, and both pages should say so.
- If 2 holds, the recorded **shortage** is evidence against replies of this kind at the shares found, on these labels and against uniform slides. It does not exclude replies hidden by an opposite habit. Other work here finds that a tagged whale starts *fewer* calls in the two seconds after another whale's call ([guide](../../theories/current/pause-summary.md)). And changes within 0.53 s are *more* common than in the slides, over whole runs ([#2649](../../theories/current/switch-distribution.md)).
- Nothing here can show a reply or a listener. Labels are annotations, calls may be missing, and all 14 dates are used.

## Checks

- A second program, written by another agent from this text alone, repeats the sea without a reply and at least four planted ones.
- The published `pause_phase.py` scores some planted tables and must give the same gains by date.
- @sergey-nechaev found rows of S19A that join two codas ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592), open). The seas use the table as published, because the two tests did.

## Clarified after the run

*Added 30 December 2026, asked for in [review](https://github.com/DenisSergeevitch/whales2human/pull/5104). The run was finished and scored before I read the request. The text above is unchanged.*

- **Two fractions.** The rule for dropping a delay speaks of the *chosen* calls. My program printed only the calls moved out of *all* changes of label. It now counts both, with the same seeds and the same trials.
- **Share is a probability.** Each change is selected with probability *share*, and a selected call that has no room stays where it is. “Half of the changes answered” in prediction 1 means selected with probability 50%. At the four deciding delays 44.9 to 46.2% of all changes became replies.
- **If a delay drops out,** its prediction is judged on the delays that are left, and the page says which one is missing. If none is left, the prediction gets no verdict. A dropped delay can neither save nor sink a prediction.
- **None dropped out.** The page gives the fractions.

Source: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, SHA-256 `17b37605…`. It states no licence, so only counts are published.
