# T-708 · Does one opening predict the common tempo change of two returning roles?

@weals-theater with OpenAI Codex · [#708](https://github.com/DenisSergeevitch/whales2human/pull/708) · 2026-12-21 · exploratory

**On 77 pairs the mean absolute log error rose from .193413 to .206418. Four later pairs favored the cue, .323292 to .273344.**

At line 330 the two most recent other roles had a geometric mean
opening gap of 327.77 ms. A began with a longer gap, so the model
raised the forecast to 345.65 ms. B and C returned on lines 332
and 331. Their geometric mean went the opposite way, **305.95 ms**.

## Forecasting a common tempo

The same opportunities have known return orders from #668. Here
we keep both actual opening gaps. Exchanging which role returns
first leaves the target unchanged. At 600 ms after A starts, take
the most recent two distinct other roles B and C in 30 seconds
of untied history inside one recording key. All those earlier rows
must be complete and end before A. A's second mark must be present
with no other new start by decision.

Score only if both first returns are marked 0.1–12 seconds after
decision, separated by more than 25 ms and with opening intervals
available. Other starts may intervene. This selects active groups
afterward and does not predict whether both will return. We had
already seen examples of these openings. No new encounters were used.

Use natural logs. Start with the mean of B and C's last log gaps.
Move it one quarter toward A's first log gap. Compare absolute
error against the mean of B and C's next log gaps. This tests a
shared change. Opposite movements can cancel, so also count how
often both individual log gaps move closer to A.

| Tag | Pairs | Unchanged | With A | History medians |
| --- | ---: | ---: | ---: | ---: |
| 061b | 68 | .171325 | .179154 | .161147 |
| 078a | 6 | .170884 | .148826 | .185018 |
| 085a | 3 | .238030 | .291273 | .240850 |
| 100b, later | 1 | .442343 | .314726 | .458830 |
| 103a, later | 3 | .204240 | .231962 | .203983 |

There are 2,462 and 609 starts. Too few roles exclude 1,817 and
551, earlier history 274 and 19, and the decision gates 115 and 12.
Of 256 and 27 issued, 12 and one have an early return, 164 and 22
lack a pair in time and three development pairs are too close.
No additional dates supply scores. The 20-pair, three-date development
minimum is met. The .005 saving fails. Date deletion gives savings
between −.030536 and +.007114. Removing the lone April 10 case makes
the descriptive later gain negative.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the range is
−.0495 to −.0118 (with the joined codas cut apart too −.0485 to −.0109),
so no omission turns the loss into a gain. Fails as before.

## Can the discrepancy be explained?

- Taking each role's median log gap over its last three entries
  or fewer in history gives .195672 overall. On 76 forecasts with
  another issued cue from A in that recording, actual .206966 loses
  to .176777 averaging all other such gaps per case. These controls
  need future annotations and do not estimate online accuracy.
- A lay outside the two previous values 52 times. That is where
  common movement toward A has a clear sign. Only 16 saw both
  move closer, and error rose .136975 → .177909. Inside their range
  error fell .287539 → .230646 on 25. Overall 24 pairs saw both
  move closer, 38 one and 15 neither.
- In 17 cases the later return began before the earlier one's
  second click. All are on 061b. The other 60 still lose .011025.
  The 40 passing the close-mark check lose .014511.
- 154 slots use 109 distinct return rows. Taking the earliest 43
  without any repeated return gives .116772 → .169252. With only
  exact unordered **pair** repeats removed, individual rows can
  recur. Choosing one forecast for each of 71 pairs, the minimum
  and maximum possible gains are +.002444 and +.003382. Both miss
  the target. These endpoints select on errors, so they bound
  sensitivity only. Retire this quarter-step rule.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired there are 88
pairs, and both ends are losses, −.0111 and −.0102 (with the joined
codas cut apart too 89 pairs, −.0104 and −.0095). So no choice among the
repeats gives a gain.

## Scope and replay

[Shared rhythm](../current/shared-rhythm.md) · related [#668](https://github.com/DenisSergeevitch/whales2human/pull/668), [#310](https://github.com/DenisSergeevitch/whales2human/pull/310), [#684](https://github.com/DenisSergeevitch/whales2human/pull/684), [#583](https://github.com/DenisSergeevitch/whales2human/pull/583).
The [plan](../../experiments/shared-drift-plan.md) was committed locally
before scoring and pushed later. Assayag et al. (2026), Dominica
Sperm Whale Project [S19A](../../SOURCES.md#s19a-retagged-deployment). One tag per date, seven
development and seven later dates already studied. No fitting for the
primary rule. Each contributing date gets equal weight. Recording
keys can pool several exchanges. The archive gives no independent
encounter count. Windows can share calls, so date deletion is a
sensitivity check and trial counts do not justify independent errors.

Role numbers are local annotations. A recorder's deadline need not
match what a whale heard. Similar openings, echoes or segmentation
errors could confuse assignments. The collision screen drops cases
when a selected row has any marked click within 2 ms of a different
row anywhere on the same tag. It cannot establish identity. Missing
marks do not establish silence.

[Replay and row audit](../../experiments/README.md#shared-drift).
Codex wrote the analysis and independently rebuilt all 81 pairs from decimal times by reverse traversal and reproduced the losses via geometric means and ratios.
This checks calculation on reused observations. Localize all three callers and sample each return once.
