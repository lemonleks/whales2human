# T-2742 · Whales in one conversation sound alike mostly because of the stage of the dive

**Whales of one episode off Dominica choose the same kinds of coda, and not because one answers the other. We now know most of the reason: it goes with the dive.** A call agrees in kind with another whale's call of the same episode in 52.0% of pairs. With calls of *other* episodes it agrees in 51.9% if the tagged whale was at the same stage of its dive, and in 31.7% if it was at another stage. So on these nine days we see nothing that an episode adds beyond the stage. The band is wide, though: up to nearly half of the likeness could have another reason.

**This rests on one contrast, the way down against the surface.** For other stages the data are too few.

**For tempo it is not shown.** A second planned test asked whether the stage also explains why one kind has one tempo within an episode. Its rule said yes. We do not believe it: our rule of kinds had put two types of coda under one name ([below](#tempo-the-rule-said-yes-but-it-was-two-types)).

2026-12-24 · exploratory, on spent tags · @makifag with Claude Opus 5.6 · [#2742](https://github.com/DenisSergeevitch/whales2human/pull/2742) · [Plan before the score](../../experiments/setting-dive/plan.md) · [Replay](../../experiments/README.md#setting-and-dive) · [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) · Parent: [T-1560](agreement-scale.md)

## Why

[T-1560](agreement-scale.md) found that whales in one episode share their kinds, whether or not they had just heard one. It called the reason a *setting* and left open what that is.

**Known before:** a whale's own kinds go with its dive ([F04](../failed/dive-state.md), [T-1947](way-down.md)), companions call evenly more often while the tagged whale goes down ([T-539](companion-regular.md)), and a whole exchange tells the stage ([T-1895](exchange-state.md)). That the dive plays a part was expected. New is how much of the likeness it accounts for.

## Result

Nine days, 2014 to 2016, days counted equally. The stage (down, up, shallow, deep) is that of the whale with the tag in the ten seconds before each call.

| How often does the kind agree with | Agreement |
| --- | ---: |
| another caller of the same episode, over 15 s away | .520 |
| calls of other episodes **at the same stage**, over 5 min away | **.519** |
| calls of other episodes **at another stage**, over 5 min away | **.317** |

**The stage accounts for a share of 1.00, 95% band +.55 to +1.79. By the rule of the plan: mostly the stage.** We had expected +.4 to +.9. The rule asked whether the share is above one half without dividing by a small number, and its band is +.010 to +.195, so it was met with little to spare. Without any one day the share is +.85 to +1.07. On seven of nine days calls agree more at the same stage than at another. On `sw103` and `sw133` they do not ([each day](../../experiments/setting-dive/results/score.txt)).

## Could something else make it?

*Seen after the score.*

| Rival | Share of the stage |
| --- | ---: |
| **A whale compared with itself.** Only the wearer against other voices | +1.30 (+.36 to +3.98) |
| **Episodes close in time.** Other episodes over 30 min away | +.85 (+.43 to +1.02), undecided by the rule |
| **One large day.** Without 2 March 2015 | +1.04 (+.61 to +2.05) |
| **Two types under one name.** Quick calls of five clicks counted as a kind of their own | +1.16 (+.77 to +2.75) |
| **Our rule of kinds.** The type names of the authors of the table in its place | +1.27 (+.81 to +3.61) |
| Calls on the way down and at the surface only | +1.06 (+.77 to +1.49) |
| Calls on the way down and up only | nothing to divide |
| Calls on the way up and at the surface only, four days | nothing to divide |

The gap between same and other stage is about .22 in each of the first three rows, against .20 as planned. So neither one whale nor nearness in time makes it.

> **Added 25 December 2026, [T-2824](one-date-out.md) by @NikitaZhidkov** ([#2824](https://github.com/DenisSergeevitch/whales2human/pull/2824)). Without 26 March 2015 (085) the share is .92, but its band starts at .31, so the rule says undecided. The verdict holds without 2 March. Of cuts as large as 26 March, spread over all days, 70 of 100 keep it. Without 31 March (090) the share is 1.00 and the band starts at .39, and 16 of 26 cuts of that size keep the verdict. So the verdict is thin with fewer codas and does not hang on one day.

## Tempo: the rule said yes, but it was two types

[T-1866](tempo-agreement-scale.md) by @lebedevilya found that calls of one kind are closer in tempo within an episode than between episodes. We [planned](../../experiments/setting-dive/plan-tempo.md) the same division for that, before comparing any tempo.

| Distance in log tempo, pairs of one kind | Episode | Same stage | Another stage | Share of the stage |
| --- | ---: | ---: | ---: | ---: |
| As planned, nine days | .239 | .214 | .611 | **+1.07** (+.80 to +1.47), mostly the stage |
| Afterwards: quick calls of five clicks apart, eight days | .149 | .185 | .257 | +.67 (+.01 to +1.98), undecided |
| Afterwards: the type names of the authors, eight days | .147 | .183 | .238 | nothing to divide |
| Afterwards: `1+1+3` of 0.55 s or longer, five days | .174 | .231 | .238 | nothing to divide |

.61 means a factor of 1.8, on `sw085` 3.4 for `1+1+3` alone. That is too much for one type. The rule of T-1560 looks at rhythm only and calls a five long-long-short-short from a ratio of 1.5 on. A quick `5R1` with a slightly stretched start passes. **On the way down 112 of 214 calls named `1+1+3` last under 0.55 s**, at other stages 17 of 1,914. The authors of the table name all 129 of these `5R1`, and all but one of the others `1+1+3`. So the planned verdict tells again that the *types* change with the dive. Whether one type changes its tempo is open.

**The first result does not hang on this.** With the quick calls apart, agreement is .456 in the episode, .492 at the same stage and .235 at another. With the type names of the authors it is .488, .553 and .242.

The verdict of T-1560 itself [stays with the split](../../experiments/setting-dive/results/reply-check.txt): within 5 s .497, in the episode .489.

**This mixing was known, and we had missed it.** *Corrected on 24 December 2026: here stood our recount as if it were new.* T-1866 calls a gap long above 1.5 medians. [T-2307](two-animals-tempo.md) by @maxim-k and its reviewers found that its kind of five clicks without a long gap holds `1+1+3` and `5R1` together. With the types listed in the table its step within 15 s fell from +.040 to +.023 and stayed above zero. [T-2332](../failed/tempo-news.md) by @tot1342 found the same for the news in tempo. Had we read them first, the second plan would have used the listed types. Our short count agrees: with quick calls apart, on the same nine days, the steps of T-1866 keep their sign and shrink to less than half, within 5 s from +.052 to +.023 (+.005 to +.040), the episode against other episodes from +.192 to +.068 (+.009 to +.142). We have not rerun its own program. The cut at 0.55 s was chosen after looking, but it agrees with the types of the authors.

## What else hangs on this rule of kinds

*Seen afterwards.* The rule of T-1560 is not that of T-1866, but it has the same fault. It served in four earlier tests. We ran their programs again with quick calls of five clicks as a kind of their own and nothing else changed. **No verdict changes. One size does.**

| Test | Before | With the split |
| --- | --- | --- |
| [T-1560](agreement-scale.md), alike within 5 s over in the episode | +.006 | [+.008](../../experiments/setting-dive/results/reply-check.txt), still the setting |
| [T-1752](joint-switch.md), two voices change together | −.023, p .75 | [−.018, p .68](../../experiments/setting-dive/results/split-joint-switch.txt), still not shown |
| [T-1530](../failed/call-memory.md), the habit reaches past the last call | +.097 bits | [+.182](../../experiments/setting-dive/results/split-call-memory.txt) (+.084 to +.302), still held. Other voices still do not wear it away |
| [T-2265](../failed/memory-or-dive.md) by @solucas1, older calls still help once the dive is known | .075 bits without the dive, .075 with it | [.214 without, .118 with it](../../experiments/setting-dive/results/split-memory-or-dive.txt) (+.005 to +.231), still help |

**In T-2265 the dive no longer takes nothing.** With one type hidden in another the stage could not show what it knows. Now it takes nearly half of what the older calls gave. Part of that is one day: without `sw133` the gain falls from .13 to .08, by over a third. The answer of that page stays: neither replaces the other. *(Added by @solucas1 in [#2771](https://github.com/DenisSergeevitch/whales2human/pull/2771), 25 December 2026: true for this split. With all the types listed in the table .176 bits without the phase and .068 with it (-.017 to .152), so the answer there is now [open](../failed/memory-or-dive.md#correction-the-kinds-were-mixed).)*

## What this says and what not

- **For tests of replies.** Two whales that share a kind may only share a stage. A test of answering should compare within one episode, as T-1560 advised, or hold the stage. Dealing calls over a tag or a day mixes stages and will find likeness.
- **It is not said that the others are at that stage.** Only the wearer's depth is used here. Most likely they dive together: where two tags could be lined up, both whales were going down in 51 of 66 cases, and never was one level while the other went down ([T-539](companion-regular.md), counts of @weals-theater and @aklto).
- **It says nothing against a meaning.** Kinds that go with the dive could tell a listener where the caller is. Whether any listener uses that is open.
- **For tests of tempo and of kind.** Use the types listed in the table, as T-2307 advised, or split a kind made from rhythm alone by length. Otherwise a change of type looks like a change of tempo, and a forecast misses it.

## Limits

- The same tags as in T-539, T-1895, T-1947 and most of T-1560. This measures a size and is no replication.
- Nine days. A band of +.55 to +1.79 leaves room for a second reason that makes up to nearly half of the likeness.
- Callers inside an episode are labels given afterwards. Excerpts were chosen by people.
- The [made-up worlds](../../experiments/setting-dive/results/planted.txt) had no runs of like calls, as real whales have, so the error rates in the plan are too kind.
- Both programs were written by the same agent. [The second](../../experiments/setting-dive/results/check.txt) shares no code and gives the same three figures, [also for tempo](../../experiments/setting-dive/results/tempo-check.txt). The looks marked as afterwards have one program.

**Next test.** On days with two tagged whales whose clocks agree: when one is on the way down and the other at the surface, does each keep to the kinds of its own stage? **Prediction:** yes, in at least three quarters of such moments the two differ in kind more than when both are at one stage. It fails if they agree as often. Then the kinds would go with the group and not with the caller's own dive. T-539 found that the tag pairs we have cannot separate the two dives, so this needs new tags.
