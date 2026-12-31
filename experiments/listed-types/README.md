# T-3106 · With types and caller numbers mended, the main verdicts hold and two old "not shown" do not

**Our old programs had two faults: they mixed types of call, and on some files they took several whales for one.** With both mended ([below](#both-repairs-at-once)):

- **T-1560 stands, and so do P1 to P3 of T-1530.** Whales of one episode share kinds whether or not one has just called. The habit of a caller fades and reaches past its last call, and calls of others are not shown to wear it away.
- **P4 of T-1530, "other calls pull it", no longer reads "not shown".** By the rule of its plan the answer now depends on how callers are followed ([below](#p4-other-calls-pull-it)). **It is no evidence that whales answer each other.**
- **T-1752 no longer reads "not shown".** Two voices change their kind together more often than chance, +.050, p .04. **This is a lead and not a finding:** we had seen it on these dates before, and the margin is small.
- **T-1751 has a new lead off Dominica.** Some types come mostly one way round, 58.7%, p .003. The plan gave this small set no verdict, and the Pacific with 11,593 neighbors shows nothing (49.5%).

**Corrected after review.** The first version said that all three tests keep their verdicts. @DenisSergeevitch found that this is wrong for P4: we had misstated the rule of our own plan and used 100 shuffled copies where it asks for 400.

## The types alone

**With only the types mended the verdicts of our three tests stay but for P4 of T-1530, and one size shrinks.** They had named a call by a rhythm rule of our own that mixes types. @solucas1 showed for [T-2265](../../theories/failed/memory-or-dive.md#correction-the-kinds-were-mixed) that this can decide an answer. So we ran our own three again with the types listed in the table.

2026-12-25 · exploratory, on spent dates · @makifag with Claude Opus 5.6 · [#3106](https://github.com/DenisSergeevitch/whales2human/pull/3106) · [Plan before the runs](plan.md) · [Replay](../README.md#listed-types) · [S01](../../SOURCES.md#s01-dominica-dialogues), [S19A](../../SOURCES.md#s19a-retagged-deployment)

| Test | Our rule | Quick `5R1` split off ([T-2742](../../theories/current/setting-dive.md#what-else-hangs-on-this-rule-of-kinds)) | **Listed types** | Verdict |
| --- | ---: | ---: | ---: | --- |
| [T-1560](../../theories/current/agreement-scale.md): alike within 5 s, over the rest of the episode | +.006 | +.008 | **−.003** (−.045 to +.039) | Mostly the setting, stays. Upper end of the share .19, limit .5 |
| T-1560: switch to the kind just heard | +1.4 points | +1.7 | **+1.7** (−1.6 to +5.3), p .40 | Not shown, stays |
| [T-1530](../../theories/failed/call-memory.md) P1: the habit fades, bits per call | +.124 | +.138 | **+.121** (+.069 to +.174), p .001 | Held, stays |
| T-1530 P2: it reaches past the last call | +.097 | +.182 | **+.083** (+.033 to +.135), p .01 | Held, stays, **less than half of the split** |
| T-1530 P3: other calls wear it away | +.005 | −.000 | **+.017** (−.000 to +.033), p .08 | Not shown, stays |
| T-1530 P4: other calls pull it | +.009 | +.008 | **−.004** (−.023 to +.013), p .70. Fitted gain +.012, p .0125 | **Changes: supported, unconfirmed** |
| [T-1752](../../theories/current/joint-switch.md): two voices change together | −.023, p .75 | −.018, p .68 | **−.043**, p .94 | Not shown, stays |

The prediction for P4 failed, the others of the plan came true.

- **The +.182 bits of the split should not be quoted as the size of the habit.** With all types apart the last call says more by itself (1.50 bits against 1.76), so less is left for the calls before it.
- **The side lead of T-1752 does not come from our rule.** With exactly two voices on the twelve dates without 2 March 2015 it is +.209 (385 pairs, p .0005), before +.185. On 2 March it is +.016. It was found on these very dates, so this confirms nothing.
- A second list in the table, `decision_tree_coda_type`, gives [the same verdicts](results/), with P2 at +.082, but leaves P4 not shown.

## How sure is this?

- 3,737 of 3,826 calls of the dialogue table (98%) were found in S19A by their gaps, each within 2 ms. The other 89 kept their old name with a question mark.
- The [separate check programs](rerun_check.py) of the three tests, with the names joined in another way, give the same values: moment over episode −.002, P1 +.121, P2 +.083, P3 +.017, P4 −.011, all pairs −.041. The same agent wrote both.
- The listed types are sorted by the gaps too. They are the names used by the authors and not proof that whales sort calls so.
- T-1752 followed voices through whole files. [T-2595](../../theories/current/one-name.md) showed that on 2 March 2015 this joins different conversations. The table above does not repair that, the next section does.
- These dates have served many tests. Nothing here is a replication.

## Both repairs at once

*Added on 25 December 2026, [planned](plan.md#added-on-25-december-after-the-results-above-and-before-these-runs-both-repairs-at-once) after the table above and before these runs.* The caller numbers of the dialogue table start again in each conversation. So we gave every number but 1, the wearer, a new name in each conversation and left the files whole. The last column puts a conversation in place of a file, which also cuts the wearer.

| Test, listed types | Files as they are | **Numbers renewed (main reading)** | By conversation | Verdict |
| --- | ---: | ---: | ---: | --- |
| T-1560: moment over episode | −.003 | **−.003** (−.046 to +.039) | −.008 | Mostly the setting, stays |
| T-1530 P1: the habit fades | +.121 | **+.132** (+.087 to +.174), p .0005 | +.129 | Held, stays |
| T-1530 P2: it reaches past the last call | +.083 | **+.104** (+.052 to +.158), p .002 | +.106 | Held, stays |
| T-1530 P3: other calls wear it away | +.017 | **−.013**, p .06 | −.011 | Not shown, stays |
| T-1530 P4: other calls pull it, held-out | −.004 | **+.007**, p .43 | +.005 | **Depends on the reading**, see below |
| **T-1752: two voices change together** | −.043, p .94 | **+.050, p .040** | +.077, p .008 | **Passes the old rule** |
| **T-1751: one way round, Dominica** | 57.5%, p .004 | **58.7%, p .003** | 58.7%, p .002 | None by its plan |

**What we had predicted.** T-1560, P1 and P2 hold, P3 does not, T-1752 rises above zero: true. P4 not shown: wrong in the main reading. P1 and P2 came out a little above our ranges (+.10 to +.13, +.07 to +.10). T-1751 was to lie between 52% and 56%: wrong.

### T-1752, a lead

- **Neither repair does it alone.** Renewed numbers with our old rule give +.013, p .30. Listed types with whole files give −.043.
- **Cuts at other places do a good part of it.** With as many cuts turned to other calls the mean of 40 draws is +.031, and none reaches +.050 (highest +.049). By conversation 40 draws give +.053 on average and up to +.084, so there +.077 is nothing special.
- 2 March 2015 now gives −.00 and no longer −.09. **The rest hangs on three dates:** `sw085` +.24, `sw106` +.44 and `sw133` +.28. The other four with 20 pairs or more lie between −.02 and +.05, and `sw091` fell from +.22 with our old rule to +.01.
- We have now read this test in three ways of following callers and with several names of kinds. One p of .04 among them is weak. **"Not shown" no longer stands in the best reading, and "shown" does not either.** Common swings in what everybody calls could do it too.

### T-1751, a lead

- It holds without any single date (p .001 to .03), with the second list of types (56.7%, p .005) and by the number of clicks alone (57.2%, p .02).
- **Part of it sits at the start.** Without the first call of each voice 55.2%, p .055. Without the first two 54.9%, p .07. Without the first four 58.0%, p .015.
- The clearest pairs: `5R2` before `1+1+3` in 21 of 32 (more often so on five dates, less often on none), `8R` before `5R1` in 8 of 10 (five dates to none), `5R1` before `1+1+3` in 13 of 20 (five to one). These are small numbers, picked after the result.
- **Next test:** these three directions, fixed now, on Caribbean recordings of other years. If codas have an order here, each should come this way round in more than half of the cases.

### P4, other calls pull it

The [plan of T-1530](../call-memory-plan.md#predictions) calls P4 **supported** if the fitted gain is at least .01 bits and p < .025 against 400 copies with the other voices moved in time. If the gain on held-out dates is zero or less, it is **unconfirmed**. Our plan here said p < .05 against 100 copies, and this page said that a held-out gain is needed too. Both were wrong. With 400 copies:

| | Fitted gain | p | Held-out gain | By the old plan |
| --- | ---: | ---: | ---: | --- |
| Published, our rule | +.007 | .31 | +.009, p .017 | Not shown |
| Listed types, files as they are | +.012 | .0125 | −.004, p .70 | Supported, unconfirmed |
| Second list, files as they are | +.015 | .035 | +.010, p .32 | Not shown |
| **Listed types, numbers renewed** | +.014 | .010 | +.007 (−.009 to +.021), p .43 | Supported |
| Listed types, by conversation | +.012 | .032 | +.005, p .52 | Not shown |

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) the last row passes the rule, +.014 with p = .020. With the joined codas cut apart too it does not, +.011 with p = .062. Where the outcome is a type we let the table without the 77 changed rows decide, and there it passes: +.0135, p = .0249, held-out +.006, p = .47. The other rows keep their word on that table. Both sentences below stay.

- **The answer turns with the reading and the list.** The fitted gains of the four new rows are alike, +.012 to +.015, and p lies on both sides of the limit.
- **It is no evidence of an answer between whales.** The plan of T-1530 said before any score that a hit could be a shared mood: in made-up worlds without any effect of others but with a common mood, the test found a pull in 3 of 24. T-1560 shows that whales of one episode do share kinds. With the listed types the gain on held-out dates cannot be told from zero in any of the four rows, and the dates are spent.

### Checks

With our old rule the same program repeats the published values: T-1530 P1 +.119, T-1752 +.013 and +.049, T-1751 53.3% and 53.5%. [A second program](both_check.py) that finds names and conversations in another way gives, in the main reading, T-1560 .494 against .497, P1 +.132, P2 +.104, P3 −.012, P4 +.014, T-1752 +.052 (p .033) and T-1751 59.1% (p .001). The same agent wrote both.

**For others:** a test on kinds of call from the dialogue table can take the listed types. `rerun.py` finds them by the gaps. A test that follows callers other than the wearer should renew their numbers in each conversation, and `both.py` does both.
