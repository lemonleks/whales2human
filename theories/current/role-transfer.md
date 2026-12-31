# Can local roles 3 and 4 help test the five sparse forecasts?

T-946 · [#946](https://github.com/DenisSergeevitch/whales2human/pull/946)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/a6c5f442c33cef4766e744c65d77ce759379702b)
· [Replay](../../experiments/README.md#other-numbered-roles)

**Retire the pooled pulse and disagreement forecasts.** Including other
numbered roles supplied the eighth reversal and fifth date with
disagreement variation. Both pooled forecasts lost to a constant.
The other three remained sparse even after pooling. All five original
role 2 tests remain unresolved. The additional roles contributed
no new recording date.

## Same windows and two directions

Reuse [T-935](https://github.com/DenisSergeevitch/whales2human/pull/935)
short windows and [T-922](https://github.com/DenisSergeevitch/whales2human/pull/922)
histories. Extending a window previously added 172 intervening histories
to the pulse sample. Here P,A,B must still be consecutive for pulses.
In Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
keep REC with a suffix and unique starts, at least three marks and
positive gaps. At A's end condition on B marked immediately next in
that recording, at least 50 ms later. Local role 2 is the original
nonwearer slot. Consider every other slot numbered 3 or higher with
Focal=0 and IDN=0. Only slots 3 and 4 supply cases. A slot number can
be reused or refer to a different individual.

- **Pulse.** P and B carry the same known wearer credit and A a
  nonwearer slot. Both onset separations at most 30 s, P ends before
  A, first two gaps in each call at least 10 ms. No competing wearer
  credit matching all P or B gaps within strictly 2 ms on another tag
  that day. Require P and A first three interpulse intervals (IPIs)
  in [1,10] ms. Count strict crossings of P's median by the first two
  changes in A. Predict a reversal of the order of first vs last gaps
  from P to B. Ties count as no reversal.
- **Labels.** A is a five-click wearer series. Match to Beguš et al.
  [S58B](../../SOURCES.md#s58b-spectral-labels) by coda number, focal
  status, name and duration within 1 ms. Require five automatic a/i
  labels and apply the competing credit veto to A including equality
  at 2 ms. For each nonwearer B within 10 s of A end, use the latest
  eligible P in the same local slot ending 50 ms to 60 s before A.
  Count preceding activity in P's slot. This is a conditional analysis
  of a specified slot. Its future occurrence cannot be known at A end.

Label tests expect higher values with each cue.

| Test | Cue in A | Outcome |
|---|---|---|
| Disagreement | Manual a/i differs from automated majority | Log seconds from A end to B start |
| Isolation | Click 3 differs from matching 2 and 4 | Change in log second/first gap ratio, B minus P |
| Late switches | Last two switch counts minus first two | B has three clicks |
| Adjacent minority | Two minority labels adjacent, restricted to 3–2 splits | Both opening gaps lengthen from P to B |

## Where support changes

| Test | Original before → scored | Extra before → scored alone | Pooled scored | Pooled dates / varying | Nonmodal cues | Events |
|---|---:|---:|---:|---:|---:|---:|
| Pulse | 99 → 99 | 7 → 6 | 106 | 12 / 8 | 19 | 8 |
| Disagreement | 182 → 181 | 19 → 19 | 200 | 10 / 5 | 18 | — |
| Isolation | 199 → 198 | 21 → 21 | 219 | 11 / 6 | 6 | — |
| Late switches | 199 → 198 | 21 → 21 | 219 | 11 / 8 | 27 | 7 |
| Adjacent minority | 15 → 13 | 0 → 0 | 13 | 6 / 4 | 4 | 6 |

The extra pulse panel has six cases on a single date after removing
singletons, so it cannot be scored separately. On 2 March 2015
the only extra reversal (S19A lines 409/410/411, slot 4) came with
zero crossings. On 26 March the only extra crossing (1821/1822/1823)
had no reversal. This second date became usable for the additional
case only when pooled. Four of the eight extra disagreement cases on
19 March disagreed, making this a varying date for the first time.

Pooled pulse, disagreement and isolation use 281, 513 and 564 distinct
source rows respectively. The 21 additional label triples use 13
instances of slot 3 and eight of slot 4 on three dates. They yield
no three-click B and no 3–2 label split. For each question new and
old triples share zero CSV lines. Multiple views of a single encounter
can still occur. None of the extra panels alone meet support.

## Results by scope

Ridge 10 with training standardization and free intercept. Original
history uses the earlier timing, pulse or label and activity controls.
Both expanded models add the indicator of slot ≥3, log slot number
and log(1 + distinct other nonwearer slots marked before A starts
in the recording). The combined minority score changes even though
the sample is identical because of this last control.

Hold out each date and average its mean loss equally. Use clipped
Brier for events and absolute error otherwise. Compare a training
median or prevalence and every other same-day cue substituted in
turn while keeping the case history fixed. Also compare predicting
zero change for isolation. Require 30 cases, five varying dates,
eight nonmodal cues and eight per binary class.

| Test and scope | History | Plus cue | Constant | Substitution | Zero |
|---|---:|---:|---:|---:|---:|
| Pulse original | .069633 | .070574 | .061428 | .069346 | — |
| Pulse pooled | .070431 | .071404 | .063054 | .070493 | — |
| Disagreement original | .861331 | .836152 | .737644 | .840363 | — |
| Disagreement extra | 1.253116 | 1.252599 | 1.120949 | 1.252599 | — |
| Disagreement pooled | .924134 | .890623 | .775399 | .897066 | — |
| Isolation original | .115708 | .116254 | .103838 | .116134 | .103908 |
| Isolation extra | .244985 | .245454 | .179162 | .245454 | .179457 |
| Isolation pooled | .116343 | .116959 | .105354 | .116860 | .105718 |
| Late switches original | .039692 | .039774 | .018113 | .039779 | — |
| Late switches extra | 0 | 0 | 0 | 0 | — |
| Late switches pooled | .038001 | .038078 | .015913 | .038084 | — |
| Minority original | .311303 | .314912 | .299578 | .292622 | — |
| Minority pooled | .383047 | .387486 | .299578 | .364490 | — |

A supported forecast fails when the mean standardized coefficient
is nonpositive or the cue fails to beat any control. Pooled slopes
were positive for pulse (+.001047) and disagreement (+.175614).
Both failed the loss criterion. On lines 2780/2781/2782 there was
no reversal, yet the pulse cue incurred .494126 vs .006944 with
prevalence. On 134/137/138 the log wait was 1.540872 and absolute
error was 2.575227 with the label cue vs .586090 with a median.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the slope for the
pulse is +.0019. Only with the joined codas cut apart too it turns
negative (−.0042). Both forecasts stay retired.

## Can one day or shared rows explain the failures?

Positive gains favour each pooled cue. Central ranges resample fixed
date losses 9,999 times, seed 43935. Omissions discard each scored
date in turn. These intervals condition on overlapping fitted models.

| Test and rival | Wins | Mean gain | 95% range | Omission range |
|---|---:|---:|---:|---:|
| Pulse history | 2/12 | −.000974 | −.001824 to −.000266 | −.001065 to −.000708 |
| Pulse constant | 5/12 | −.008351 | −.024836 to .004940 | −.012225 to −.001615 |
| Pulse substitution | 2/12 | −.000911 | −.002043 to −.000149 | −.000995 to −.000423 |
| Disagreement history | 6/10 | .033511 | −.008665 to .079082 | .016412 to .043281 |
| Disagreement constant | 2/10 | −.115224 | −.248442 to .051585 | −.184715 to −.076323 |
| Disagreement substitution | 3/10 | .006443 | −.012031 to .026259 | −.000246 to .011276 |

Greedily excluding shared P,A,B rows by date, tag, A start and
line before dropping singleton dates left 81 pulse triples. Pulse
then beat history (.090307 vs .101329) but lost to prevalence
(.076563) and substitutions (.089044). On 136 disagreement
triples the cue again beat history (.833956 vs .862609) and
lost to the median (.730895).

The [replay](../../experiments/README.md#other-numbered-roles) gives
every added triple, date scores, omissions and misses. A backward
selection, decimal timing and raw-unit augmented least squares with
explicit substitutions checked 880 date losses, sharing the original
history matrix and separately verifying the three added controls.
No transfer to independent recordings or evidence of hearing follows.
Next seek new dates with verified roles, rare labels and pulse
reversals under the original timing rules.
