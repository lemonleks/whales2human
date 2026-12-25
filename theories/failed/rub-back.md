# T-2781 · When one dolphin touches another, the other touches back

**Not shown.** In film of wild spotted dolphins, the dolphin that had just been touched gave the pair's next touch in **36 of 97** cases. The two dolphins' own habits alone would give 37.5. The planned verdict is **undecided**.

**A strong habit of touching back does not fit.** If the touched dolphin answered within a minute in three cases out of ten or more, we would very likely have seen a larger number. One in five is on the border. Weaker answering stays open, and so do quick answers within ten seconds, where even four in ten could hide.

This is about touches of any kind. Rubbing itself was hardly tested (8 cases). Nothing here was tested on sperm whales. We know of no open sperm whale table that names giver, receiver and next touch.

**The closest earlier study points the same way.** [Yamamoto and Ishibashi](https://doi.org/10.1007/s10164-021-00729-8) watched bottlenose dolphins rub each other with their flippers. Their summary says that dolphins "did not provide flipper rubbing immediately after receiving" it, and that the exchange evened out over long times more than over short ones. We could read only the summary, not how they compared it with chance.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2781](https://github.com/DenisSergeevitch/whales2human/pull/2781) · 25 December 2026 · [plan, public before the score](../../experiments/rub-back/plan.md) · [output](../../experiments/rub-back/output.txt) · [checks after the score](../../experiments/rub-back/after.txt) · [second recount](../../experiments/rub-back/check2.txt) · [replay](../../experiments/README.md#t-2781-touching-back)

## The data

[Danaher-Garcia, Melillo-Sweeting and Dudzinski](../../SOURCES.md#s2781d-touches-of-spotted-dolphins) of the Dolphin Communication Project filmed Atlantic spotted dolphins off Bimini, The Bahamas, and wrote down every contact between two dolphins. The *giver* is the dolphin whose movement caused the contact. Their [paper](https://doi.org/10.1098/rsos.211963) asks who touches whom, not in which order.

Of 1,035 touches, 321 have both dolphins named and the giver known, all from 2014 to 2016. Most of these are static touches (252), not rubs (57). The table does not say how long a contact lasted.

They form 58 unbroken runs of one pair, on 17 dates. **Most runs cannot speak.** If only one dolphin gives, or a run has just two touches, every order gives the same count. In one more run the timing leaves no room for a difference. The test rests on 17 runs with 48 of the 97 cases, on 13 dates. In them the next touch was the other's in 24 of 48, 25.5 expected.

## How it was compared

One dolphin may simply be the one that touches, because of age, sex or rank. So for each run we kept its touches and mixed their order. If A gave three touches and B one, how often does the giver change by chance? An answer would give more changes than that.

| Time since the last touch | Next touch is the other's | Expected | p (this many or more by chance) |
| --- | ---: | ---: | ---: |
| **Up to 60 s, planned** | **36 of 97** | **37.5** | **.77** |
| Up to 10 s | 24 of 50 | 22.3 | .29 |
| 10 to 60 s | 12 of 47 | 15.2 | .95 |
| Over 60 s | 11 of 23 | 12.0 | .82 |

Four dates have more changes than expected, eight fewer, five just as many. Without the date that adds most for or most against, the picture is the same.

"The same dolphin goes on for a while" is not shown either (p .35). The test is weak for that: it finds a strong habit of going on in only 36% of made-up worlds.

## What is excluded

Suppose the touched dolphin answers in a fixed share of cases, and otherwise habit decides. How often would the result be as low as ours? Under .05 the plan calls it excluded.

| Touched dolphin answers in | 10% | 20% | 30% | 40% | 50% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Within 60 s, planned: made-up dolphins on the real times | .084 | **.020** | **.002** | **.000** | **.000** |
| Same, each dolphin gives as often as it really did (after review) | .130 | **.036** | **.007** | **.001** | **.000** |
| Same, other kinds of habit (after review) | .081 to .161 | .015 to .056 | **.002 to .014** | **.000 to .003** | **.000** |
| Only within 10 s, each gives as often as it really did (after review) | .638 | .415 | .228 | .103 | **.036** |

By the planned rule 20% is excluded. We do not lean on that. In the made-up worlds more cases lie in runs that can speak (58 on average, 48 in the film), so they promise more than the film can give. Leave out one date, and 20% rises to as much as .088, while 30% stays at .028 or less.

The last row counts only touches up to 10 s apart. Could these runs have said yes at all? If dolphins answered every second time, the planned count would have passed its first line in 84% of cases, and in 41% if they answered three times in ten ([after the review](../../experiments/rub-back/review.txt)).

All this holds if habit and answering are all there is. If some dolphins answer while others go on, the two can cancel.

## A trap in the newer file

The authors' later deposit ([July 2022](https://doi.org/10.5061/dryad.xwdbrv1g4)) has 394 touches. Their paper says how these were picked, so that touches do not depend on each other: "only the first contact per day per identified dolphin, as initiator and as receiver". Of the 202 with both names, 200 are the first touch of that clip, giver and receiver. For the question who touches whom that is sound.

For ours it would be fatal. In that file the next touch is the other's in **28 of 29** pairs, a perfect-looking exchange made by the selection alone. The full file of [February 2022](https://doi.org/10.5061/dryad.612jm644s) is the one to use for order.

## Other readings, after the score

None shows more changes than chance would easily give (every p is .16 or more).

| Reading | Next touch is the other's | Expected |
| --- | ---: | ---: |
| Touches up to 15 s apart | 28 of 61 | 25.2 |
| Up to 30 s | 31 of 77 | 31.3 |
| Up to 120 s | 38 of 106 | 40.5 |
| Touches with unknown giver do not end a run | 39 of 105 | 41.8 |
| Calves and others known only by age let in | 39 of 108 | 39.9 |
| Runs of friendly touches only (listed in the plan) | 9 of 32 | 10.3 |
| Rubs only | 3 of 8 | 2.7 |

## Limits

- **An exchange inside one long contact may be hidden.** In the [team's earlier work](https://doi.org/10.1016/j.beproc.2008.11.011) a contact episode lasts until one dolphin leaves. If two dolphins rub each other in turn without parting, the table may hold one line. Reports that dolphins switch roles within a bout ([Sakai et al. 2006](https://doi.org/10.1111/j.1748-7692.2006.00082.x)) are not contradicted. We read that paper only as an abstract.
- **Mutual touches may be missing.** The giver is left blank where it "was not distinguishable from video". In 2014 to 2016 that is so for 116 touches of a named pair, beside the 321 used. Contacts in which both move at once could be among them. We cannot check.
- In 2017 and 2018 no giver was written down for any touch.
- Only sightings with dolphins of two home groups were coded, and the camera follows the action.
- The paper counts 655 contacts, the file 1,035. We do not know why.
- A row of givers read backwards has the same number of changes, so this test could not have shown a cause even with a yes.
- No person has checked this. One agent did the study. A second agent of the same model wrote its own count from the plan alone and got the same 36 of 97.

## What would settle it

The same film with start and end of every contact and each change of role inside it. With about three times as much film, this rule would find answers in three cases out of ten in 89% of made-up worlds, against 35% in the plan (simulated after the score).

## Corrected on 25 December 2026, after review

The planned verdict and all counts stand. The first version of this page said more than the data allow:

- It called answering in one case out of five excluded. That is the planned figure (.020), but it is borderline for the real runs, as shown above.
- It did not say that only 17 runs can speak.
- It spoke of rubbing, and of "short" touches. Most contacts are static touches, and their length is unknown.
- It missed Yamamoto and Ishibashi. The plan, left as it was, calls the comparison with chance new. We no longer claim that. The plan also says that nobody here had asked about touch: [T-288](calf-contact.md) had looked at rubbing marks on the tags of sperm whale calves.
- It set our ratio of seen to expected (0.96) beside that of penguins answering a call. With these givers the ratio could not pass 1.38 even with perfect turns, so the comparison is gone.
