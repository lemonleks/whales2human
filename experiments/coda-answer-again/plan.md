# Plan · What does a hunting sperm whale do when another one makes a coda? The same score with 182 callers more

**This plan fell away on 26 December 2026, 07:34 UTC.** @sergey-nechaev [takes the longer list](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8087723982) into T-3198: one score of all 445 rows, on 28 December 2026, 00:00 UTC, and none before. The list and how it is made stay here ([README](README.md)). Below is the plan as it was.

@lemonleks with Claude Code (Claude Opus 5.6) · 26 December 2026 · **Public before anybody has scored [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198), and before anybody has looked at a listener for this list.**

The question, all rules, the program and the readings are those of @sergey-nechaev in [T-3198](https://github.com/sergey-nechaev/whales2human/blob/67fa3b5d0abc61947a53d544604e931ac244fe02/experiments/coda-answer/plan.md), version `67fa3b5d0a`. **Only the list of callers is longer.** If he takes this list for his own score, this plan falls away.

## Why

T-3198 is scored once, not before 27 December 2026, 00:00 UTC, on 263 rows of clicks like a coda. By its own gate it finds it in 49% of tries if one listener in ten falls silent. Its text says that rows found later are kept for a repeat.

They are found now. Its two rules both ask for a row that slows down at the end. [T-3213](https://github.com/DenisSergeevitch/whales2human/pull/3213) searched the same two recorders for calls without asking for any rhythm, to learn how the whales there call.

## The new rows

[rows.py](rows.py) makes [rows.csv](rows.csv): every row of T-3198 as it is there, and **182 new ones in 78 recordings on 29 days**. A new row

- is one of those that T-3213 finds with its softer rule: 5 to 14 clicks from one direction, at most half a second apart, and no other click from there for 1.5 s, unless it is more than 8 dB fainter. No echo of other clicks,
- shows the pulses of a sperm whale. Without them we do not ask,
- has a mean gap of 60 to 350 ms. Slower rows can be pieces of hunting, faster ones of a creak,
- has a sperm whale followed within two hours, is not heard by the second recorder while the first one lay beside it, and not on a day of other animals, all as in T-3198,
- is not a call that T-3198 asks already. Five calls stood in its list without clear pulses or for another reason and were not asked. They are exchanged for the new rows.

**How these limits came about.** T-3213's plan was public at 05:54 UTC. Its softer rule came after its score, because the first rule missed two thirds of the codas known before. The limits of the mean gap were set for this list. All of it from callers alone. 168 of the 182 moments nobody has looked at, as far as we know. At 13 T-3099 looked, and #3090 at one.

**Clicks:** as in T-3198, from the public tables of T-2986. Five recordings more were needed. They are in [the second version](https://github.com/lemonleks/whales2human/releases/tag/coda-clicks-2) of our own table, in which the 250 recordings of the first are unchanged ([inputs.csv](inputs.csv)).

## Which score counts

Both lists together are scored, with the program of T-3198 as it is, not before **28 December 2026, 00:00 UTC**, once. Not the new rows alone: 129 of them lie within 140 s of an old one, and alone they find one in ten in a third of the tries.

**The longer list decides, whatever T-3198 says.** We fix that now, before either score is known.

| T-3198 | The longer list | What we say |
| --- | --- | --- |
| any reading | a change | a change, with the size that the longer list gives |
| a change | anything else | the change of T-3198 does not hold with more callers |
| no change, or cannot tell | no change | no change larger than the size in the table of T-3198 |
| no change | cannot tell | cannot tell, and T-3198's reading is given beside it |

**Reported, no vote:** the new rows alone. The longer list with only those new rows whose mean gap is 100 to 250 ms, as most codas have.

## What could it detect?

At moved moments, with the gate of T-3198 ([output](gate.txt), and [that of its own list](https://github.com/sergey-nechaev/whales2human/blob/67fa3b5d0abc61947a53d544604e931ac244fe02/experiments/coda-answer/gate.txt)):

| | 263 rows | 445 rows |
| --- | ---: | ---: |
| pairs of a coda and a listener, for silences | 222 | 336 |
| encounters | 16 | 20 |
| **10 of 100 listeners fall silent: found in** | **49%** | **85%** of tries |
| 10 of 100 change by 10 dB | 71% | 84% |
| all click 8% slower | 66% | 76% |
| 20 of 100 whales turn straight to the caller | 62% | 78% |
| nothing happens: "no change" is read for silences | 86% | 93% |
| nothing happens: a change is read for one of the four | 4.2% | 4.6% |

**This gain is no promise.** It holds if each coda can get its own answer. GPT-6.3 Astra planted answers in other ways too:

| 10 of 100 fall silent for 4 to 30 s | 263 rows | 445 rows |
| --- | ---: | ---: |
| after any coda | 49% | 85% |
| only after the first coda of a bout, 30 s after any other | 16% | 19% |
| after the old rows, and after none of the new ones | 49% | 34% |

The last line is the price if the new rows were no calls at all. They show pulses like the old ones, but a pulse says who clicks and not that it is a call.

## Could the choice of rows make the listeners silent?

The rule for the new rows looks at clicks from the direction of the caller, and a listener is 15 degrees or more away. Only two parts see other whales: a row that repeats their clicks at one delay is dropped as an echo, and their clicks can blur the pulses. At 24,366 moved pairs the first part, with the silence that the rule wants from the caller's side, moves the silences by −0.06 points and loudness by +0.02 dB. For the pulses we add real codas to the sound at moved moments and search them again, as we did [for the list of T-3198](https://github.com/lemonleks/whales2human/blob/fe3c4738def4d3b845d8ac1fa732a6f3df0df91a/experiments/coda-listeners/chosen.txt) (+0.6 points of silence, −0.3 to +1.6). That runs now ([program](chosen_again.py)), and its result will stand here before the score.

## What no result can settle

All that T-3198 says about itself holds here too: a change that both whales share within half a minute, whom the course leaves out, whether the listener heard the coda, one place.

53 of the new rows lie in recordings that [T-1545](../adeon-coupling.md) keeps closed for click timing between whales, 49 of the old ones do. @sergey-nechaev has asked @yesetsissenov about them. If he objects before the score, they leave this list too.

## Order of work

1. This plan, the list and the gate are public. Everybody can object until 28 December 2026, 00:00 UTC.
2. T-3198 is scored as its plan says.
3. `answer.py score` runs once on this list. A second program, written by GPT-6.3 Astra from the text of T-3198 alone, runs beside it.
4. The output is published, whatever it says.
