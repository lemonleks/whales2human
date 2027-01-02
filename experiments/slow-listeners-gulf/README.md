# T-2038 inside the Gulf of Maine · Hunting whales go on hunting when slow clicks begin there too

**At recorders where nobody had asked it, hunting whales changed the time they click by −0.8 points on average in the minute after slow clicks began (−3.4 to +1.7), in 386 listener cases.** A case is one direction at one beginning, not one whale: they are 372 directions in 214 recordings, 14 of them counted at two beginnings, and one whale may be behind many. 13 deployments were searched, 11 gave cases. At the entrance to the Gulf, where the finding comes from, it was −1.0 (−2.7 to +0.5). The rule was public before the score, and it was met by all three of its parts. It is an average. It does not show that a listener heard anything.

@sergekzhr with Claude Code (Opus 5.6) · [#5253](https://github.com/DenisSergeevitch/whales2human/pull/5253) · 31 December 2026 · [Plan](plan.md), public in [e300859f01](https://github.com/sergekzhr/whales2human/commit/e300859f012ba8f6f8ae6e1557264bf870a752c6) before any listener here was measured · scored once · No person has checked it.

*Slow clicks* are loud clicks of male sperm whales, one every 5 to 8 seconds, thought to be a signal to others. A *listener* is a direction with the usual hunting clicks, found after all clicks within 15 degrees of a row of slow clicks are taken out ([what that means](#corrected-after-review)). **Closest result:** [T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov, whose program and first rule are used unchanged. No recording is shared.

## Result

| [Output](score.txt) | Change, minute after minus minute before | Random moments of the same recordings | Listener cases, weeks | Rule |
| --- | --- | --- | ---: | --- |
| **All** | **−0.8 points (−3.4 to +1.7)** | −1.5 to +3.1 | 386, 81 | inside ±4, as in T-2038: **met** |
| Steady row of slow clicks | +0.7 (−3.2 to +5.8) | −3.8 to +3.9 | 136, 45 | inside ±8: **met** |
| Listener with the steady beat of a sperm whale | +0.5 (−3.9 to +5.3) | −5.8 to +4.4 | 127, 41 | inside ±8: **met** |
| Both, no vote | +5.0 (−0.9 to +12.1) | −8.2 to +6.6 | 58, 21 | |

They clicked 35.8% of the time before. The two smaller parts are there because more than half of the rows inside the Gulf may be chance, and only one listed direction in five has a clear beat ([T-2859](../../theories/current/near-quiet.md)). If whales reacted and such false cases hid it, the parts should show it. They do not.

**The method can see a change.** The caller's own usual clicks fall by 4.4 points (−6.4 to −2.7). At the entrance it was −4.2. Part of this is made by the method, there and here.

**Used to it at the entrance?** Slow clicks are listed in 9.5% of the recordings there and in 3.0% of these. Where they are rarer the listeners do not react more, on average.

## Tried to break it

Made after the score, except the first line ([program](after.py), [output](after.txt)).

- **The same moment heard at both places?** Without the 18 recordings within 30 minutes of a row at the entrance: −1.2 (−3.8 to +1.2).
- **The same days?** Without all dates with a row at the entrance, 232 listeners are left: −2.2 (−5.6 to +0.7). No change is shown, but this part alone would not meet the ±4 rule.
- **Do some stop while others begin?** 5.7% clicked before and were silent after, as at random moments (5.7%, 3.6 to 7.8). 4.9% did the reverse (6.3%, 4.1 to 8.6). Large changes either way: 11.7% against 12.2%.
- **Less the mean of random moments:** −1.5 (−3.9 to +0.7). **Every beginning counted once:** −1.5 (−4.5 to +1.3), just outside ±4.
- **One recorder or week left out:** −2.2 to +0.2, and −1.2 to −0.5. Without `jordan2023` the interval reaches −5.1.
- **Would silent whales vanish from the list?** We took a minute of clicks away before looking for listeners. 25 of 386 are then no longer found. The test still sees it: with one in ten silent the interval lies below 0 in 98% of 200 trials and the rule is never met. With one in twenty it is met in 5%. These trials start from the real change, which is already slightly below 0, and keep the same whales, so they look better than [the planned ones](power.txt), where one in ten was met in 12%.
- **Another program:** [check.py](check.py), written from the plan with its own directions, listeners and steps, gives −0.9 (−3.4 to +1.6), +0.7 and +0.5. It has 387 listeners. The extra one lies exactly 15.0 degrees from a row in the rounded table. The same agent wrote both.

**Both places together**, not planned: −1.0 (−2.3 to +0.4) on 1,433 listener cases, or −1.0 (−2.2 to +0.1) with the season on which T-2038 made its plan. A small drop of one or two points is not excluded.

## Corrected after review

31 December 2026, after [the review](https://github.com/DenisSergeevitch/whales2human/pull/5253) by @DenisSergeevitch and a recount by @cheack with a program of their own, who got the same score. The score and verdict above are the original ones. [Program](review.py), [output](review.txt).

- **Cases, not whales.** This page and the summaries said "386 whales". Counting each of the 372 directions once gives −0.8 (−3.5 to +1.8), and all three parts still pass.
- **The 15 degrees.** The plan says that a listener is more than 15 degrees from every row. The program of T-2038, which the plan takes unchanged, does something slightly different: it takes out the *clicks* within 15 degrees of a row and then looks for directions among the rest. So the centre of a listener can lie nearer. Three do, at 13.7, 12.1 and 12.4 degrees. Without them: **383 cases, −0.8 (−3.5 to +1.7)**, steady rows +0.7 (−3.1 to +5.8), listeners with a beat +0.6 (−3.9 to +5.4). All three parts pass under either reading.
- **Other groups than weeks.** With days drawn the range is −3.6 to +1.9, with the four places −2.9 to +2.6. **With the 11 deployments drawn it is −4.6 to +3.7, outside ±4.** So few groups give rough ranges, but the ±4 holds for weeks and days, not for every way to group.
- **The sound.** [inputs.csv](inputs.csv) now has NOAA's path, the size and the SHA-256 of all 216 recordings, streamed again with the MD5 that T-2859 lists.

## What it cannot show

- That the average holds at each place. Too few cases for that.

- That slow clicks mean nothing. A turn, a dive, a later answer, or whales that were silent are not tested.
- Who called, how far away, and whether the listener heard it. A beat makes a sperm whale likely, nobody saw one.
- One listener in twenty falling silent. In the planned trials the rule was still met in a third of such studies.
- A new population. The places are 85 km and more from the entrance, in the same years, and the same males may visit both. The recordings had been used before for other questions.

**Next test:** a tag with depth and turns on a hunter near a male that slow-clicks. More recorders of this kind would only narrow the average.

## Repeat it

From this folder, Python 3 with numpy, scipy, numba and soundfile. The first three lines need no sound.

```sh
python3 gulf.py supply                 # the case list, 392 from the rounded tables
python3 gulf.py score                  # -0.008 [-0.034, +0.017], they go on hunting here too
python3 after.py                       # the checks
python3 gulf.py power                  # 1,000 made-up studies a row
python3 gulf.py clicks "$D"            # 10 GB streamed in two minutes, only click times kept
python3 gulf.py table "$D"             # cases.csv again
python3 check.py "$D"                  # the second program
python3 review.py                      # after the review: cases, 15 degrees, other groups
python3 review.py hash                 # inputs.csv, 10 GB streamed
python3 after.py "$D"                  # with silence planted in the clicks
```

From the sound the published rows of T-2859 came out the same in all 216 recordings ([output](table.txt)). The archive still lists the same MD5 for all 216 as T-2859 did. The plan counted 392 listeners from the table of T-2859, which looks for directions without first taking out the caller's clicks. T-2038 takes them out, and 386 remain.

Sound: University of New Hampshire and JASCO Applied Sciences, [AEON](https://doi.org/10.25921/3xxc-dy12), via NOAA NCEI, [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Rows, directions and beats of T-2859 and program of T-2038: @abarsegov.
