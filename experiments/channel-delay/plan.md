# Can interchannel delay separate coincident clicks and retain both rhythm orders?

Prospective synthetic engineering test by @eugeneasib with Codex, 2026-12-30.
The earlier [temporal comparison](https://github.com/eugeneasib/whales2human/tree/b39f3fbce71a354c5a65d5f9995e35d6f8331113/experiments/rhythm-mixtures)
and its failed cells are known. Even retrospective group choice among three
clock templates under 16 fourth-omission errors allowed at most 119/400 P5
pairs at displacement -16. This motivates a different intervention on the
four waveforms. The old limit does not apply to a new reader. No old windows
or individual observations will be used. Reuse that version's MIT synthetic
S4955M generator, B4.25, scalar checks and gates. No field calibration.

## Fixed panel

PCG64 seed sequences [key+j,i] as in scenes.py, j=0..5. Check code only on
key 83643101 (8 groups). Freeze before evaluating 83643151 (400 new groups,
half per target level stratum). No tuning or selection. At n=400 one pair
is 0.25 pp, 90% is 360 pairs and the worst-case SE for a single proportion
of independent groups is 2.5 pp. This is a screen for substantial changes.
All variants, channels, families, directions and negatives stay with i.

Use 16 kHz, 4 channels, target span 202 ms, original jitter, rival onset
4 ms later. Move **only** rival pulse four by -16 or 0 samples. Test each
with the original independent uniform [.65,1.35] slopes (natural16, natural0)
and three controlled geometries. Draw sign with stream j=6, positive for
integers(2)=1, then target slope uniformly .65 to .75 for positive or 1.25
to 1.35 for negative. Rival slope is target plus sign times 0, .10 or .60
samples per adjacent channel (equal, near, wide). Hold all other parameters
fixed. Suffix 16 denotes -16. Add wide64 (+64), natural8 (8 ms, zero shift)
and solo (original target only). Eleven regimes, each with the same 30
windows as scenes.windows. Include rival alone or noise alone, target edges,
W2 and P5 orders and reversals, each one-click deletion and middle swaps.
Shuffle all 330 windows per group. No truth, mode, true time, level, delay
or source label goes to any reader.

## Locked alternatives

B is unchanged D3 B4.25 from the linked source. R rescans without nulling.
S rescans after projecting out the estimated rival. Both inherit B's
ambiguous-rival veto, target search, threshold and margin. Only intervene
for a unique positive B rival fit (runner gap >= .75 or no runner).
Use matched rival slots 1,2,3,5, at least three. Predict fourth time h as
2240 plus the nearest-even rounded median of their times minus offsets
0,656,1488,3200. Discard rival peaks. The old fourth detection informs the
fit only and has no separate assignment in the replaced region.

At channel c=0..3, let w=17*pi/40. Correlate x[c,t+c+u] over u=-7..7
with exp(-u^2/24.5-i*(w*u+.012*u^2)) to obtain Z(t,c). Sum
Z(t,c+1)*conj(Z(t,c)) across adjacent channels and those anchor times.
If zero retain B. Otherwise estimate d=clip(1-arg(sum)/w,.65,1.35).
Use steering vectors a(s)[c]=exp(-i*w*(s-1)*(c-1.5)) at s=.70,.85,1,1.15,1.30.
R uses p=a(s). S uses p=a(s)-b*(b^H a(s))/4 with b=a(d).
Skip norms below .25. Maximize Re(p^H Z)/norm(p), divided by the product
of the norm of the real reference pulse and pooled raw RMS over the first
512 samples of all four channels. Replace peaks within h +/-96 inclusive.
Use strict maxima above 2.5 against 20 neighbors either side, round to
10 decimals, exclude new peaks within 20 of a retained outside peak.
B's other peaks stay fixed. No target may reuse an assigned peak.

## What could this study detect?

Primary contrast S minus B for wide16 P5. Require >=5 pp more correct
pairs with lower paired 95% limit above zero, plus positive S minus R
with lower limit above zero for attribution to projection. Compare R with
B as a control. Report recovered and lost pairs separately. Require no
observed increase over B in each regime and family for wrong pairs, each
omission, pooled swaps, background and edges. This count rule cannot
establish population equivalence or exclude rare hazards.

Independently require all 22 cells to pass the previous gates for S.
Count correct pairs over all groups including refusals. Each direction
must match its form and all six pairwise interval signs. Require >=90%
pairs, >=99% correct and >=95% span within 8 samples among issued complete
targets, <=5% groups with just one direction issued, absolute issue-rate
gap <=2 pp. At most 1% wrong pairs, background or edge false labels
(each per 400), 2% for each deletion slot and for swaps (each per 800).
Any failed gate or contrast rejects overall success. Report error and
refusal counts even if other cells improve. A partial label is a refusal.

Use pointwise linear percentile limits, 10,000 paired whole-group draws
stratified by parity, PCG64(83643201), first a (10000,200) integer array
in [0,200) for even indices then another for odd. Share draws across cells.
Other contrasts are descriptive. No familywise claim. A zero bootstrap
range for zero events does not imply zero risk. Inspect the error in
estimated rival slope only after decisions and conditional on intervention.

Run python experiment.py check, then python experiment.py test, then
python experiment.py score from this folder. Verify waveform construction,
match B to the original implementation, and independently decode every
check window and the first four shuffled windows per test group. Stop on
any label, position or missing-slot mismatch. Recount all joint outcomes,
losses, gains and paired intervals by separate scalar code and direct
indexing. Keep measured conclusions specific to this simulated array,
noise, displacement, rival clock, and fixed rule. No claim about whales,
source identity in recordings or all spatial methods.
