# How much evidence for a response in the next marked coda?

31 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory.
This publication plan follows local scoring of **both** checks. The fixed
terminal update came first. Its failure motivated a separate design
question about switches. The power bound applies only to the switch test.

Read the [choice guide](../../theories/current/coda-choice-summary.md),
[caller-label guide](../../theories/current/caller-label-summary.md) and
[timing-error guide](../../theories/current/timing-error-guide.md).
[Third forms](../../theories/failed/third-form.md) and
[switches to five](../../theories/failed/visible-five.md) motivate preserving
the entire focal sequence. [T-3315](../../theories/failed/choice-information.md)
bounds information in a different experiment. Here we retain the exact
local frequencies and consider a specific, stronger planted association.

## Who qualifies?

Work at the first marked click of a focal return Z. Condition on that
return and its later eligibility. X is the immediately preceding row of
any kind and must be nonfocal. Y is the most recent earlier focal onset.
The rival is persistence of the focal rhythm and shared local context.
The role labels, completion times and coverage are retrospective.
No identity, direct path, reception by an animal or causal claim.
These are spent recordings. Neither outcome is a test of silence.

* [Pinned files](inputs.sha256). [S19A](../../SOURCES.md#s19a-retagged-deployment)
  is the original retagged table. Read seconds as decimals and dates day first
  with Hebrew March and May. Use Tag, positive Whale and binary Focal agreeing
  with Whale=1. Exclude sw133b. Stop sw106a at declared end ≤30625 s.
  Split sw091a at 6432 and sw078c at 16346 s, requiring declared end strictly
  before the cut or start at or beyond it. Scope = tag, REC, Bout, clock part.
  Flag each S19A endpoint in [the project pair table](../../tools/coda-pairs.csv)
  using CSV line numbers including the header. Disallow both endpoints
  when both are focal. Keep invalid rows in the ordering.
* Require finite TsTo, nonnegative finite Duration and gaps, 2–41 clicks with
  enough columns, empty gaps zero, zero padding and gap sum within .001 s
  of Duration. Cumulate ICI fields from TsTo. Drop each mark immediately
  following a raw gap ≤.000010 s. Require ≥2 marks and all new gaps ≥.010 s.
  Use the last retained mark as end. Flag marks ≤.0001 s apart across rows
  on the same tag. Group dates transitively through equal IDN except empty
  or 0 on clock- and role-eligible focal rows. Keep each whole group together.
* [S04](../../SOURCES.md#s04-may-recordings), 20 and 23 May 2018, supplies
  a later panel. Correction, 31 December 2026 after scoring. The initial text
  incorrectly associated this panel with the sheets in
  [#5095](https://github.com/DenisSergeevitch/whales2human/pull/5095).
  That study used four other worksheets on 20 May. The 13 filenames and
  hashes below and in the original manifest have always specified this panel.
  sw140b files 11,12,13,14,25 and sw143a 1–7,9 only. First worksheet,
  skip header and rows lacking count. Read count, binary Focal and all
  nonempty times from column five onward. Require increasing times, gaps
  ≥.010 s and count agreement. Each file has its own scope and one pooled
  outside role. Treat the two dates separately. No unit linkage assumed.
* Sort within tag or file by onset then source line. Never skip a failed X
  or Y to find a replacement. Require all three usable in the same scope
  with unique starts on the tag/file. Require 0 < X start − Y end ≤30 s,
  Z start ≥.35 s after X end and ≤8 s from X start. Count each Z at most
  once. A Z can also supply later history. Give the flow and results by date.

## Does the penultimate click carry over?

Use 4–7 corrected clicks on all three. Set q to the final gap divided by the
sum of the last two gaps. Hide only that split. Fix the endpoints,
earlier intervals and pause. Template donors are usable 4–7 click S19A
rows without shared marks or pair links. For S19A exclude the target's
linked date group, for S04 use all S19A. Match count and focal flag.
Take natural logs of the first n−3 gaps and of the last two gaps summed.
Use median q of the closest 25 donors by Euclidean distance on those logs,
ties by original line. Take all if fewer, abstain below five.
Define r as q minus this template. Return features define the scored
outcome only. At Z onset predict r(Z) by 0.5 r(Y) or by adding 0.1 r(X)
to that prediction. Do not clip. Positive gain G is baseline squared
error minus updated squared error. Average within date, then over dates
with equal weight, separately per panel.

Compare to replacing raw q(X) by every eligible q(X) including itself in
the same scope, outside role, X count and Y count. Keep the receiving
template fixed. This averages every within-cell circular shift for an
additive score. Count rows with gain range >1e−12 and any assigned gap
<10 ms. Also compare gain from adding 0.1 r(X) to zero when predicting
r(Z) versus r(Y). A positive lead needs positive post-minus-pre, positive
excess over replacements, ≥20 movable cases across ≥3 dates, positive
gain after each linked-group deletion and a one-sided fair-sign tail ≤.05
over ≥5 non-tied group gains (equal date mean, tie within 1e−12).
Transfer requires positive gain on each May date and positive mean excess.
Report pooled and chronologically disjoint sensitivities. For the latter
take a triple only when all three rows are unused in earlier retained
triples on that tag/file. Retain the original controls. As a post-score
challenge replace 0.1 by any b>0. Compare date-mean coefficients of
`2 b r(X) (r(Z) − 0.5 r(Y)) − b² r(X)²` against their replacement means.
Also split the replacement groups by floor(log base 1.25 of X duration in seconds).

## What could this study detect?

A second, categorical experiment asks if X predicts a particular switch.
Require at least three clicks each and X count 3–7. For counts 3–7 label
a form regular when longest gap ≤1.5 times shortest, uneven otherwise.
Pool 8+ as one long form. Enumerate each X count, either X rhythm, one
of 11 prior forms Y and one destination Z distinct from Y and different
in count from X. This gives 900 directed rules. Keep repeats and copies
as nonsuccesses. No significance claim for searching this family.

Keep the entire focal sequence, times and counts. Within each scope,
outside role, X count and Y form, uniformly reassign the binary X label
holding its count fixed. Under this working model cells are independent.
A cell with N slots, K designated destinations and m labels X contributes
multiplicities C(K,t) C(N−K,m−t) for t hits. It can change the total only
if both margins vary. Count active rules and dates. Convolve across cells.
Give assignments alternative weight 4^T for total hits T. This multiplies
odds by four per favorable exchange. Reject the upper 5% of the null,
randomizing at the boundary. The likelihood ratio is increasing, so this
gives best power for that specified simple alternative. Compare to 80%.
For an upper bound grant a hypothetical binary label each possible m from
1 through N−1 independently per variable cell. A constant label contributes
no information and can always be ignored. Enumerate all margins and rules.
Repeat splitting on wait <2 s and X duration <1 s. Also separately allow
0 < X onset − Y onset ≤30 s with Y ending strictly before Z instead of the
ordinary prior rule. For planning, search increasing numbers of independent
balanced cells (N=2, K=m=1) for 80% power at 5% size. Report both randomized
and whole upper tails. These synthetic laws cannot bound effects on other
outcomes or establish the absence of an animal response.
