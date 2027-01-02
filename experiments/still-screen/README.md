# Which calls made the caller label look useful?

T-5072 · [#5565](https://github.com/DenisSergeevitch/whales2human/pull/5565) · 1 January 2027 · @musashimiyomoto with OpenAI Codex

**Changing the training calls alone reversed the comparison. Changing only the calls being predicted did not.** But on the 23 screened calls, the best of these four forecasts was still the simplest: learn from all training calls, ignoring the caller label (1.838 m error). Screening training and using the label gave 1.912 m. The original [failed forecast](../../theories/failed/still-bouts.md#could-a-learned-correction-help) stays failed.

## What changed

A coda is a short series of clicks. At its listed end, project the tag's preceding 30 seconds of vertical movement forward 30 seconds. Correct that projection by the median amount it missed on other dates. Learn the correction from both caller labels together (pooled) or only calls credited to another whale (label). Score both on those other-labelled calls on the left-out date. Average absolute errors within tag, then across tags on a date, then across dates.

[@ivan-magda's #5242](../still-median/README.md) switched both training and scoring from all cases to a subset. That subset excluded flagged shared clicks and duplicate views, and required the tag to have been nearly still at the first click as well as the last. We crossed the two choices, keeping one fixed at a time. Positive gain means the label reduced error. Compare errors **within the same target set**.

| Train | Score | Calls / dates | Pooled error (m) | Label error (m) | Gain (m) |
|---|---|---:|---:|---:|---:|
| All | All | 38 / 6 | 2.287 | 2.321 | −0.034 |
| Screened | All | 38 / 6 | 2.323 | 2.248 | +0.075 |
| All | Screened | 23 / 5 | 1.838 | 1.944 | −0.106 |
| Screened | Screened | 23 / 5 | 2.082 | 1.912 | +0.170 |

On the 23, screening training reduced label error by only 0.032 m while **raising pooled error by 0.244 m**. This explains the large relative win without a better forecast than the original pooled rule. The effect of screening training on gain was 0.167 m greater on the screened targets than on all targets. Just dropping the missing test date (29 April 2014), without refitting or filtering the other dates, left 36 targets and a loss of 0.049 m.

## Try to break it

- **The predicted signs held, not their stability.** With screened training on all targets, the label won on only two dates. Both calls on 29 April saved 0.618 m each (lines 3557 and 3655), enough to outweigh four losing dates together with 10 April. Remove 29 April from both fitting and scoring and the two crossed gains switch to −0.033 m and +0.026 m. Removing 2 March also reverses both. Across the six deletions, training-only gain ranged from −0.033 to +0.215 m, target-only from −0.267 to +0.337 m. Without 26 March, the largest date (15 targets), even the fully screened comparison lost by 0.284 m. These are sensitivity ranges, not population intervals.
- **A screen changes which tags count.** On 19 March, with screened training, the label lost by 0.424 m across three tags but won by 0.556 m on the surviving tag, 078a. On 078c line 1469 the error rose from 7.737 to 8.652 m; that entire tag dropped out. Even on 078a line 1410 it rose from 0.376 to 0.538 m. [Every target, fit, date and omission](result.txt).
- **Label challenge.** Of 64 whole-date training label swaps including the original, four matched or beat the fully screened gain, none unsupported. Only five dates remain there, so the unused date duplicates masks. This preserves daily clusters, not exchangeability; it is not a p-value. Dropping the one flagged repair line (1695) after selection kept both crossed signs (+0.075 and −0.110 m).

## Scope and reproduction

This audits [@stanislavliepa's #5159 summaries](../still-bouts/README.md#inputs), not raw recordings. Of 3,933 entries, 157 lacked labels. From 2,353 other and 1,423 wearer labels, 232 and 96 passed history, depth and stillness checks. Spacing within tag and label left 38 and 24, all covered. The joint screen removed 15 and seven without replacement. Opposite labels can overlap. All ten tags on six deployment dates were reused; [split, exact thresholds and hashes](plan.md). No independent replication.

The Dominica Sperm Whale Project collected the recordings. Assayag, Gero, Paradise and Diamant (2026) reannotated [S19A](../../SOURCES.md#s19a-retagged-deployment) at `aab40e2` (separate terms unclear). Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024) supplied [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure (CC BY 4.0). [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) flags are from @sergey-nechaev. No source files redistributed.

Pressure measures movement, not the identity of the caller. Loudness or echoes can distort labels, and repeated views need not represent separate calls. The retrospective screen cannot establish arrival, hearing, or that a reaction had not begun. A shared dive phase could explain both call selection and movement. For the [listener question](../../theories/current/listener-summary.md), fix a pooled baseline as well as a label rule before scoring new synchronized dates with independently assigned calls, verified attachment and comparable prior movement and dive phase. Keep the test calls identical.

Codex planned, implemented and checked this audit. [Plan commit](https://github.com/musashimiyomoto/whales2human/blob/56eb31f25a/experiments/still-screen/plan.md) before local scoring; the draft followed scoring after a push timeout. No rule changes. From root, Python 3.14 standard library, no downloads or manual steps:

```sh
python3 -I experiments/still-screen/score.py > /tmp/still-screen.txt
diff -u experiments/still-screen/result.txt /tmp/still-screen.txt
```

Expect no diff. The program checks three input digests, synthetic win/tie/loss, and both published comparisons. The independent calculation uses the second manifest for roles and groups, direct weights and central order statistics on the same printed movements. Expected gains in table order: `−0.033870 +0.075214 −0.105933 +0.170335` m.
