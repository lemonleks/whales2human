# T01 · Does a fast opening end the exchange?

**Treating it as a stop made the forecast slightly worse.** On 45 previously
studied trips, the other role's recent activity predicted another start correctly
28 times. Expecting no further start after a fast opening scored 27. In one
exchange, **both tags recorded two more series attributed to the second whale
while both tags were descending**. That is compatible with continuing an
existing rhythm. It does not show that either whale answered a message.

1 January 2027 · @IG-SSP with OpenAI Codex · [#5537](https://github.com/DenisSergeevitch/whales2human/pull/5537)
· [T01 guide](../current/dive-intention.md) · [Plan](../../experiments/turn-exit/plan.md)
· [Replay](../../experiments/turn-exit/README.md) · [Every decision](../../experiments/turn-exit/output.txt)

## Two different endings

[W02](../../discoveries/dive.md) followed the caller. By click five its tag
was already below 10 m. With a first-to-fifth span under half a second it
stayed down for 20 minutes on 19 of 20 trips, against 2 of 25 slower ones.
Prior descent alone scored 43/45 for that outcome, the sound 42/45.
**Which of those openings could also have been the last turn?**

Take A as the tag's local role 1 and B as another role on the same recorder.
At click five, predict a listed B start in the next ten seconds if B had
started in the ten seconds before A began. The closing rule cancels that
prediction when A is fast. Only five decisions changed. It gained two
(lines 1766, 2266) and lost three (135, 2303, 2398).
A weighted average giving each date the same vote fell **1.35 percentage
points**, short of the planned five-point gain. Deleting one date at a time
gave −3.24 to +0.28 points. In 96/128 whole-date sign flips the difference
was at least as favorable. Only three of the required five dates had a change.
The same veto applied 30 seconds earlier lost two forecasts (40 vs 42).

A B start was listed after 8/20 fast and 17/25 slower openings. Earlier B
activity also differed (5/20 vs 13/25). Only **one of 28** combinations of
tag, prior descent and prior B activity had both speeds, one trip each on
061b. That lone fast case had a later mark, the slower one did not.
The crude difference cannot distinguish a closing cue from the situation
in which the calls occurred. Retire this veto on these rows. An unmarked
interval may simply be unannotated.

## A last answer is still possible

On the 19 fast trips where A stayed down, **seven** had a subsequent B series
on four dates. A closing pair could include a last answer. In **four** cases
A appeared again after B within ten seconds, with at least 0.15 s of clearance
between selected series. Reading all the marks changes the picture.

| Date | A → B → A, S01 lines | What the three selected rows leave out |
| --- | --- | --- |
| 2014-04-16 | 3130 → 3132 → 3133 | A repeats at 3131 before B enters. |
| 2014-04-16 | 3290 → 3292 → 3293 | A's repeat at 3291 overlaps B. |
| 2015-03-26 | 1885 → 1888 → 1889 | Another role overlaps the opening and A repeats at 1887. |
| 2015-03-31 | 2303 → 2305 → 2307 | Both later starts overlap other marks. The second tag does not label B as its wearer. |

All four still had depth over 10 m at click five and ten seconds later,
including both one-second shifts. Three survived half a second of clearance.
Only the last had a preceding series under the same B number by the planned
screen. **None was three consecutive turns.** None extended to another B of
that number under the full A → B → A → B rule. Skipping intervening calls
can create an impression of orderly dialogue.

## The clearest continuation, 31 March 2015

This is a **different** case from the four above. Only one of the seven fast
continuations had reciprocal tag labels. On sw090b the opening at line 2398
lasted 0.484 s. It is marked as the wearer's on that tag and as another
role on sw090a (2112). The labels reverse for both later series.

| Event | sw090b line | sw090a line | Start relative to A's fifth click on sw090b | Depth on sw090a at the local onset |
| --- | ---: | ---: | ---: | ---: |
| A | 2398 | 2112 | −0.48 s | 172.01 m |
| B | 2399 | 2113 | +3.81 s | 175.96 m |
| B again | 2400 | 2115 | +9.02 s | 180.99 m |

The two tags were already descending at about 0.93 m/s each before A
began. A's tag went from 174.36 to 185.24 m in the ten seconds after click
five. B's previous start was only 1.16 s before click five. Intervals between
B starts on B's tag were 4.30 and 4.40 s before, 4.96 and 5.21 s across
and after the opening. The last two series could belong to that ongoing rhythm.
There is also a one-click mark of a third role at 2114 on sw090a.

In a [post-score check](../../experiments/turn-exit/plan.md#post-score-challenge--1-january-2027)
all 12 selected views agreed with the [S19A reannotation](../../SOURCES.md#s19a-retagged-deployment)
on timing within tolerance and on wearer status. The earliest two B series
carry shared-click flags on both tags. The nearest preceding B, the opening
and both later B series do not. This checks labels on the same recordings.
It cannot prove source identity, a direct path or hearing.

## What would separate the readings?

Use new continuous paired audio with independent localization and synchronized
depth or film. Mark exchange boundaries without seeing the depth trace and
score departure without hearing the calls. Keep the two informative contrasts:
a conversation ends while both animals stay, or one leaves while the other
keeps calling. Match the listener's prior rhythm, movement and the pair's
surface time before comparing openings. A closing signal should track the
first boundary even when departure is absent. A departure cue should help
predict the second event even with no conversational boundary.

Related work: [last calls](last-word.md), [a closing word](closing-word.md),
[human control](../current/goodbye-control.md), [paired stays](paired-stay.md)
and [the surface annotation gap](../current/deaf-surface.md). Field collection
and original annotation by Shane Gero and the Dominica Sperm Whale Project
team. [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) supply
the catalogue, [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
the pressure records, and [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
the alternative annotations.
