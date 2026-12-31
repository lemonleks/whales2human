# Do two incompatible echo delays increase together more often after a Gulf coda?

31 December 2026, @antonakulov with OpenAI Codex, follow-up to T-4386 and T-4404

## Question and scope

On the same 73 [T-4386](../../discoveries/down-after-a-call.md) encounters,
[T-4404](../../theories/current/echo-route.md) could assign enough pieces to one
delay path to carry the mean contrast. Here the distinguishing observation is
a higher fraction of windows containing **two simultaneous increasing fits
that one such path cannot cover together**, both surviving the
[#4755 level-swimming screen](../gulf-level-swim/plan.md).
A single moving source plus unrelated lines, common dive phase, changing
detectability or mistaken reflections could still produce this pattern.
T-4404 allows skipping pieces. This test cannot falsify its mean construction.
Unlike [T-2923](../../theories/failed/gulf-listener-convergence.md) this is
about co-occurrence, without selecting pre-existing tracks or testing convergence.

Exploratory reuse of [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
(BOEM, Cornell and WHOI via NOAA NCEI), @Tenischev's derived tables only.
Known parent results, including the phase comparison, #4755 and T-4404,
were read before this plan. No pair outcome inspected. One spent set, all
encounters in group-turns/new, no training, reserve or independent replication.
The retrospective coda midpoint on the recorder clock is zero. Comparators
are other times, with no silence or absence of codas assumed. Neither caller
nor recipient is assigned. Arrival, onset, identity and depth are unavailable.
There is no claim of listener absence, forecast or progress check.

## Frozen inputs

Base 0bb174534be66b24bffa2de93b9f06458655e689. SHA-256 of raw repository bytes
in both independent offline implementations, also pin this plan in each.

```text
2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58  experiments/group-turns/new/encounters.csv
7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0  experiments/group-turns/new/moments.csv
58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa  experiments/group-turns/new/pieces.csv
3546563e0e06c66ff98c9a58d9aa6fba84fdd5a55991693ec6ebc30bc90cbedb  experiments/gulf-fast-start/deployments.csv
41646383b02a6304400e6c32430181f2b50f558819864053a9b78d38373d9a54  experiments/deep-gulf/positions.csv
ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049  tools/known-faults.csv
```

Require 73 unique encounters without listed holes, known depths and
instrument labels, each with exactly one whole=1 row at 0 and each control
from -2880 through -900 and 900 through 3240 s by 180 s inclusive.
Use clock (Unix seconds UTC), never the file date. Inspect the full closed
[clock-4080, clock+4320] span. Under gulf-s9-is-s7 (known-faults row 89,
[#2700](../repeated-recordings.md)), reject the input if any deployment
containing s9 reaches 2020-04-02 UTC or later. Report S9 count and latest
end date. Stop on integrity or coverage error, without a scientific verdict.

## One comparison per encounter

Adapt [phase_turn.py](../group-turns/phase_turn.py) and
[turn.py](../group-turns/turn.py). For moment m and fitted center t (at),
use **ends** t+30 in (m-900,m] for net phase, and in (m-360,m] for
activity. This keeps the full minute from extending into the future.
Net = (number with way >= 0.3 minus number with way <= -0.3)/(all + 3)
in the longer interval. Activity counts all pieces in the shorter.
Use all fits before geometric screening. Rank controls by the sum of
squared differences from the call in each feature divided by that feature's
population variance over all 73 x 26 controls. Use exact rational distances,
ignore constant features, break ties by earlier signed moment. Take three
distinct closest controls in order. Freeze these matches and scales across
resampling and deletions. This retrospective matching cannot remove phase
differences or future information in the parent detection and selection.

For each moment take pieces with centers in (m+360,m+1080] s. Each describes
a straight fit f(x) = ms + way times (x-t) ms on [t-30,t+30] s. Keep only
way >= 0.3 ms/s. Set H = depth_m minus 10 m (685 m bottom for dep01_s6).
For L=f(t-30), U=f(t+30) abstain on that piece if L-3 <= 0 or
U+3 >= 2000H/1450. Require U-3 > L+3 and
2H ln((U-3)/(L+3)) > 120/(1-2/1450). This is the #4755 bound for level
travel up to 2 m/s at any range with 3 ms endpoint allowances, straight
rays, flat stationary reflector and one correctly tracked return per fit.

Test every unordered pair of retained rows within a window. Intersect
both minutes **and** [m+360,m+1080]. Require length >= 30 s and a signed
difference strictly above 28 ms at **both ends** in the same orientation,
hence throughout the overlap. Compare exact published decimals. The 28 ms
is twice T-4404's 14 ms tolerance. The 3 ms allowance applies only to
the slope screen. No chaining, extrapolation or identity inference.
Score 1 for at least one qualifying pair and 0 otherwise, including no
pieces. A zero describes detection only. Report piece and pair appearances,
including repeats across overlapping windows, and all encounter votes.

## Decision frozen before scoring

D is the equal-encounter mean of call indicator minus mean of its three
control indicators. Group encounters transitively by any shared UTC date
of the full spans across all instruments. Order components by smallest
numeric encounter ID. Draw as many components as observed with replacement
20,000 times using Python random.Random(43864404), one randrange per draw
of a component. Average all sampled encounters including multiplicity.
Use linearly interpolated sorted ranks (20000-1) times 0.025 and 0.975
(zero based) for a descriptive 95% interval conditional on the matches.

Report D deleting each recorder (instrument field in positions.csv across
deployments), each deployment, each site (second underscore field, pooling
moves), and each date component separately. Use unrounded comparisons.

- INCONCLUSIVE if no discordant encounter or any deletion leaves no sample.
- Otherwise FAIL if D <= 0, a failure of the predicted sample direction only.
- PASS if D > 0, the lower interval limit > 0 and all deletion contrasts > 0.
- Otherwise INCONCLUSIVE. No statement about the absence of a listener effect.

## Secondary only

Keep matches and vary one threshold at a time to >20 or >40 ms and >=15
or >=45 s. Also repeat the primary cutoffs with the original phase features
using centers t instead of ends, recomputing scales and matches. As a check
for prior co-occurrence use the primary matches and identical pair rules
translated to centers in (m-1080,m-360] and clipped to that interval.
Report rates and contrasts only. None can change the decision.

Run each of analyze.py and recount.py with python3 -I -B from the repository
root under experiments/dual-echo-dive and compare stdout byte for byte.
Next test requires independent source positions and depth histories during
the overlap, then fresh encounters for a forecast.
