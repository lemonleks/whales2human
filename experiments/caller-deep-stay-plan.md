# Plan: does a deep coda tell how long its caller stays down?

Owner: @aklto. Agent: Claude Code (Opus 5.5). Written and committed
2026-12-23, before any time-to-surface outcome of this study was computed.

## Question and progress check

Stage 3 (Caller), check **held**. The bar currently shows found only.

When a tagged sperm whale makes its **own coda deeper than 100 m**,
does one acoustic property of that coda forecast **how long the whale
stays down**, measured as the log time until it next reaches 10 m or
shallower? It has to add to what the whale's own movement and dive
phase already say. The rule is fitted on the seven development dates
and scored once on the later dates.

**What would pass "held":** all four held-out criteria below are met
(gain > 0, cluster-bootstrap 2.5th percentile > 0, gain > 0 on most
held-out dates, and at least 3 dates and 10 excursions). Anything else
leaves the bar at found.

## Why this cue and outcome

- #1937 (`experiments/caller_dive.py`) scored a binary "still away 20
  minutes later" at every coda below 10 m. The rival's loss was only
  0.074, because the sign of vertical speed separates nearly every
  outcome. So that endpoint could not show any gain. A continuous time
  left from a deep position keeps the variance the binary endpoint
  threw away. Most of a deep dive's remaining length is not fixed by
  whether the whale is rising at that moment.
- Codas made at depth are a distinct, little-tested set. Mechanically,
  a coda's length and tempo depend on how the whale drives its sound
  generator, and at depth that may follow its state in the dive cycle,
  for example while it prepares to rise. #1963 found that 5R1 tempo does
  not change with depth within a dive. That tests depth, not the time
  left. I hold no prior for the direction, so the cue is chosen on
  development data only.

## Data (all reused)

- S19A `retag.csv` (SHA-256 `17b37605…9856`, checked by the scorer) for
  wearer codas (`Focal == 1`), click times (`TsTo` + ICIs) and date.
- S06 prh files for depth and pitch. Each file is verified against
  `experiments/inputs.sha256` or the extra list
  (`~/whales-data/S06/expected.sha256`).
- The same tags and split as #1937 (`experiments/caller_dive.py`, lines
  30–33).
  - **Development (7 dates, 12 tags):** 2014-04-16 (sw106a, sw106b),
    2014-04-24 (sw114b), 2014-04-29 (sw119a, sw119b), 2015-03-02 (sw061b),
    2015-03-19 (sw078a, b, c), 2015-03-26 (sw085a), 2015-03-31 (sw090a, b).
  - **Held out (7 dates, 9 tags):** 2015-04-01 (sw091a, b), 2015-04-07
    (sw097a), 2015-04-10 (sw100a, b), 2016-04-12 (sw103a), 2016-04-24
    (sw115b), 2016-05-12 (sw133a), 2016-05-13 (sw134a).
- Tags of one date are kept in the same split. Tags of one date can
  record the same group, so same-date excursions that overlap in time
  form one bootstrap cluster (the #1937 rule, `clusters()`).

**Already examined:** every one of these dates has been used before
for W02 dive outcomes: the development dates by W02 itself, the
held-out dates by #876 and #1937. Their outcomes for this endpoint (log
time to surface from deep codas) and these cues have not been computed
by me. Before writing this plan I counted wearer codas by depth class
per tag (probe only, no outcome read). Development has about 240 codas
deeper than 100 m and held-out about 165. So this is a **planned test
on reused dates**, not new encounters.

## Method (every rule)

Depth processing, window ends and exclusions are imported unchanged
from `experiments/caller_dive.py` (#1937):

- **Depth.** `p` with values > 2500 set missing, gaps interpolated,
  0.5 s running median (window 2·round(0.25·fs)+1 samples) shifted
  to be causal. Development tags are cut at the `DEV_FLAGS` sample
  (minus 30 s), copied from `dive.py`. A held-out tag's window ends 60 s
  after its last sample deeper than 10 m.
- **Surface.** A sample is near the surface when depth ≤ 10 m. A visit
  to the surface starts at the first sample of a run of at least 5 s
  (round(5·fs) samples) that is all ≤ 10 m.
- **Exclusions.** A wearer coda is dropped if any of its clicks lies
  within 1 ms of a click of another coda on the same tag (`conflicts`).
  It is also dropped if it is double-credited across same-date tags:
  same click count, start within 300 s on the TagOnTime clock, first
  four ICIs within 3 ms (`cross_duplicates`).

**Eligible coda.** It must be a wearer coda with at least 5 clicks, and
depth at its first click must be finite and greater than **100 m**. It
must lie inside the tag's window, with finite depth 6 s and 1 s before
the first click.

**Outcome.** R is the time in seconds from the coda's first click to the
start of the next surface visit. y = ln R. If no visit starts before
the window ends, the coda is **censored and excluded**. It is counted
and listed by split.

**Rival features**, at the first click (t0), as in #1937:

- depth(t0);
- vertical speed vz = (depth(t0−1 s) − depth(t0−6 s)) / 5;
- mean pitch over that 5 s;
- a horizontal-speed proxy h = min(4, |vz|·|cos θ| / max(|sin θ|, sin 20°));
- ln(1 + elapsed s since the last near-surface sample);
- maximum depth since that sample.

These cover prior vertical and horizontal speed, depth and elapsed
time.

**Candidate cues (exactly three):**

- A, fast opening: 1st-to-5th click span < 0.5 s (W02);
- B, ln coda duration: ln(sum of all ICIs);
- C, click count (nClicks).

**Model.** Ridge least squares on standardized columns (λ = 1, intercept
not penalized). Each coda is weighted 1/(number of eligible codas in
its excursion), so each excursion counts once. An excursion is the
interval between surface-visit starts.

**Cue choice (development only).** Leave one development date out. For
each date and cue, fit the rival and rival+cue on the other six dates.
Score the left-out date by the excursion-mean squared error of y, and
take gain = MSE(rival) − MSE(rival+cue). The chosen cue has the largest
mean of the seven date gains. A tie goes to A. The cue is chosen even
if no gain is positive. The final model is fitted on all development
codas, and its coefficients are printed before the held-out outcomes are
read.

**Held-out score (deciding).** Use the frozen development models.

- gain = excursion-mean squared error (rival) − (rival+cue) over
  held-out excursions.
- A 95% interval comes from a 2000-replicate bootstrap (seed 0) over
  clusters of overlapping same-date excursions.
- Count the dates with gain > 0.

**Verdict:**

- **HELD** if gain > 0, the bootstrap 2.5th percentile > 0, gain > 0 on
  more than half of the held-out dates with an eligible excursion, and
  there are ≥ 3 such dates and ≥ 10 excursions.
- **FAILED** if gain ≤ 0.
- **INCONCLUSIVE** otherwise, including when there are too few dates or
  excursions.

**Reported whatever the verdict** (not deciding):

- per-date gains and the gain without 2015-04-01 (the date that carries
  most paired-tag results);
- the cue's sign;
- the rival's own MSE against an intercept-only model, as the ceiling;
- the largest single-coda costs and gains;
- a codas-not-ascending subset (vz ≥ −0.5 m/s).

## Strongest rival and what the test cannot exclude

The main rival is dive phase and movement. A whale that is already
rising, or has been down long, will surface soon whatever it says. This
is in the rival model. Caller identity and date-level habits (dive
style per whale) are not modelled. The leave-date-out design means a
cue that only tracks the individual would fail to transfer, but a
whale tagged on both a development and a held-out date (FORK on
078a/085a/090b) links the splits. Annotation coverage cannot bias the
outcome, because the outcome is from depth, not from codas. It can
decide which deep codas exist. Even a pass would show that the sound
carries information about the caller's own stay, not that any listener
uses it.

## Closest work

- #1937 / `caller-dive-coda-rate`: fast opening, every coda below 10 m,
  binary 20 min, FAILED with a near-zero ceiling. Same dates and split.
  Here the unit is deep codas only, the outcome is continuous, and
  there are three candidate cues.
- #1973 (draft, @SeiOkami): opening tempo on a conditional return-time
  model of the 45 W02 excursions (first coda each). Same dates. Here the
  unit is every deep coda, not the first coda of each excursion, and the
  cue set is wider.
- #1917: the previous dive against opening clicks for a long stay.
- #1928: whether the dive phase is known at coda onset.
- #1963: 5R1 tempo is flat with depth.
- #1176 / #1939: buzz-based caller rules. The log calls these related
  to Stage 3, not tests of it.

Shared encounters with all of these are the S19A dates above. The
observation that separates the explanations is a cue gain on held-out
excursions beyond the movement rival.

## Dated notes before held-out scoring (2026-12-23)

The scorer is `experiments/caller_deep_stay.py`. The development run
(`--dev`, which reads no held-out outcome) printed the following.

- **2014-04-29 drops out.** All 14 deep wearer codas on sw119a/sw119b
  are double-credited across the two tags. #1937's rule drops both
  copies, so 6 development dates remain. I kept the imported rule
  unchanged. The development set has 214 codas in 24 excursions. The
  held-out set has 128 codas: the funnel prints 407 eligible and 65
  excluded (conflict or double credit), and none were censored.
- **Leave-one-date-out gains** (6 dates):

  | Cue | Mean gain | Dates positive |
  | --- | ---: | ---: |
  | fast | +0.00123 | 3/6 |
  | log_dur | +0.01171 | 4/6 |
  | nclicks | +0.00566 | 5/6 |

- **Chosen cue: B, ln coda duration.** Frozen standardized
  coefficients:
  - rival: intercept +7.194, depth +0.224, vz +0.377, pitch −0.258,
    hspeed −0.089, log_elapsed −0.500, maxdepth −0.103;
  - rival+cue: the same columns, then log_dur −0.171.

  A longer deep coda forecasts a shorter stay.
