# Plan: does a bonobo's call foretell what the others do next?

Owner: @NikitaZhidkov. Written by an agent (Claude) on 24 December 2026, before any count of what the others did was split by kind of call.

## Question

This project asks of sperm whales whether a certain sound tells what another whale does next, beyond what it was doing already. For whales the tables are thin. A table of wild bonobos has the needed columns. So we put the same question to a species close to us:

**When a bonobo gives a yelp rather than a peep, do the others more often begin something new in the next two minutes, given what they, the caller and the forest were doing at the call?**

Berthet, Surbeck and Townsend (Science 2025) read the yelp as "Let's do that" and the peep as "I would like to…", because peeps "are less associated with changes in behaviours in the audience" while yelps "are associated with changes in the behaviours of the audience". They took the meaning of a call from everything around it at once: what the caller did at the call, what caller and others did after it, and events. A call that merely goes with a lively moment would look the same.

## Closest results

- No page or PR of this project uses apes or monkeys for this question (search of LOG, SOURCES, theories, discoveries and PRs on 24 December 2026).
- T-2406 and T-2629 ask it of meerkats that set off. T-2642 asks it of sperm whales after a coda.
- Wartel and others (PeerJ 2026) re-analysed the same bonobo table. They found that the method yields patterns in shuffled data and that the kinds of call as a whole do not differ more than by chance (p = .26). They did not separate before from after, nor test the yelp against the peep.

This is a new analysis of a known table, not new observations.

## Explanations that predict different numbers

| Explanation | After a yelp, compared with a peep | Before the yelp |
| --- | --- | --- |
| The kind of call foretells the others' change | More change, also at equal circumstances | No more change |
| It goes with circumstances on record | The gap goes when circumstances are held equal | |
| Yelps were watched for a longer or shorter time | The gap goes when the length of the follow is held equal | |
| It accompanies a change already under way | More change | More change too |

## Data

Final dataset, figshare 10.6084/m9.figshare.26217803.v1, `xdata.txt`, SHA-256 `84ad7b48bb41cf55b4f92c5a2fcf57780ad5590b0b4d941684f3a843b1abd6a4`. Collected by M. Berthet at Kokolopori, November 2022 to March 2023. No licence is stated, so we link and copy nothing. 735 calls, 343 columns. For each call:

- recording name, which holds date, clock minute and caller;
- what the caller was doing at the call;
- what at least one visible other **started**, **kept doing** or **stopped** in the follow after it;
- events at the call, such as food, other calls, an encounter.

A follow lasted 2 minutes, or ended when the caller called again or was lost from sight. Half of all follows are shorter than 27 seconds.

**Check of the file.** `ape.py rebuild` gives F(19,95) = 2.13, the paper's number. The five main axes hold 14.32, 2.98, 2.35, 2.08 and 2.04% of the variation, against 15.00, 3.12, 2.46, 2.18 and 2.14 in the paper: all lower by the same factor of 1.05. We do not know why. It has no part in the test.

## What was already seen

The paper's sentences on each call, as quoted. The yes, no and missing counts of every column over all calls together. The number of calls, days and callers and the length of the follow by kind of call. **Not seen:** any count of what others or the caller did after a call, split by kind of call.

## Who counts

- A call counts if at least one other was seen to be doing something at the call (total column "Keeps" or "Stops" of the audience is yes). 700 of 735 count. The other 35 are left out.
- Kinds: single peep 165, yelp 104, peep-yelp 111, high-hoot 59, grunt 46, whistle 41. The 174 others (all pairs of calls, and single low-hoots) form one group. All 700 help to estimate the effect of circumstances. The claim rests on yelp against peep.
- 61 days, 30 callers. Peeps come from 43 days and 27 callers, yelps from 34 days and 25 callers.

## What is scored

**Change** (main outcome): at least one other started any behaviour on the list, except calling. 333 of 700. A missing part counts as no unless another part is yes.

Side outcomes: others start to **move** (254), others **call** (446), the caller's **own change** (294) and **own move** (204). The caller's acts are never mixed with those of the others.

## Comparison

One straight-line regression of the outcome (0 or 1) on the kind of call, with the peep as reference. The number for the yelp is a gap in points of a percentage. Held equal:

- **length of the follow**: logarithm of the seconds, its square, and whether it lasted the full 120 s;
- **what the others were doing at the call** ("Keeps" or "Stops" is yes): moving, feeding, resting, nest, grooming, playing, mother with infant, and how many of these seven at once;
- **what the caller was doing at the call**: moving, feeding, resting, building a nest, grooming, display, and any of eleven rarer social acts (receives or gives aggression, gives affection to a female or male, plays, mother with infant, genital rubbing with a female, sex, mounting, approaches a female);
- **events at the call**: soft or loud call in the party, loud call of another party, food, encounter, disturbance, thunder or rain, play and display of others;
- **clock time** (three powers of (minutes after midnight − 660)/180), community, sex;
- **caller**: one term for each of the callers with at least 10 of the 735 calls.

Calls of one day depend on each other. So errors come from leaving out one day at a time (jackknife), with the t distribution at days − 1.

**Mirror in time.** 349 calls ended an earlier follow of the same caller: same day, the previous call of that caller on record, its follow shorter than 120 s, and the difference of the clock minutes within 60 s of its length. For 332 of them that earlier follow counts by the rule above (47 days; 95 peeps, 61 yelps). There we ask whether the kind of **this** call tells what the others did in the follow it **ended**. Held equal: length, circumstances and kind of call of that earlier follow, but not the caller terms.

## Decision, fixed now

Main number: yelp minus peep in "change", full comparison.

- **ECHO**: p < .05 and above zero, and the mirror is also above zero with p < .05. The call goes with change but does not foretell it.
- **YES**: p < .05 and above zero, and no such mirror.
- **NO**: otherwise, if the upper end of the 95% range is below 19 points.
- **UNDECIDED**: everything else.

Why 19 points: chimpanzees that set off with a "travel hoo" were joined in 55 of 77 cases, against 30 of 89 without it (Gruber and Zuberbühler 2013). That gap is 37.7 points. We ask for half of it.

Reported whatever comes out: the gap raw, then with length, circumstances, caller, and the caller's own next act added one by one; all side outcomes before and after; every kind of call against the peep; one test of all kinds together; and a forecast on days not used for fitting, with and without the kind of call (logistic regression, penalty 5, log loss in bits).

## How often the rule errs

1,000 made-up outcomes per row (`ape.py trials 1000`). Calls, callers, days, follow times and circumstances are the real ones. Only the others' behaviour is made up: it depends on circumstances at random strength, singly and in pairs, on a common mood of the day and of each 10-minute bout, and grows with the length of the follow in a curved way. The plain test has none of this built in.

| Made-up world | YES | ECHO | NO | UNDECIDED | Plain test (Fisher) finds a gap |
| --- | --- | --- | --- | --- | --- |
| No link | 1.6% | 0 | 91.0% | 7.4% | 13.0% |
| No link, circumstances count double | 2.0% | 0 | 94.9% | 3.1% | 14.3% |
| No link, change rarer (35%) | 1.2% | 0 | 92.9% | 5.9% | 12.8% |
| **Artefact:** hidden stir doubles change and is twice as common at yelps | 5.7% | 0.1% | 78.2% | 16.0% | 10.0% |
| **Artefact:** 19 points more change both before and after a yelp | 49.5% | 28.2% | 6.8% | 15.5% | 53.5% |
| Yelp +10 points | 36.3% | 0.9% | 34.3% | 28.5% | 20.8% |
| Yelp +15 points | 71.2% | 1.3% | 8.6% | 18.9% | 41.9% |
| Yelp +19 points | 89.5% | 1.7% | 1.4% | 7.4% | 64.5% |
| Yelp +25 points | 96.9% | 2.1% | 0.1% | 0.9% | 88.2% |

So false yeses stay below 5%, and a gap of 15 points or more is found in at least 71%. The test of all kinds together finds a gap where there is none in 4.4 to 5.2%.

**The mirror is weak.** It catches a change that runs through both sides of the yelp in only 28 to 36% of tries. A YES would therefore not rule out that yelps come in the middle of a change.

## What this cannot show

- It cannot show that the call causes the change. The caller may see the same thing as the others.
- One person watched, heard the call and noted the others. Knowing the call may have coloured the notes.
- The number of others in sight is not in the table. With more in sight, someone starts something more often.
- The table says "at least one other" and gives no names, so no listener can be followed.
- One season, three communities, one site.
- A no for the yelp against the peep is not a no for every call of the bonobo.
