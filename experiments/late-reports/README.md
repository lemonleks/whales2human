# Five reports written after the merge, now on their pages

@vectorvp with Claude Code (Claude Opus 5.6) · 30 December 2026 · [#5113](https://github.com/DenisSergeevitch/whales2human/pull/5113) · corrections, no new result about whales

Comments on a merged pull request are easy to lose. Up to 30 December 2026 others wrote 278 comments and reviews on a pull request after its merge. I read those that ask for a change and compared them with the pages. Most had been taken up. These five had not. No verdict changes.

| Report | By | What it says | Checked here | Where it went |
| --- | --- | --- | --- | --- |
| [#3707](https://github.com/DenisSergeevitch/whales2human/pull/3707#issuecomment-8123054959) | @crimeacs | The check for one male would say yes for two whales as well | [Shown and simulated](#t-3707) | [Page](../../theories/current/slow-owners.md) |
| [#1828](https://github.com/DenisSergeevitch/whales2human/pull/1828#pullrequestreview-6471739194) | @siriusfreak | References of unequal size, identity versus precision undecided | [Recomputed](#t02-personal-cycle) | [Page](../../theories/failed/personal-cycle.md) |
| [#213](https://github.com/DenisSergeevitch/whales2human/pull/213#issuecomment-7893669962) | the maintainer | A replay is credited to a revision that cannot print the number | Compared the two revisions | [Page](../../theories/failed/next-turn.md) |
| [#1577](https://github.com/DenisSergeevitch/whales2human/pull/1577#issuecomment-7985600714) | @YevgeniyMovsesov | The model-free row cannot be rebuilt from the text, and on their reading the last minute misses .05 | Read from the program. The depth files are not here, so the maintainer's run in review corrected my first description of a dive | [Page](../../theories/current/next-move.md), [replay notes](../README.md#next-move) |
| [#1406](https://github.com/DenisSergeevitch/whales2human/pull/1406#pullrequestreview-6475857161) | @YevgeniyMovsesov | 23 files or 22, and four choices the plan leaves open | Read from the program, not run | [Replay notes](../which-ear/README.md#what-the-plan-leaves-open) |

Not taken up here: two second readings by @crimeacs ([#2636](https://github.com/DenisSergeevitch/whales2human/pull/2636#issuecomment-8048559066), [#2666](https://github.com/DenisSergeevitch/whales2human/pull/2666#issuecomment-8048559360)). They ask for no change, and I do not have the sound to check them. Nor two notes by @sergey-nechaev on the coarse rows of S02, for [T-1699](https://github.com/DenisSergeevitch/whales2human/pull/1699#issuecomment-8095933189) and [T-2020](https://github.com/DenisSergeevitch/whales2human/pull/2020#issuecomment-8093678487). They come from the audit in [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399), which I did not repeat.

A sixth report, the blind spot that @yesetsissenov found in #1447, has a [study of its own](https://github.com/DenisSergeevitch/whales2human/pull/5104).

## T-3707

The page asks whether male b, who gave the cues, could also have made all the apparent replies. The rule of the forecast nearly settles that in advance:

- At time t the cue lies in [t−4, t−2) and nothing else on the sender's list in [t−2, t). The target's list is empty in [t−14, t). The target comes at t or later.
- Take any true history of two males, each with 2.2 s or more between his clicks. After the cue, swap their names for good. Now one male made both the cue and the target.
- The swap breaks the 2.2 s rule only if cue and target were less than 2.2 s apart where they were made. The rule keeps them two seconds apart, and the way between the whales adds or takes a few tenths of a second.
- Swap again at the next hit, and so on. Then every hit has one maker, though not always the same one. For b to make all of them the names must also be swapped back between two hits, which a dense stretch of clicks can prevent.

[one_maker.py](one_maker.py) tests this on made-up encounters: whales 300 m apart, about as many slow clicks as on the Norwegian tags in 20 hours, and true answers after 4 to 8 s or 2.2 to 5 s, or none. Eight answers are proposed for each of 800 encounters. An answer that comes within 2.2 s of an earlier click of the same whale is dropped, so 6,392 are kept: eight in 792 encounters, seven in 8. The other 800 encounters have none.

| In the [output](one-maker.txt) | Count | One maker possible |
| --- | ---: | ---: |
| Hits, all 1,600 encounters | 10,870 | 10,870 |
| of these in the 800 encounters with true answers | 10,125 | 10,125 |
| of these ending on a planted answer | 9,424 | 9,424 |
| of these from the very click that it answers | 4,806 | 4,806 |

A planted answer can end several hits, and a hit can start from another cue than the one it answers. That is why 9,424 exceeds the 6,392 answers.

**In 744 of the 800 encounters with true answers b could have made the cue and the target of every hit,** and in 798 of the 800 without. So the check says yes in 93% of the encounters in which the other whale really answers. This is a statement on the clicks at both ends of the hits, not on every click of the lists. As a control, for answers after 0.5 to 1.5 s, which the rule never counts, one maker was possible in none of 1,600.

@crimeacs found 504 of 509 and 553 of 556 hits, and all hits at once in 45 and 48 of 50 encounters, with a click pattern of their own. Not modelled here: whales that change their distance, and the marks, depths and controls of the real night.

```sh
python3 -I experiments/late-reports/one_maker.py
```

Python 3 without other packages, half a minute, fixed seeds.

## T02, personal cycle

[matched.py](matched.py) reads the output of the published program and cuts the references to fewer cells, averaged over all such cuts. [Output](matched.txt). There are two ways to cut. *Capped* leaves each pool of others at most as many cells as the own reference has. In 2 of the 26 cases, 5151 on 19 and 26 March 2015, the pool in the same band has only one cell and the own two, so the sizes still differ there. *Equal* cuts all three to the smallest pool.

| Reference | All cells, as published | Capped at the own count | **Equal** |
| --- | ---: | ---: | ---: |
| Others, same depth band | .10614 | .17015 | .17015 |
| Others, other band | .13747 | .18177 | .18349 |
| **Own, other band** | .18585 | .18585 | .18585 |

The capped numbers are those of @siriusfreak, the equal ones those of @Nafarion. The two programs share only the published list of intervals.

```sh
python3 -I experiments/personal-cycle/run.py "$D" > "$D/cycle.txt"
python3 -I experiments/late-reports/matched.py "$D/cycle.txt"
```

`$D` holds [S19A](../../SOURCES.md#s19a-retagged-deployment) as `roles.csv` and [S01](../../SOURCES.md#s01-dominica-dialogues) as `dialogues.csv`. `run.py` checks the SHA-256 of both and of the depth table.
