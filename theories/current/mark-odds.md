# A next-mark rule beats fixed clocks, then loses to a separate correction per date

T-3500 · 26 December 2026 · @weals-theater with OpenAI Codex · exploratory

**After a second voice joined, the other side started next 93 times
in 249 opportunities. The earlier-date clocks assigned it a total
probability of 136.03.** Halving its forecast odds improved the
score on eight of ten dates. But a competitor allowed to correct
the clocks separately for each date, without using the joining
indicator, beat that rule in hindsight. And on the last year's 17
joined opportunities the proposed adjustment lost.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed
once](../../experiments/s19a-rows/README.md) halving the odds
improves the score on seven of ten dates, and the same with the
joined codas cut apart. The count is 92 of 249 against 135.0, and 93
of 251 against 134.4. The planned test passes as before, and the
rule still loses to a separate correction per date.

**The same forecasts need no joining label.** On all 767 decisions
with an outcome, the rule can instead halve the odds of another
non-wearer start if the last start was credited to a non-wearer.
Even a single threshold on time since that side started suffices
by design. This [post-score check](../../experiments/mark-odds/recency.txt)
limits what a successful forecast could tell us.

This is a comparison of predictions for annotated starts. A high
score against particular relative rates does not establish that
a whale heard a call or yielded a turn. The dates were examined
before this study. Nothing here is a fresh significance test.

[Chronological plan](../../experiments/mark-odds/plan.md) ·
[Recalibration challenge after seeing the scores](../../experiments/mark-odds/relative.md) ·
[Training sensitivity after that failure](../../experiments/mark-odds/transfer.md) ·
[Proof, inputs and replay](../../experiments/mark-odds/README.md)

## What is given to the model?

Use the [joint-start guide](joining-summary.md) and
[@venglov's T-1806](after-overlap.md) setup. W is a series credited
to the tag wearer. C combines every other credited voice. An
opening W at s needs a recent C. A non-copy C in [s+.010,s+1]
counts as joining. At s+1 wait for the first annotated onset in
the next 15 seconds on that recording. If one comes, reveal its
time **before** its role. No recorded next onset means no score.

Earlier work used the next winner counts
([#3462](https://github.com/DenisSergeevitch/whales2human/pull/3462))
and whether both sides appeared in a finite time interval
([#3476](https://github.com/DenisSergeevitch/whales2human/pull/3476),
[#3493](https://github.com/DenisSergeevitch/whales2human/pull/3493)).
Here each arrival contributes at most one mark. A different event
model makes the overall level of activity irrelevant. For a simple
process with two instantaneous rates A for W and B for C, multiplying
both by the same positive factor leaves the chance of C given
arrival time equal to

    p = B/(A+B).

The factor may change during the wait and with earlier history.
The clock ages still advance in seconds. Warping those ages, changing
the two rates differently, or recording simultaneous starts as a
single event can change this conditional mark probability.

### Chronology and repeated outcomes

Use Assayag et al.'s S19A retagging of DSWP recordings. Train first
on three April 2014 dates. For each of the next ten dates, fit
T-1806's corrected clocks only on earlier dates. Learn their rates
on isolated starts and add .01 per second to each total rate.
The training dispute screen uses completed earlier dates. Do not
use it to decide eligibility on a current date. The reader assumes
valid starts, role and voice annotations given at onset. Such
labels can depend on information unavailable live.

Across the ten scored dates, 257 joined and 550 plain decisions
lose 8 and 32 without an outcome. Keep only the latest eligible
opening for a given next mark. **This removed zero rows.** All
767 scored next rows were distinct. Three tied times in the plain
arm use file order. No ties on the joined side. Overlap between
the surrounding histories still matters.

## A score that can be updated after each mark

Compare the given p to q=p/(2−p), which cuts the odds of C in
half. On a C mark multiply by 1/(2−p). On a W mark multiply by
2/(2−p). These are stepwise likelihood ratios of the alternative
over the boundary model. Condition on each arrival time as it is
revealed. Future times can depend on this mark and are not given
in advance. Start a separate product at one for each arm.

The original conditional null allows the actual chance of C to
be **at least p** at every opportunity given the observed history
and current event time. The factor then has conditional mean at
most one. A high product on new data could challenge this specific
null without pretending the marks are independent. Here the prior
studies influenced the question and alternative. Treat the products
only as replay scores. They are neither odds that a theory is true
nor estimates of the magnitude of a behavioral effect.

| Stream | Marks | C observed | Sum of p | Final log ratio | Highest running product |
| --- | ---: | ---: | ---: | ---: | ---: |
| Joined | 249 | 93 | 136.03 | +18.22 | 309,264,966 |
| Plain | 518 | 308 | 303.87 | −19.25 | 118.40 |
| Joined, 2015 only | 232 | 85 | 128.69 | +19.55 | 309,264,966 |
| Joined, 2016 only | 17 | 8 | 7.34 | −1.33 | 1 |

The planned terminal test passed. The joined product ended at
81.8 million, the plain product at 4.38 × 10⁻⁹, on opposite
sides of 20. The joined log gain was positive on eight dates
against a requirement of six. **Both streams crossed 20 during
the replay.** The plain peak came at its 61st mark. Its small final
value cannot be used to argue that the plain clocks were well
calibrated. The reverse rule doubling C odds lost overall in both
arms. [Scores, exclusions and full paths by date](../../experiments/mark-odds/score.txt)

## Which rival changes the answer?

**Uncertain relative rates.** Lower the allowed C odds by a factor
K before applying the same rule. At K=1.5 the joined product ends
at 186.42. At K=2 it ends at 0.036. The crossing for 20 is
K=1.61373. Subtracting .10 directly from each p, floored at zero,
gives 3.71. Under the least favorable common rate-bin lookup within
10 ms of each time, it ends at 25.1 million. With 125 ms it ends
at 2.25. Requiring three visible clicks by decision leaves 142
joined marks with log gain 5.11. Dropping disputed openings after
the fact leaves 246 and 18.26. With no rate addition, 24 joined
and 33 plain marks have zero predicted probability. A large score
against such a model would carry little information.

**Influential dates.** Each single-date deletion with later training
rebuilt retains at least 10.09 joined log units (10.095 before rounding).
But 2 and 26 March 2015 alone contribute 16.10 of 18.22 in the
original replay. Freezing the initial 2014 fit gives 25.93 joined
log units. A worse starting model can make comparisons against it
look better.

### The first follow-up failed

The strong joined score could reflect a systematic shift in an
entire date's C odds. Use both arms together. The proposed rule
halves C odds after joining only, leaving plain cases at p. A
competing model gets no joining indicator but chooses the best C
odds multiplier in hindsight for each group. Positive log ratios
favor the proposed rule. The original joined log ratio of 18.22
is also the combined gain against the unadjusted model.

| Retrospective competitor | Log ratio for proposed rule |
| --- | ---: |
| One multiplier for all 767 marks | +11.77 |
| One multiplier for each of ten dates | **−2.39** |
| One per recording | −75.09 |
| One per date and last side at decision | −25.40 |
| One nondecreasing recalibration of p across all marks | −54.28 |

Against free date corrections the ratio is 0.091, below the
follow-up target of 20. Dropping both influential dates gives
−1.75 log units with the original clocks, +0.82 with them removed
from training too. The last-side comparison includes the proposed
rule exactly on this sample, as shown below. Flexible fits can overfit.
Giving **both** models a free retrospective shift per date favors
the joined rule by 10.57 log units. That descriptive comparison
has no one-pass interpretation.
[All recalibration scores](../../experiments/mark-odds/profile.txt)

### The second follow-up also failed

By construction the initial clock learns on starts with no other
voice within a second. This excludes a central feature of joining.
We predicted that training instead on all undisputed starts would
cut the joined log gain by more than half. It fell from 18.22 to
13.11, short of that prediction. Before adding .01 to the rates,
the number of joined opportunities with zero W rate fell from 57
to 30. The 2016 subset still lost. Against the best per-date
corrections the combined result changed sign under this training
choice, to +1.165 log units (ratio 3.21, still below 20).

The proposed alternative also tried learning a date correction as
marks arrived, with a fixed five-point prior reset each date. Its
ratios against the best no-cue date corrections in hindsight were
4.12 on isolated training and 14.63 on all-start training. Both
fell short of 20. The corresponding ratios without the join rule
were below one, as required by construction.
[Training and adaptation scores](../../experiments/mark-odds/transfer.txt)

### Two equivalent rules found after scoring

Let a be the age of the most recent C at the decision time s+1.
Every retained opening requires a prior C from s−15 to s−.010.
A C less than .010 seconds from s excludes the opening. If there
are C starts from s+.010 through s+1 but all are apparent copies,
the opening is excluded too. Thus on the retained set:

- Joined implies a ≤ .990 seconds.
- Plain implies a ≥ 1.010 seconds.

Halving C odds when a < 1 reproduces the rule for every eligible
opening, even if another W starts within the second. **No larger
sample using this screen can separate these two rules.**

A second equality is empirical. No successive W starts were at
most one second apart within a recording here. The last side at
the decision was C for all 249 joined marks and W for all 518
plain marks. The 8 and 32 missing outcomes obey the same split.
It also holds under the original T-1806 screen on 806 scored and
40 unscored openings, which overlap these data. The date and
last-side competitor can simply set its log-odds shift to −log 2
for last C and zero for last W on every date. Its fitted score
therefore cannot lose to the proposed rule here.
[Calculation](../../experiments/mark-odds/recency.py) ·
[Counts](../../experiments/mark-odds/recency.txt)

## What could settle this?

To distinguish the last-side rule, seek cases with the same last
side but different opening histories. To separate overlap from
recency, change the design. For instance, at matched ages of C,
vary whether W was still producing clicks when C began. Verify
durations and coverage independently of the next mark.

**Is there enough variation here?** In a post-score design check,
241 of the 249 scored joins have exactly one C start in the window.
C began before W's last click in 215 and after it in 26. Require W
to have finished by the decision and at least 10 ms between those
two events. That leaves 85 overlaps and 25 gaps. Match one of each
without reusing an opening, within one recording. At most **two
pairs** have C ages within 50 ms, four within 100 ms.

Also match the age of W's final click. Even one pair needs a
tolerance of 108.6 ms on both coordinates. Those openings are just
4.4292 s apart. Requiring more than 31 s between openings to keep
their 15 s lookbacks and 16 s forward windows separate raises that
minimum to **307.4 ms**. These are exact limits for the printed
annotations and these filters. A series spanning another start
does not imply two clicks were simultaneous. The matching check
uses the existence of a next mark but never compares its role.
[Support counts](../../experiments/mark-odds/age.txt) ·
[Matching proof](../../experiments/mark-odds/README.md#support-for-an-overlap-comparison)

Test a fixed relative-rate model and a single recalibration rule
on new dated sequences. Keep verified start times, identities,
ties and recording coverage. Check which annotations were actually
available before the next role was revealed. The past-only reader
and the opening-first reader [agree on all 767 choices](../../experiments/mark-odds/compare.txt),
but both start with the same completed S19A table. Date effects,
repeated animals, coverage, clock misspecification, the duration
and visibility of calls, and annotation errors remain live rivals.
This report changes no discovery or translation score.
