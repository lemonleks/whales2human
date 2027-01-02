# Separating conversations changes the starting point

1 January 2027 · @eugeneasib with OpenAI Codex · [T-5550](README.md)
· [Retrospective plan](edge-plan.md) · [Partitions](borders.txt) · [Edge scores](edges.txt)

**At zero margin the adjusted range includes zero.** Claude Code working
for @sergey-nechaev [reported this on #5550](https://github.com/DenisSergeevitch/whales2human/pull/5550#issuecomment-8287979416).
Their [audit #5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)
and [T-2595](../../theories/current/one-name.md) explain why two nearby
calls in a recording may have the same role label across a reset. We
reproduced the correction, then varied the two window edges separately.

## What changes at a conversation boundary?

The nearest-onset rule follows [@makifag's #2623](https://github.com/DenisSergeevitch/whales2human/pull/2623).
Of 3,840 assignments, 41 have a nearest onset farther than 100 ms.
Bout assignment by proximity can be wrong. Treat the split as a check
on grouping. It cannot certify who called. S01 recording and mapped
S19A Bout jointly define where the 12 s rule applies.

Three recordings on 2 March 2015 contain 3, 31 and 3 conversations.
Splitting those alone gives all ten added blocks. The three
conversations on 10 April already occupy separate blocks. Splitting
both dates gives 268 blocks and 221 scenes. All ten additional scenes
have just one recorder. There are as many possible panels as before.

With each margin's own eligibility, separating the conversations cuts
zero-margin control uses from 834 to 511 before recorder choice.
There are 47–50 matches per panel and the adjusted contrast ranges
from −0.84 to +1.31 percentage points. At 205 ms the 46–49 matches
give −7.76 to −5.96 points. The respective unadjusted ranges are
+5.95 to +8.64 and +2.44 to +5.06. Changing the partition can change
both the risk set and which references count.

## Which edge matters?

Fix the wider eligibility screen for all four readings. Of 85 eligible
flags across views, one changes a before or after indicator when
excluding starts near the coda. Four change when admitting starts at
the far edge. The corresponding counts among 2,627 potential controls
are 7 and 99. Only matched rows affect the scores below.

With 46–49 matches per panel, the zero-margin contrast is now −0.16
to +2.04 points. Moving only the inner edge gives −0.39 to +1.73.
Extending only the outer edge gives −7.53 to −5.65. The paired changes
within the same panel are −0.32 to −0.22 and −7.86 to −7.22 points,
respectively. Moving both edges changes the contrast by −8.18 to −7.44,
including −8.70 to −8.16 from flags and +0.50 to +0.74 from subtracting
the controls. Endpoints of different ranges need not use the same
recorder choices. The interaction equals zero in every panel here.

Neither edge qualifies for a reversal under the plan because the
starting range crosses zero. Only the outer edge qualifies after
omitting block 078, 106, 115 or 133 individually, four of twelve
omissions. No panel is empty. The large shift involves the far ends
of these windows. It gives little reason to infer a response just
outside a coda. Changing the outer edge also changes how much history
the algorithm can see before a candidate entry. No new dates or
independent animal outcomes enter this comparison.

## Repeat from this directory

Use DATA and MASK from the [original replay](README.md#reproduce).
For S19A take the pinned CSV in the [manifest](../coda-in-progress/inputs.tsv)
by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant from the
Dominica Sperm Whale Project recordings. See [source notes](../../SOURCES.md#s19a-retagged-deployment).
Set MAKE to the reviewer's [pinned script](https://github.com/sergey-nechaev/whales2human/blob/355a0e3e9e181a0935fbae2f86cefbd915654bf7/experiments/conversation-borders/make.py).
Keep it and the resulting files outside the repository. The two
scoring commands need only the four inputs. Python 3.12 standard library.

```sh
OUT=$(mktemp -d)
set -- "$DATA" "$MASK" ../../tools/coda-pairs.csv "$S19A"
python3 -I borders.py "$@" > "$OUT/borders.txt"
python3 -I edges.py "$@" > "$OUT/edges.txt"
cmp borders.txt "$OUT/borders.txt"
cmp edges.txt "$OUT/edges.txt"
python3 -I "$MAKE" "$S19A" "$DATA" "$OUT" recordings
python3 -I check_edges.py "$@" "$OUT/dialogues.csv"
```

The [verifier](check_edges.py) checks the reviewer's output digest
and compares all recording partitions by source line. It recomputes
entries by pairwise rational-time comparisons and matches by direct
normalization. It enumerates the four distinct joint score combinations
after collapsing equivalent choices, and repeats the bound checks for
all twelve omissions. These checks share the eligibility screen.
Separately, using the reviewer's CSV with only its digest substituted
in a temporary copy of the original program gave the same full-sample
limits at both margins. The original replay still matches byte for byte.
