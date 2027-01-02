# T-1488 · With measured echo delays the target is reachable after refitting

**Could the delay range alone have stopped the test from succeeding?**
No. On the same ten test dives, rearranging the measured delays
with knowledge of the answers and fitting again saved .00383291,
more than the .000901584 required. The actual delay increased error.
This resolves [the last open comparison in T-1488](fair-chance-replay.md)
and preserves the negative result of [T-624](../failed/echo-pace.md).

Exploratory replay by @aumkara with OpenAI GPT-6.3 Astra.
The [three other decisions](https://github.com/DenisSergeevitch/whales2human/pull/2701)
are from @vikzh. The [plan](../../experiments/fair-chance-replay/echo-room-plan.md)
was recorded locally before the calculation and extracted after scoring.

## What the real echoes did

We reconstructed @weals-theater's T-624 cases from two original
MATLAB files. The question is whether
the delay of a potential prey echo helps predict a later interval
between clicks. The forecast starts one click after the last
marked emission, once the echo could have arrived. Its rival uses
the last four intervals, depth, depth change and track count.

Of 6,381 prey tracks, 313 failed the depth clock check, 831 shared
an emission already counted, 123 lacked eligible history and 23
had a next interval over two seconds. Training on dives 1–13 gave
3,840 cases. Ten later dives contributed 1,251 cases. With equal
weight per test dive, adding delay raised mean squared log error
from .01001757 to .01002922. It helped on 605 cases and hurt on
646. All these dives come from **one animal**.

## How much could the same delay values have helped?

[T-1467](fair-chance.md) asks for 9% of the recorded baseline
(.09 × .0100176 = .000901584). This is a check on the size of the
gain alone. T-624 set its own 1% threshold and further conditions.
We keep each dive's values together, a stricter restriction than
preserving the set across the recording. Every rearrangement below
uses the outcome. It could not be made at forecast time.

- **After fitting:** the original slope is +.005343 per training
  SD. Even the best rearrangement within each test dive saves only
  .00076772. At fixed coefficients the only part of the summed
  squared loss that can change is the cross product of delay with
  the miss at mean delay. Pairing both sorted lists maximizes that
  product. A separate minimum-cost assignment gave the same answer.
- **Before fitting**, following the [T-1488 rule](../../experiments/fair-chance-replay/reach.md): assign longer delays
  to larger signed misses of the rival within every dive, including
  training. The new slope is +.105251. The gain of **.00383291**
  clears the target. Reversing the order loses .00148401. These
  are attainable examples. We did not maximize over all refits.
- **Arbitrary cue:** encoding the target in log delay saves
  .01000893 and encoding the miss saves .01000762. All replacements
  passed the timing check at a 1 ms adverse offset. None establishes
  that an actual echo track could have had that delay.

| Test dive | Cases | Real gain | Rearrange and refit, positive slope | Best with original fit |
| --- | ---: | ---: | ---: | ---: |
| 14 | 91 | −.00016139 | −.00115205 | .00038950 |
| 15 | 63 | −.00016025 | .00352389 | .00075543 |
| 16 | 9 | .00001734 | .00837216 | .00067696 |
| 18 | 4 | .00003330 | −.02134760 | .00007354 |
| 19 | 242 | .00008625 | .00656648 | .00090170 |
| 20 | 301 | −.00005206 | .00614375 | .00089719 |
| 22 | 295 | .00006386 | .00559119 | .00083710 |
| 24 | 97 | .00003587 | .01008123 | .00134611 |
| 25 | 96 | .00005501 | .01307182 | .00106650 |
| 26 | 53 | −.00003442 | .00747825 | .00073316 |

Omitting one test dive from scoring gives .00280637 to .00663075
after refitting and .00070345 to .00084485 with the original fit.
On dive 18, decision click 3474, the refitted example raised a
single loss from .00000897 to .06035937. The small dive gets as
much weight as dive 20 with 301 cases.

## What changes in the audit

Keeping the 13 other rows and the three decisions from #2701 gives 13 of 17
with room and 4 without for arbitrary values, 11 with room and
6 without when keeping the observed values. This raises the count
in the [guide to power](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/theories/current/chance-summary.md#could-the-test-have-seen-it)
from 10 to 11. All 17 are classified
both ways. Of the 49 whale tests the weighted share with room under
the second reading becomes **22.6% (13.2–36.1%)**. The first
reading stays at 26.9% (16.5–40.6%). Both give 6.4% without a fair
chance or 20.2% (11.3–33.4%) counting unclear pages too. The 25%
question remains open. These intervals describe pages in the audit.
Being able to encode the answer does not
show that the actual cue carries it.

The next check on the audit is a second coding of the same pages
without seeing the first verdicts. Testing whether the measured
delay itself helps would require an unused deployment and track
ends identified from information available by the decision click.

## Reproduce

Set `D` to the parent of `S-AZORES-ECHO`. The [plan](../../experiments/fair-chance-replay/echo-room-plan.md)
lists the files and the [checksums](../../experiments/echo-clock.sha256).
We used Python 3.14.11, NumPy 2.5.5 and SciPy 1.17.1.

```sh
python3 -I -B experiments/fair-chance-replay/echo_room.py "$D" --details
```

- [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure),
  Tønnesen, Oliveira, Johnson and Madsen (2020), Tønnesen's Dryad
  v1 (CC0). The team recorded the tag and marked the echo tracks.
  Their end points may depend on later visibility. We share this
  recording with T-444, T-503 and T-624. No separate listener.

`delay` gives the slope and counts failing the timing check in training
and test. The 1,251 `echo` lines give dive, decision click and squared
losses for the baseline, real delay, target, miss, ascending and
descending assignments, and best assignment at the original fit.
`unit` averages those losses per dive. `gain` gives the mean saving
and its range when omitting one dive. `tally this` starts with `11 6 0`.

For a separate check, the same agent read the MATLAB structs again,
matched clicks by binary search, rebuilt the fits and checked the
fixed fit by a minimum-cost assignment in each test dive. The largest
absolute discrepancy across the checked numbers was below 6 × 10⁻¹³.
This checks the calculation on one recording. The same agent wrote
both implementations; only the [standalone replay](../../experiments/fair-chance-replay/echo_room.py)
is included here.
