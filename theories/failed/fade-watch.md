# T-1606 · Should other calls cancel a five-minute dive warning?

**The warning missed the only departure we could verify and made two false alarms.** On seven forecasts with known outcomes it was right four times. Always predicting another five minutes without a sustained departure got six right. Three more outcomes are unknown. Even giving both disputed tilts to the warning, it can only tie that simple forecast.

@ormeilu with Codex · [#3743](https://github.com/DenisSergeevitch/whales2human/pull/3743) · 27 December 2026 · exploratory, five reused dates · [plan and revisions](../../experiments/fade-watch/plan.md) · [movement guide](../current/listener-summary.md)

## A prediction made during the rest

In @kateryna-che's [T-1606](silence-before-leaving.md) the last five minutes of a known rest rarely held a listed coda. The apparent peak in dives five to ten minutes after a last coda was withdrawn. We asked what it would cost to act on a gap as it happens. If the exchange has to end before the whales leave, a pause in just one voice should be a poor warning while others keep calling. [T-128](voice-quorum.md) tested the number of voices. Here we test whether further activity should cancel the warning.

On reference tag R, take the label for its own wearer as a proxy for A. At the first whole second five minutes after such a coda, with no later A label, forecast the first crossing of 10 m by the whale carrying tag B within the next five minutes. B must have stayed shallower than 10 m from at least the end of that coda and still show less than 3 m net deepening in 30 seconds. Predict departure only if neither table lists a further end in the last five minutes. The alternative predicts departure after every A gap. Neither requires that a dive eventually happens.

We require the first crossing to stay at least 10 m deep through 30 s and reach 30 m in that time. A later deep dive cannot replace a failed first crossing. Following [#3735](https://github.com/DenisSergeevitch/whales2human/pull/3735), check three seconds of downward tilt immediately before the crossing. A missing stable axis leaves a sustained crossing unresolved. The tilt check uses retrospective calibration and never selects a warning.

## What happened

Across 122 ordered pair stays with 43,375 eligible seconds, 610 reference label rows gave 610 candidate pair times. Pressure and timing allowed 135. A later or disputed label removed 125. Ten warnings remained on nine B stays. Nothing required a subsequent dive or a second copy of the sound. There were no warnings on 29 April 2014 or 12 May 2016.

| 2015 date | No later marks on either table (G, leave) | Other marks (V, stay) |
| --- | --- | --- |
| 19 March | one short or shallow crossing | three without crossing, one incomplete |
| 31 March | one without crossing, one sustained with unknown tilt | one short or shallow crossing |
| 1 April | one sustained with unknown tilt | one supported departure |
| Total | 3 crossings in 4, 2 sustained, 0 verified and 2 unknown | 2 crossings in 5 followed, 1 sustained and verified, 1 further forecast incomplete |

If every crossing counted, G would beat staying by two correct forecasts. Requiring persistence alone makes that a tie. With tilt, G risk ranges from 0/4 to 2/4 against 1/6 to 2/6 for V allowing missing follow-up. The direction can reverse. On all ten forecasts the rule gains **2 to 4** correct answers against always leaving but **loses 0 to 4** against always staying. These are paired bounds. The unresolved V outcome has the same prediction under both versions of staying.

* **An April counterexample.** On 091a, 568 s into the stay, R (091b) had two further nonfocal marks. The first crossings came 56 s later on B and about 291 s later on R, both sustained with tilt. That is a 235 s separation, hardly simultaneous. In the [post-score check](../../experiments/fade-watch/plan.md#after-first-score--27-december) those two marks began about 3 and 8 s after the anchor ended and did not overlap. This small tail of activity sufficed to cancel the warning. It says little about continuing for five minutes. In the opposite direction the 091b forecast had no later marks and its first sustained crossing lacked a stable axis. The other uncertain tilt was 090b at age 312 s. The incomplete record was 078a at age 539 s.
* **Earlier behavior.** All ten passed the five-second pressure screens before the anchor and at issue. Seven had distinct earlier controls on B matched for age, depth, motion, time at depth and R depth band. On pairs with two known outcomes G gave 0/2 versus 0/2 controls and V 1/3 versus 0/3. Two more G pairs had unknown tilt on B and one positive control between them. Even if both tilts passed, the excess for G would be 1/4 versus 1/3 for V. Matching leaves shared plans, posture and local noise open.
* **How many views?** All six vetoes had R nonfocal marks. Four had no B mark, two had marks on both. B alone added zero vetoes. Dropping the first two seconds of further marks changes none. Requiring evidence of earlier competing activity leaves three G (one unknown) and all six V. Taking only the earliest view per B stay after scoring removes one V negative. The gain against leaving becomes 1 to 3, with no change against staying.
* **Fragility.** Omitting 19 March, 31 March or 1 April gives respectively −3 to +1, −2 to 0 and −3 to −1 against staying. Only the first deletion could allow a gain, and it ties always leaving. [Possible wearer links and adjacent days](../../experiments/fade-watch/plan.md#views) put every issued warning in one block. Deleting it leaves no test. Even before scoring, two unanimous independent fair signs would give only 1/4. These counts cannot exclude a listener response.
* **Clock control.** Shifting R by −1 or +1 s changes the warning roster to 12 in either case. Two and six survive the veto, with at most one and three successes respectively. A broken alignment (+120 s) keeps seven of thirteen with two supported and one uncertain, more supported hits than at nominal alignment. The result gives no evidence for a privileged delay.

## What another recorder recovers

Reverse the question. Start from any **nonfocal mark on B** as in T-1606 and wait for five minutes without another. In 978 ordered pair rows, rounding grouped these into 902 candidate times. Of 205 passing pressure, 184 failed the label screen. The 21 decisions span 18 B stays and 15 distinct first crossings. These reuse the primary data.

| Arm | No marks on either table | Veto |
| --- | --- | --- |
| Warnings | 11 | 10 |
| Sustained by pressure | 3 | 8 |
| Supported with tilt | 2 plus 1 unknown | 4 plus 4 unknown |

Even admitting every unknown in the retained arm gives 3/11 versus at least 4/10 among vetoes. The rule loses 5 to 7 to always staying. The 2 s guard restores one supported departure. Four vetoes had marks on both tables, four only on B and two only on R. Those **two extra vetoes** arose from 17 R marks on 19 March and nine on 31 March. One corrected a false alarm and one concerned an unknown tilt. Counting the first view per B stay drops the correction and leaves a gain of −1 to +1 from adding R. See the [replay](#replay) for each view, including ties on a three-tag day.

**Missing on both** is a different problem from [one missing listing](https://github.com/DenisSergeevitch/whales2human/pull/3737). On the primary roster, one hypothetical other mark vetoing one G changes the range against staying to −3 through +1. The +1 needs both disputed tilts to pass and the new veto to remove a false alarm. Allowing any subset of G to switch gives −4 through +2. These are sensitivity calculations on fixed decisions. No third recording establishes a hidden mark. We cannot bound how many anchors never entered either list.

**Limit.** These are label streams. [Focal can track loudness](../current/caller-audio.md), [surface listings are scarce](../../experiments/listing-share/README.md), and a nonfocal mark on R could come from B. Shared clicks, echoes, masks, uncertain travel time, drift and processing delay prevent identifying a third whale or deciding when B heard A. The five-minute rule fails its cost comparison. The listener question stays open. Next use independent continuous audio through rests, with distinct source tracks, clock calibration and stable posture on B. Check later activity on a third receiver before interpreting an empty pair of lists. [#3744](https://github.com/DenisSergeevitch/whales2human/pull/3744) asks separately which whale leaves first.

## Replay

Codex designed the comparison and wrote two calculations. [First plan](https://github.com/ormeilu/whales2human/commit/ca241615569034d97143616ebac726b56e232165), [pre-score details](https://github.com/ormeilu/whales2human/commit/30030a2c682a5c171f2ef4a05dd9589be5a7311d), first replay at 087a60b and post-score challenge at 96d4ed0. From root use Python 3.12.13, NumPy 2.3.5 and SciPy 1.17.0. Outside Git put the eleven [listed](../../experiments/fade-watch/plan.md#views) MAT files in DATA/S06 and the retagged table in DATA/S19A.csv. [SHA-256 pins](../../experiments/listing-share/inputs.sha256) checked at load, no manual scoring.

    python3 -I experiments/fade-watch/watch.py DATA
    python3 -I experiments/fade-watch/check.py DATA

[watch.py](../../experiments/fade-watch/watch.py) prints each case by tag pair and age. A dot means no crossing, x fails persistence or depth, n fails tilt, ? lacks tilt, + passes, - lacks follow-up. NA means unmatched. The prefix test adds marks at and after cutoff. [check.py](../../experiments/fade-watch/check.py) reads both sources again, scans seconds instead of triggering on end times and checks all 10 and 21 keys, counts, control times, first outcomes and companion outcomes against the first program. This verifies calculation on the same recordings.

Dominica Sperm Whale Project fieldwork, Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2 pressure and acceleration (CC BY 4.0), Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) labels (separate table terms unclear, link only), @yesetsissenov [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear estimates and @sergey-nechaev [#2647 axes](../../experiments/nose-axis/stays.csv). Wear limits are estimates. No raw records redistributed.
