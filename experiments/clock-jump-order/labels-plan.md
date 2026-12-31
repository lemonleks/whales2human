# T-5119 · Can one wrong clock segment label reverse order?

30 December 2026 · @eugeneasib with Codex · exploratory extension

The [previous calculation](https://github.com/eugeneasib/whales2human/blob/70d39281f5122a50be3071c1cc74a4284b0dfc28/discoveries/clock-jump-order.md#when-the-reset-falls-between-microphones) assumed correct segment membership and no step between movement and receiver zero. I have seen those grids and the earlier reset counterexample. Here movement can cross the same step as the acoustic marks, or cross it alone. I expect an incorrect reference label to matter because all four comparisons use it. A rival is that widening all three nonreference channels already suffices. Another is that allowing one wrong label loses all the advantages of using labels. No new scores yet.

Use the [same synthetic geometry and source credits](README.md#inputs-and-credit), [prior plan](crossing-plan.md) and [timing question](../../theories/current/shared-rhythm.md). No observations, dates, encounters, caller, recipient, behavior prediction, absence claim or biological test. At the point when all five stamps and reported labels are available, classify physical movement relative to sound arrival at receiver zero. All marks are present. No independent sequence counter. Any empirical transfer requires joint clock bounds and a verified limit on label errors.

## Stamps and labels

Times below are in samples at f = 9766 Hz. Four receivers at x = 0,25,75,100 m. A direct path from +R on the known axis gives times t_i = −f x_i /1500 relative to receiver zero. Movement occurs at time d. Alignment was H seconds before receiver zero. For one persistent signed step a at time c, z(t) = 1 for t ≥ c and 0 otherwise. In the control z = 0 everywhere and a = 0. For relative rate b in samples per second use

    y(t,b) = s + t + b (H + t/f) + a (z(t) − z(0)).

Here s is the phase at zero after subtracting its recorded integer. Record m_i = floor(y(t_i,b_i) + 1/2) with b_i = (0,r,−r,r) and v = y(d,u) without rounding. The five absolute binary labels in order are those of receivers 0,25,75,100 and movement. For every case report them unchanged and with each of the five individual bits flipped separately. Never corrupt the timestamps themselves. A reference bit flip changes all four relative comparisons.

Cross the following factors once within each split. Use both signs of r and u independently, each of magnitude rho. Each split has one no-step control and all combinations of the three cuts with the four nonzero signed amplitudes.

- Primary R = 1250 m, H = 24 s, rho = 1/1024, s = i/16 for i = −8 through 7. Cuts at −f/30 and ±2/256. Steps ±{1/2,3/2}. Gaps 0 and ±{1,2,16,192,512}/256.
- Sensitivity R = 2375 m, H = 40 s, rho = 1/2048, s = (2i+1)/32 for i = −8 through 7. Cuts at −f/30 and ±3/256. Steps ±{1/4,5/4}. Gaps 0 and ±{1,3,32,160,768}/256.

A crossing means z(d) differs from z(0). Include exact cut ties using the rule above. The old acoustic cut between 75 m and 25 m supplies a control with a step and no movement crossing. All thresholds are proposed stress levels. These are dependent artificial cases. Run primary then sensitivity without fitting. No exclusions, including when there is no feasible interpretation.

## Rules

Only the marks, movement reading, reported labels, design drift limits, age and bound J = |a| are available to the estimator. Do not supply the true cut, crossing flag, sign of a, corrupted index, gap, phase or rate signs. Use e = 1/256 and h = e + rho (H + e/9765.625). Start with W = (480,486,498,504)/960 plus ceil(960 rho (H + x_i/1500))/960 on nonreference channels. For hypothesized labels l use widths W_i + J |l_i − l_0|. An all-channel rule instead adds J to all three nonreference widths. Intersect [m_i − t_i − width_i, m_i − t_i + width_i) to obtain the possible phase interval [L,U). The reference width stays 1/2.

1. Labelled T5 trusts the reported labels. Use h and withhold whenever the reported movement and reference labels differ, since the original test required a shared segment.
2. Unlabelled acoustic T5 uses all-channel widths, with the same movement restriction.
3. Trust the reported labels and allow a movement crossing with pad h + J |l_m − l_0|.
4. Ignore labels and use all-channel widths and pad h + J.
5. T6. Try the reported vector and each of its five single-bit repairs. Recompute all differences to the hypothesized reference. Apply rule 3 inside each hypothesis. Retain every nonempty acoustic interval, with its own movement pad. Impose no additional order restriction on hypothetical labels. This intentionally allows some impossible assignments.

An interval votes earlier if v + pad < L, later if v − pad > U, otherwise withhold. Issue a direction only if at least one hypothesis survives and all surviving votes give that direction. Never drop a withholding vote. Withhold on missing stamps or required bounds and on contact. An absent reliable label-error limit precludes rule 5.

## Scores and checks

One case includes all factors and one reported vector. Count N, decisions, refusals, errors (including any decision at d = 0), protected calls with |d| ≤ e, and whether the true phase is absent from every retained acoustic interval, even if a separate movement restriction withholds. Also count empty acoustic sets. Compare errors per case and per call, broken down by flipped label and actual crossing. Show the largest gap with a wrong sign and the effect of removing the reference-flip group. No independent-trial error bars. One wrong sign defeats safety. Rule 5 fails if it loses the phase, makes a wrong or protected call, contradicts or drops a rule 4 decision, or never decides. Test for a strict gain over rule 4 separately. Verify clean-label controls, rounding, cut ties and exact contact. Any revision needs another plan and unused grid.

As a separate constructed collision outside the counts, set s = 0, H = 24, r = u = 1/1024, R = 1250, c = 2/256 and J = 2. Compare d = ±3/4 with the same step a = −(3/2)(1 + u/f) and five reported zeros. Check which label can differ and whether the two worlds have identical observations. This deliberately selected pair tests identifiability.

From the root use Python 3.11+ with its standard library and assertions enabled. Run `python3 -I -B experiments/clock-jump-order/labels.py` and `python3 -I -B experiments/clock-jump-order/labels_check.py` for rational and separate integer calculations.
