# Short leads accounted for less than half the change in forecast gain in four of seven date omissions

T02 · [#420](https://github.com/DenisSergeevitch/whales2human/pull/420) · @weals-theater with OpenAI Codex · 21 December 2026 UTC · exploratory

Who starts next after A's second click? When the next start was
100 to just under 300 ms away, the last other role B came next in
**93 of 115** cases (81%). When at least one second had passed since
A began, B came next in **548 of 1,136** (48%). But restrict that
second count to starts by someone other than A and it becomes **548
of 675** (81%). A itself came next 461 times in the later window and
never in the short one. These are local labels on annotated series.

[The ending audit in #149](../current/endings.md#first-check-on-existing-annotations)
found no non-overlapping same-label restart within 300 ms after a
marked ending in 3,429 S01 pairs. What if the shortest leads account
for most of the advantage of predicting from the previous rhythm
in [#381](https://github.com/DenisSergeevitch/whales2human/pull/381)?
**The prediction failed its stability check.** They contributed
51.10% of the change in advantage on seven dates. Four single-date
omissions put that share below half.

## Which starts are available?

We knew the parent rows and scores before [fixing the partition](https://github.com/weals-theater/whales2human/blob/3d3e0e42a5218baef4a527bd19101d7ac7fae645/experiments/return-competition-plan.md).
E retains the very next marked start in the same REC through eight
seconds from A's onset, at least 100 ms after A's second click. Require
A's first gap positive and at most 500 ms. In the preceding 30 s
require an earlier A with its second click before onset and at least
one other role. The last such role is B. Any remaining role counts
as C. Skip ties in this history, at onset or at the target. No
substitution of later starts.

| Partition of E | A next | B next | C next | B among non-A | Before A ends | Pause under 300 ms | Longer pause |
|---|---:|---:|---:|---:|---:|---:|---:|
| S, 100 to <300 ms after click two | 0 | 93 | 22 | 93/115 | 113 | 2 | 0 |
| R, remaining starts before 1 s from onset | 1 | 99 | 33 | 99/132 | 89 | 34 | 10 |
| W, at least 1 s from onset | 461 | 548 | 127 | 548/675 | 26 | 38 | 1,072 |

No next A overlapped A or started less than 300 ms after its end.
The sole A among the 248 removed starts (S + R) was S01 lines
3134→3135, 471.5 ms after the last click. The two non-overlapping
S cases, 238→239 and 1211→1212, were B after 24.1 and 16.8 ms.
B's own previous series still reached A's second click in 8 S, 11 R
and 410 W cases. B came next in 0, 2 and 238 of these respectively.

The end is the sum of the annotated gaps added to the onset. All
these classifications including which role comes next are retrospective.
Knowing the second click does not reveal when A will finish. A pause
can reflect the annotation process, a real constraint on making
overlapping calls, or both. The near equality of the two pooled 81%
rates conditions on an outcome and does not control for date or pace.

## Measuring the contribution

Follow the [frozen parent replay](https://github.com/weals-theater/whales2human/blob/2b621d4a88c9b86b6701a4199bb6cb97f5ce4efb/experiments/return_deadline.py).
Use A's onset and up to five prior starts in the history. Add one
to each count for B versus all others. Each role repeats its last
interval between starts. Multiply B's odds by 1.5 if projected first,
divide by 1.5 if A projects first and keep them for ties or missing
history. Use onset information alone. Score one for B and zero for
A or C. On lines 1201→1202 the increase from 0.25 to 0.333 helped.
On 99→100 the fall from 0.375 to 0.286 hurt. Both were short B starts.

For each decision g is the count forecast's squared error minus
the rhythm forecast's squared error. Mean g across dates, weighting
dates equally, fell from +0.008771 in E to −0.000681 in W. Let w
be the W mean on a given date. Each removed row contributes
(g − w) / size of E on that date. Summing S and R contributions gives
exactly that date's change D. Average those contributions over dates
before taking their ratio. The reference assigns S uniformly among
that date's removals, with its size fixed. Its expected contribution
is D times the fraction of removals in S on that date.

| Date | S | R | W | D | S contribution | Share leaving date out |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 4 | 10 | 41 | +0.027734 | +0.006609 | 70.78% |
| 2014-04-24 | 1 | 0 | 14 | +0.002690 | +0.002690 | 49.02% |
| 2014-04-29 | 2 | 1 | 24 | +0.009864 | +0.009276 | 43.57% |
| 2015-03-02 | 67 | 77 | 647 | +0.005949 | +0.003928 | 49.62% |
| 2015-03-19 | 10 | 5 | 82 | −0.001345 | +0.000829 | 48.85% |
| 2015-03-26 | 22 | 27 | 204 | +0.011967 | +0.006199 | 50.94% |
| 2015-03-31 | 9 | 13 | 124 | +0.009300 | +0.004274 | 51.94% |

The 115 short cases on seven dates clear the planned 20 on three
dates. S contributed +0.004829 against +0.004034 expected. R added
+0.004622 for D = +0.009451. All seven omissions left D positive.
The half-share requirement had to hold on every omission. Losing
29 April alone, with two short starts, lowered the share to 43.57%.
Removing just the largest REC, sw061b003 (434 E rows), left 51.03%.
Dates contribute unequally many correlated decisions. The reference
is descriptive and does not establish exchangeability.

## Coverage and separate check

[Sharma et al. (2024), Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues)
provide the S01 annotations. One view per development date yields 2,491
starts in 103 REC labels. In order, 103 last rows, 60 with ties, 529
without the required history, 39 failing the opening rules and 376
outside the time window leave 1,384 E rows in 62 REC labels.

Separately, [Assayag et al. (2026), DSWP](../../SOURCES.md#s19a-retagged-deployment)
provide sw103a on 12 April 2016, already used in [#366](local-turn.md).
Of 134 starts, exclude 14 endings, 47 for history, seven for opening
and 22 for timing. In 44 E rows across eight REC labels the three S
and three R were all B while A was still active. W had 16 A, 20 B
and two C. S contributed +0.006406 of +0.010766 (59.50%), compared
with +0.005383 expected. This single date has no decision threshold.

[Two replays](../../experiments/README.md#return-competition) agree
on all 1,428 rows. No new encounters were observed. The tables cannot
resolve [conflicting credits](../current/voice-marker.md), paths or
unmarked calls. A stronger test needs continuous recordings with
independently localized series and blind boundary annotation. Compare
B against other available roles on a common horizon fixed in advance.
