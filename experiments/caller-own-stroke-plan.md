# Plan: does a whale's own coda forecast its own tail strokes over the next 10 s?

2026-12-23 · owner @aklto · agent Claude Code (Claude Opus 5.5) · branch `caller-own-stroke` · plan committed before any stroke outcome was computed

## Target check and what would pass it

- **Stage 3 (Caller), check "held"** (currently level 1, found only).
- The study passes the check's test only if the verdict printed by the frozen scorer is **HELD** under the rule below, on the held tags listed below.
- **Declared in advance:** the held tags are the six S19A dates from 2015-04-01 onward plus `sw103a` (2016-04-12). [experiments/README.md#which-recordings-count](README.md#which-recordings-count) says these dates "have already been scored" and "cannot provide another unseen test". They have not been used to choose *this* rule or outcome. But by the repository rule a HELD verdict here is a **planned test on reused recordings**, which the maintainer has not counted before (review of #1938). So this plan expects that even a HELD verdict **leaves the bar at level 1**, unless the maintainer decides otherwise. No public collection with caller-attributed codas *and* caller movement on unused recordings exists. Earlier screens: #1950 (`caller-truth-screen`), the 2026-12-22 caller-lane audit, and a web search on 2026-12-23 (the Jacobs et al. Mendeley archive holds only prh files and 2018 array WAVs, no new coda annotations). Buzzes would give unused tags (CETI 2024), but #1939's review ruled that a feeding buzz is biosonar, not a call. So none moves a CALLER check.

## Question

At a moment t inside a calling bout, does an own coda (Focal = 1 in S19A) starting in (t − 5, t] forecast the wearer's own **tail-stroke intensity** over (t + 2, t + 12] better than a rival? The rival knows the wearer's stroke intensity in the previous 20 s, its turning, depth, vertical speed, pitch, roll, own calling history, bout activity and elapsed bout time.

- **Acoustic distinction:** an own coda (C1) vs no own coda in the cue window. The alternative cue, C2, is an own coda with a W02 fast opening (first four ICIs summing to < 0.5 s). The cue is chosen on development dates only (below).
- **Caller = recipient of the forecast:** the tag wearer, as credited by S19A `Focal`. The outcome is the caller's own movement. No listener is involved.
- **Behaviour, horizon:** tail-stroke intensity over the 10 s starting 2 s after t. The 2 s gap keeps the coda's own clicks out of the outcome window: a coda starting by t ends by about t + 1.5 s.
- **Expected direction:** none fixed from the literature. The sign is fixed by the frozen development fit. The held score uses that fitted model, so a held gain requires the same direction.
- **Why this cue (mechanics, before any outcome):** clicks are made by pushing air through the phonic lips. Codas are often made in social, slow-moving phases. A coda may therefore come with a pause in, or a change of, stroking. This is a reason to test. It is not a predicted direction.
- **Strongest competing explanation:** a shared state. Whales call during resting or socialising phases near the surface and swim less in them, so the coda only marks a phase that prior stroking, depth and vertical speed already show. The rival includes those. Second rival: a **mechanical artefact**, where coda clicks or body motion leak into the 10 Hz pitch. It is handled by the 2 s gap and a secondary later window. Third rival: **caller misattribution**. Own codas heard alongside another whale's coda get a sensitivity check.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) retag table `retag.csv` (Assayag et al. 2025, reannotation of DSWP tags), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns used: `Tag`, `TsTo` (seconds from tag on), `Focal`, `nClicks`, `ICI1–4`, `Name`.
- [S06](../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 prh files (`p`, `pitch`, `roll`, `head`, `fs` = 10 Hz). The checksums are those already listed in [caller_own_turn.py](caller_own_turn.py). S19A `TsTo` is taken as seconds since the start of the prh record, the same convention as [caller_own_turn.py](caller_own_turn.py) (T-1938).
- **Development tags (choose cue, fit both models):** sw106a/b (2014-04-16), sw114a/b (2014-04-24), sw119a/b (2014-04-29), sw061b (2015-03-02), sw078a/b/c (2015-03-19), sw085a (2015-03-26), sw090a/b (2015-03-31).
- **Held tags (score once):** sw091a/b (2015-04-01), sw097a (2015-04-07), sw100a/b (2015-04-10), sw103a (2016-04-12), sw115b (2016-04-24), sw133a/b (2016-05-12), sw134a (2016-05-13). The split is the date split of experiments/README.md. Tags of one date stay in one split. The unit of comparison is the **date**.
- **Data already examined:** these same tags and dates gave own coda → 10 s heading change (#1938), W02 later dates, and many listener tests. Pitch on these tags was used in those studies for gating and as rival features. I have not computed any stroke-intensity outcome on any tag for this question. Whales recur across dates (FORK on 078a/085a/090b, for example), so the held dates are not independent animals. A sensitivity drops held tags whose own-coda `Name` appears in development.

## Rules (all constants)

Reused unchanged from [caller_own_turn.py](caller_own_turn.py) (plan [caller-own-turn-plan.md](caller-own-turn-plan.md)):

- prh loading: pitch in degrees, sign flipped so that the fastest 60 s descent has negative mean pitch. Depth is a 5-sample median filter of `p`, shifted 2 samples. Release cutoffs (record ends 30 s before): sw078a 35600 s, sw106a 30655 s, sw106b 32175 s, sw119a 33470 s, sw119b 31620 s.
- Bouts: all S19A codas of the tag (any `Focal`) sorted by `TsTo`. A new bout starts after a gap > 60 s.
- Grid: t runs over multiples of 5 s from the first multiple of 5 after bout start to the last coda of the bout + 60 s. Each t is used once per tag. It qualifies only if at least one coda (any voice) starts in (t − 60, t] (causal coverage).
- Feature definitions: `turn0` = |heading change| between 1 s circular means ending at t − 10 and t; `turn1` = the same for t − 20 → t − 10; `depth` at t; `vspeed` = (depth(t) − depth(t − 5))/5; `pitch` = mean over (t − 2, t]; `absroll` = |circular mean roll| over (t − 2, t]; `rollsd` = circular SD of roll over (t − 10, t]; `activity` = codas (any voice) starting in (t − 60, t]; `ownhist` = own codas starting in (t − 60, t − 5]; `elapsed` = ln(1 + t − bout start).
- Samples for a window (a, b] are indices floor(10a)+1 … floor(10b) (function `sl`).
- C1 = any own coda (Focal = 1) starting in (t − 5, t]; C2 = own coda with ≥ 5 clicks and ICI1+…+ICI4 < 0.5 s in (t − 5, t].
- `disputed` = a C1-window own coda has a non-own coda (Focal = 0) starting within 1 s of it.

New in this plan:

- **Stroke intensity** S(a, b): take the pitch samples in (a, b], fit a straight line by least squares against sample index, and take the RMS of the residuals in degrees. The value used is s(a, b) = ln(0.5 + S(a, b)). The 0.5° floor keeps flat stretches from dominating the log.
- **Outcome** Y = s(t + 2, t + 12).
- **Extra rival features:** `stroke0` = s(t − 10, t), `stroke1` = s(t − 20, t − 10).
- **Required data:** every sample of pitch, roll, heading and depth in (t − 21, t + 12] must be finite and inside the (cut) record. Otherwise the point is skipped (`edge` or `missing`). **No pitch gate.** The |pitch| > 60° abstention of #1938 was needed only for heading outcomes.
- **Models:** linear regression on standardized features with ridge 1e−3 (intercept unpenalised), exactly `fit`/`pred` of caller_own_turn.py. Rival = 12 features (`turn0, turn1, depth, vspeed, pitch, absroll, rollsd, activity, ownhist, elapsed, stroke0, stroke1`). Cue model = rival + cue (0/1).
- **Cue choice (development only):** leave one development date out. For each held-out development date with ≥ 5 cue-positive points, gain = MSE(rival) − MSE(cue model). The cue is the one of C1 or C2 with the higher equal-date mean gain. If neither is positive, use C1. Both models are then refit on all development points and frozen. `FROZEN_CUE` is committed before the first held run.
- **Held score:** for each held date with ≥ 5 cue-positive points (a "scored date"), gain = MSE(rival) − MSE(cue model) of the frozen models. G = equal-date mean gain.
- **Rotation null:** 999 draws, seed 20261223. Within each held tag, own-coda times (with their fast-opening flags) are rotated together by one uniform offset over that tag's covered time (bouts + 60 s, concatenated, offset in [60, L − 60] s), exactly as `rotate` in caller_own_turn.py. Cue, `ownhist` and `activity` are recomputed. The frozen models are rescored. p = (1 + #{null ≥ G})/(1 + 999).
- **Future placebo:** an own coda (C1 or C2 to match the frozen cue) starting in (t + 15, t + 20], after the outcome window ends. Its own rival + placebo model is fitted on development and scored on held dates.
- **Verdict:**
  - INCONCLUSIVE if fewer than 3 scored dates.
  - **HELD** if G > 0, positive on ≥ ceil(2/3 × scored dates), rotation p ≤ 0.05 and placebo gain < G/2.
  - NOT HELD if G ≤ 0 or p > 0.20.
  - Otherwise INCONCLUSIVE.
- **Sensitivities (cannot change the verdict):** drop each scored date; one tag per date (the tag with most points); drop held tags whose own-coda `Name` appears in development; drop cue points flagged `disputed`; secondary outcome window (t + 5, t + 15] with the frozen cue refit on development. Descriptive mean Y by cue per date.

## What would make the prediction fail

G ≤ 0 or rotation p > 0.20 (NOT HELD), or a placebo as large as half the gain. Fewer than 3 scored dates gives no verdict.

## Commands (expected outputs filled in after running)

```sh
D="$HOME/whales-data"
python3 -I experiments/caller_own_stroke.py --retag "$D/S01/retag.csv" --tags "$D/S06" --dev
python3 -I experiments/caller_own_stroke.py --retag "$D/S01/retag.csv" --tags "$D/S06" --held
```

## Related work (open PRs and merged tracks checked 2026-12-23)

- #1938 (merged, [caller-own-turn](../theories/current/caller-own-turn.md)): own coda → own 10 s heading change on the same split, INCONCLUSIVE. This plan reuses its grid and features. The outcome differs: stroking, not heading, with no pitch gate.
- #1939 (merged, [next-buzz](../theories/current/next-buzz.md)): buzz cue on CETI 2024; its review ruled that a buzz is not a call.
- Open #567 (T-567, faster three-click tempo vs banking-and-turning forecasts, S06 tags): heading/roll outcomes from a tempo cue, not stroke intensity after an own coda.
- Open #1714 (T-429 screen of post-coda turns for motion already in progress): a listener-turn screen.
- Open #1925 (speed comparisons on distinct calls): file-wide click-speed rankings, not body motion.
- Open #1931 (tagged companions change course and speed in the same hour): companion pairs, not the caller's own strokes.
- Open #194 (another whale's buzz → partner strokes): listener side, buzz cue.
- Merged [T-426 stroke-pause](../theories/current/stroke-pause.md) and [acceleration-lull](../theories/failed/acceleration-lull.md): another whale's coda → listener stroke timing. Mine is the caller's own coda → caller's own strokes.
