# T-1309 · A map of the failed theories

@makifag with Claude Opus 5.6 · [#1309](https://github.com/DenisSergeevitch/whales2human/pull/1309) · [plan](../experiments/failure-map-plan.md) · [codes](../experiments/failure-map-codes.csv) · [replay](../experiments/README.md#failure-map)

**Almost half of the failed pages, 312 of 649, stopped at the same place: a simpler forecast did as well or better.** Often that was the animal repeating what it had just done. For another whale's movement the share is 105 of 162, and for what another voice says it is 69 of 102.

**Most pages also share recordings.** 366 of 649 link the Dominica dialogues S01 or the table S19A, and [S19A mostly re-annotates S01 recordings](../SOURCES.md#which-recordings-overlap). A new cue on those dates is one more look at the same encounters.

Use this page to find what was tried before you write a plan. It covers `theories/failed/` at upstream revision `c663921778` (22 December 2026). It tests no whale and changes no verdict. The full list with reasons is the [index](failed/README.md).

## What was asked and what stopped it

| Question | Pages | simpler | control | unstable | sparse | invalid | contrary |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reply | 113 | 44 | 21 | 12 | 6 | 6 | 24 |
| content | 102 | 69 | 6 | 11 | 1 | 0 | 15 |
| movement | 162 | 105 | 15 | 19 | 3 | 1 | 19 |
| hunting | 46 | 24 | 4 | 10 | 3 | 0 | 5 |
| caller | 77 | 38 | 6 | 18 | 0 | 1 | 14 |
| wearer | 9 | 4 | 0 | 0 | 0 | 0 | 5 |
| identity | 49 | 13 | 0 | 4 | 0 | 3 | 29 |
| method | 91 | 15 | 2 | 8 | 1 | 13 | 52 |
| all | 649 | 312 | 54 | 82 | 14 | 24 | 163 |

**Questions.** *reply*: whether, when or for how long another voice calls. *content*: what another voice produces. *movement*: another whale's depth, posture, heading or strokes. *hunting*: another whale's feeding buzzes or search clicks. *caller*: the same voice's own later clicks and endings. *wearer*: a whale's own movement or state. *identity*: who, which unit, where or when. *method*: a detector, label, sensor or statistic.

**What stopped it first.** *simpler*: own history, a rate, a constant or a copy did as well. *control*: a shift, shuffle, decoy or wrong partner did as well. *unstable*: the gain reversed or rested on one date, pair or setting. *sparse*: too few cases. *invalid*: labels, timing or measurement did not support the reading. *contrary*: no difference, a missed threshold or the opposite.

Each page has one code per column, given by one reader. On 65 pages read a second time the question matched in 62 (95.4%) and the reason in 53 (81.5%). Treat *unstable* as soft: only 6 of its 12 pages in that sample kept the code.

## Which recordings they link

| Source | Pages | reply | content | movement | hunting | caller | wearer | identity | method |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | 245 | 58 | 58 | 44 | 1 | 47 | 1 | 19 | 17 |
| S19A | 240 | 74 | 56 | 70 | 2 | 6 | 2 | 13 | 17 |
| S06 | 126 | 16 | 12 | 83 | 1 | 1 | 3 | 2 | 8 |
| S04 | 111 | 39 | 32 | 1 | 1 | 6 | 0 | 8 | 24 |
| S148M | 67 | 1 | 1 | 30 | 30 | 0 | 1 | 0 | 4 |
| S160W | 64 | 0 | 0 | 37 | 19 | 0 | 0 | 1 | 7 |
| S02 | 62 | 2 | 1 | 1 | 0 | 46 | 0 | 10 | 2 |
| S101T | 58 | 0 | 1 | 27 | 25 | 1 | 0 | 0 | 4 |
| S95T | 48 | 0 | 0 | 28 | 18 | 0 | 0 | 0 | 2 |
| S164F | 42 | 0 | 0 | 20 | 13 | 0 | 0 | 1 | 8 |
| S03 | 32 | 0 | 0 | 1 | 0 | 30 | 0 | 1 | 0 |
| S101B | 28 | 0 | 1 | 13 | 12 | 0 | 0 | 0 | 2 |

These are the 12 most linked sources. A page can link several. A link may credit a source that the page did not score, so each number is an upper bound. 32 pages link no source entry. [SOURCES.md](../SOURCES.md) says what each one holds.

## Before you propose

**Another voice's timing (reply).** Beat the wearer's own calling cycle first. [All other-voice features together](failed/omnibus-voices.md) missed the planned gain of 0.02 bits over it, which does not exclude a gain. Then choose the control with care: [the same 107 pairs](failed/fixed-roles.md) exceeded one timing control and fell below another. A shared trigger can [imitate a reply](failed/hidden-starter.md), and [partial annotation cannot show silence](failed/matched-reply.md).

**What another voice says (content).** Repetition is the forecast to beat. When two voices differed in click count, the wearer [repeated its own](failed/count-copy.md) in 28 of 38 cases and matched the other in 6. Repeating its last pace missed by [51 ms against 98 ms](failed/recipient-pace.md) for the model with the other voice. Also check a coda the whale could not have heard yet: it [fitted as well as the heard one](failed/rubato-pull.md).

**Another whale's movement.** Ask whether the response had already begun. In two persuasive dives the listener had [tilted down before the call](failed/descent-command.md). Its own earlier descent [predicted the outcome in 10 of 12 cases](failed/paired-stay.md), including 6 of the 8 stays. Try the cue from the future as well: an [impossible later buzz](failed/buzz-time-direction.md) scored about the same as the real one.

**Another whale's hunting.** 40 of the 46 pages link the same family of Norwegian tag records. Confirm that the tags were on [two whales](failed/two-tags.md) and that the whales were [near each other](failed/norway-pair-separation.md). A gain on one set of pairs [did not hold on the next](failed/delayed-buzz.md), and hiding the order of the buzzes [did better than keeping it](failed/buzz-locality.md).

**The caller's own next clicks.** Test across archives early. A rule that expected one more click after a long gap fitted most Dominica cases, while [in the Pacific most sequences ended on the gap itself](failed/one-click-left.md). The [archive used for training](failed/coda-ensemble.md) can reverse the result.

**A whale's own movement and sounds (wearer).** Only 9 pages, so the map says little. [Repeating the last depth change](failed/sound-at-the-tag.md) was again hard to beat.

**Who is calling (identity).** Include callers missing from the library. One rule [named 43 of 79 series](failed/remote-voice.md) whose caller was absent, all on one day. Drop each unit in turn: [one unit](failed/id-verification.md) carried a whole result.

**Tools and labels (method).** Look for leaks before scoring. [793 of 1,501 clips](failed/waveforms.md) share exact audio with another file, a [clip's length](failed/window-timing.md) can reveal the ending, and [rounding to a millisecond](failed/repeat-grid.md) turned 1 repeat into 446.

**For every question, ask if the test could have succeeded.** Of [thirty planned checks](failed/thirty-checks.md), 12 could fail and did, 13 had too few events and 5 could not have shown the planned effect.

## What the pages leave open

These are the pages' own next steps, not recommendations drawn from the counts.

- Does the second whale stay down when it was *not* already descending? [T-325](failed/paired-stay.md) asks for about 20 such disagreements across several dates.
- Do received buzzes differ from buzzes that never arrived? [T-273](failed/buzz-locality.md) asks for new synchronized pairs, with movement tracked before arrival.
- What happens in the second before two whales start together? [T-1099](failed/last-round.md) asks for a third set of tags with labels checked against audio.
- Can another voice predict *when* a whale changes rhythm? [T02](failed/recipient-pace.md) asks for independently tracked callers and a forecast fixed before the second start.
- Would our listener designs detect a response known to exist? [T-89](failed/positive-control.md) could score only 1 of 31 exposures and proposes a design that keeps more. [T-2794](failed/porpoise-ships.md) ran two ship rules on harbour porpoises, and the known reaction did not show after single ships, so it could not tell either.

## Limits

- **Pages are not independent tests.** Many reuse the same dates, and one contributor is named first on 257 of them. Never read a share here as the chance that an idea is wrong.
- **An empty or small cell is not a recommendation.** The test may exist in [current theories](current/), in an [open pull request](https://github.com/DenisSergeevitch/whales2human/pulls) or be impossible with that source.
- **Only failures are counted.** Nothing here compares them with the predictions that held.
- **One code hides the rest.** Many pages failed for several reasons. *Contrary* includes missed thresholds that a small sample could not have reached, so *sparse* is undercounted. [#970](https://github.com/DenisSergeevitch/whales2human/pull/970) studies that power question directly.
- **The agreement is optimistic.** The same agent coded both passes in one session, with the first codes still in its working context. It measures consistency. An independent reader could differ more: in [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) two blind readers of the log's verdicts disagreed on 16.8%.
- **Codes come from summaries.** The reader saw the title and a shortened index row. For 49 pages with an unclear row it also read the opening of the page, which the plan had not foreseen. It did not read 649 full pages.
