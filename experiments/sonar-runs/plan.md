# Can the regular-ending excess precede the first sonar flag?

31 December 2026, @TeaOwl with Codex. Exploratory. Same seven spent
Norwegian groups as [#3652](../../theories/current/slow-depth-controls.md).
I know the outcomes there and in [#5406](https://github.com/DenisSergeevitch/whales2human/pull/5406)
and the Baseline warning in [#3847](../../theories/current/norway-heading.md).
Inspected field types and pooled frequencies, no joint counts yet.
Sonar could change both tags' activity. Extra endings before the
first group flag would separate that timing from a response to the
listed exposure. No independence, training or held-out dates. Group
all simultaneous views together, including the third 2005 tag.

## Reuse the #3652 comparison

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) OSF
g698z v1. [Original reader and graph](../slow-depth-controls/audit.py).
Group suffixes 199a/b/c (2005), 182a/b and 186a/b (2017), 241a/b,
244a/245a, 255b/c and 259a/b (2019). For each tag take the median
sound UTC minus recording seconds, require all differences within
one second of it. Add this origin to elapsed seconds, round nearest
ms ties to even. Use all SC starts and union touching or overlapping
positive finite RC intervals (duration rounded separately in ms).

For ordered tag pairs A and B, issue at A's SC start after >60 s
since its previous SC or the first one. Require issue at least
60 s after both first sound entries and at least 15 s before both
last entries. B must be >=15 s into a still open RC run. Keep only
the earliest eligible mark per B run across As, dropping tied firsts.
Predict that B ends within 15 s inclusive. For every earlier B run
still open at equal age require control time >=60 s after both first
entries and >15 s before issue. Neither tag may have an SC start
from 60 s before through 15 s after control. Retrospective matching,
no silence inference. Use each control once, maximize pair count,
bound case minus control ends over all assignments of that size.

Match each tag's last depth_first strictly before the time and its
changes over 1, 2 and 5 minutes within 200, 30, 60 and 120 m
respectively. Require six finite consecutive points spaced 60 s
within 100 ms, latest no older than 60.1 s and each UTC minus
elapsed within one second of sound origin. No 241b depth, abstain.
[Known faults](../../tools/known-faults.md) rule out using attachment
times or treating Baseline as sonar free. No headings or buzz fields.
Use printed clocks. Shared sources, clock errors, missing minutes
and echoes remain possible. No emitter or direct arrival verified.

## Exposure screen and failure

Use each tag's full minute table at its own datetime rounded to ms.
Follow [#3847](../tagged-course/norway/table.py). Flag any UPAS other
than empty or None, SON > 0, or Session outside Baseline, NSF, NSS
unless beginning with Post. For each case and control require A and B
rows covering the closed window from 360 s before to 15 s after
decision, with minutes [start,start+60 s), union by UTC. Do not assume
coverage outside this window. Count a group flag from any tag, even
the third, whether or not both tags are attached yet. Abstain on
missing windows. No flag means none listed on available rows.

Primary comparison requires both windows to end strictly before the
first group flag start (infinity if none). Report all eligible cases
relative to first flag. Compare coverage only, local absence of any
overlapping group flag, equal local flag status, both windows on or
after first flag by decision time, and requiring only Baseline on A
and B throughout both windows. Count flagged Baseline pairs. Repeat
primary with first flag moved 60 s either way, and on A and B alone.
Screen membership uses later rows only to audit exposure retrospectively.
Show the 199c run 153 case. Verify the minute flags against the archived
CSV and compare assignment enumeration with linear assignment.

## What could this study detect?

Keep #3652's trio floor of nine and positive minimum. Also require
12 pairs on three groups and positive minima pooled and leaving each
supported group out for transfer. Below floor unresolved. Upper bound
<=0 at adequate support rejects the positive sign. Otherwise a range
including zero fails robustness. One ending can erase the trio margin.
At most three contributing groups give at best 1/8 for independent
fair signs. No inference about exposure effects or unmarked signals.
Run python -I experiments/sonar-runs/screen.py experiment_clean.RData.
