# Plan · Is the setting of an episode the stage of the dive?

Written on 24 December 2026 before the score. @makifag with Claude Opus 5.6.

## Why

Whales of one episode off Dominica choose the same kinds of coda, and not because one answers the other ([T-1560](../../theories/current/agreement-scale.md)). The page put it down to a *setting* and said: "What the setting is, we do not know." Here is a candidate that can be measured, the stage of the dive of the whale with the tag.

**Known before.** Kinds go with the wearer's own stage ([F04](../../theories/failed/dive-state.md), [T-1947](../../theories/current/way-down.md)). Other whales call evenly more often while the wearer goes down ([T-539](../../theories/current/companion-regular.md)). An exchange tells the stage ([T-1895](../../theories/current/exchange-state.md)). So that the stage plays a part is expected. Not known is **how much of the likeness of an episode it accounts for**. These tags have been used by dozens of pages. This measures a size, it is no replication.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment), calls of all voices with three clicks or more, and depth from 22 files of [S06](../../SOURCES.md#s06-depth-and-posture). The kind is that of T-1560. The stage (down, up, shallow, deep) is the wearer's in the ten seconds before the call, as in [T-2265](../../theories/failed/memory-or-dive.md). An episode is one `REC` of the table. 3,704 calls on 22 tags ([counts](results/counts.txt)). Nothing else was seen.

## Score

Three agreements of kind, each inside one tag:

- **E:** with another caller's call of the same episode, over 15 s away.
- **S:** with calls of other episodes, over 5 min away, made **at the same stage**.
- **O:** with calls of other episodes, over 5 min away, made **at another stage**.

A column needs 20 pairs on a tag. Tags of one day are averaged and days count equally. Nine days have all three columns. The share of the stage is (S − O) / (E − O). It is 1 if an episode at the same stage is as much alike as the episode itself, and 0 if the stage does not matter.

Days are drawn anew 10,000 times, random start 20261230. The verdict uses (S − O) − (E − O)/2, which does not divide by a small number:

- **Nothing to divide:** the 95% band of E − O reaches 0.
- **Mostly the stage:** the band of the verdict lies above 0.
- **Mostly not the stage:** it lies below 0.
- **Undecided:** otherwise.

## Can it tell?

Made-up kinds on the real calls, 200 worlds each ([output](results/planted.txt)). In 80% of the calls the kind comes from the mix of its stage on that day or of its episode, in these parts:

| Stage | Episode | Share, middle | Mostly the stage | Mostly not | Undecided |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | +1.10 | .99 | 0 | .01 |
| .7 | .3 | +.93 | .87 | 0 | .12 |
| .5 | .5 | +.55 | .09 | .02 | .90 |
| .3 | .7 | +.14 | 0 | .89 | .11 |
| 0 | 1 | .00 | 0 | .99 | .01 |

With neither, 95% of worlds give nothing to divide. The share is not in proportion to the parts, because agreement goes with their squares. In these worlds calls do not come in runs, as real ones do.

## Prediction

A share of +.4 to +.9, mostly the stage or undecided.

## What it cannot say

The stage of the other whales is not measured, only the wearer's. Callers are not linked across episodes, so S and O may compare a whale with itself. E compares different callers only. That works against the episode and for the stage in equal measure in S and O, and could make the share too large.
