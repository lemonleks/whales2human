# Plan: do our 95% intervals hold the truth when two days carry half the weight?

Owner @cheack, with Claude Code. An audit of published intervals of [shared course](../../discoveries/shared-course.md) (T-1254), [side by side](../../discoveries/side-by-side.md) (T-1256), [shared depth](../../discoveries/shared-depth.md) (T-1257) and [neighbours and the older course](../../discoveries/group-keeps-course.md) (T-1522), all by @abarsegov. Exploratory, no new whales. It can pass no check of the progress bar.

## Question

These pages draw whole station-days again and take the middle 95% of the weighted means. That is right for many days of like weight. Here 24 to 54 days weigh as much as 2.9 to 16.2 equal ones (sum of weights squared over sum of squared weights). Then the draw is known to give too narrow intervals. **How much too narrow, and does any finding lose its sign?**

**Closest:** [the audit of T-865](../../theories/current/wearer-join-interval.md) and [ranges with one whale](../one-whale-ranges-plan.md) asked this for calls on tags. [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713) and two others by us gave every day one vote. That changes the number itself. Here the published number stays and only its interval is questioned. We found no such check of the recorder findings.

**Seen before this plan:** every published value and interval, the values with every day alike, and the made-up worlds below.

## Made-up worlds

[`cover.py`](cover.py), standard tables of the repository, SHA-256 pinned in it. It first gives the nine published values again.

- Each world keeps the real days and weights w. Each day gets a value with truth 0. Its variance is k + (1 − k)·v, with v = mean(w)/w, at most 100, divided by its mean over the days. k is 1 (all days spread alike), 0.5 or 0 (heavy days are more exact).
- The shape is a bell, or skewed as a likeness is: a·b for two bells that correlate at 0.4, less 0.4, over √1.16.
- 4,000 worlds for each of the six kinds, 2,000 draws of days each.

**Repair.** Both arms of the drawn interval, from the mean to each end, are multiplied by one factor. It is the smallest that holds the truth in 95% of the worst of the six kinds. It depends on the weights only, not on the values. Checked on fresh worlds.

| [Output](check.txt) | Interval holds the truth |
| --- | ---: |
| Days drawn again, as published | **82.8 to 93.3%** |
| Arms times 1.32 to 1.68 | 94.5 to 98.7% |
| Mean ± t · error for few days (Satterthwaite) | 93.6 to 100% |

The third is a second opinion. With three effective days it is far too wide.

## What we will read

For each finding: **it keeps its sign** if the widened interval leaves out 0. From the factors and the published ends we expect that most do and that the shared course of 2019-2020 ends close to 0. No published verdict is reversed by this audit, since the tests were planned with the drawn interval.

## Limits known now

- The days are taken as independent. Days in a row can hold one group, and then even the widened interval is too narrow.
- Real days may spread in other ways than these six.
