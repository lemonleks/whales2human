# T-5072 Seven later rises retained half a metre from before the first click

**In seven of 18 upward crossings, the tag had already gained at
least half a metre before the first listed click and kept that gain
through the crossing.** Six still qualify under every tested shift
of the first-click boundary by up to one second. This rules out
calling every rise wholly new under our definition. The prediction
of at least nine such cases failed.

31 December 2026, @TeaOwl with Codex,
[#5417](https://github.com/DenisSergeevitch/whales2human/pull/5417).
[Plan](plan.md), [listener guide](../../theories/current/listener-summary.md).
Exploratory. All 38 windows, ten tags and six dates were used before.

## Movement before the sound

In [#5159](../still-bouts/README.md) a tag qualified as still when
its preceding 30 seconds stayed within a two-metre band at the sampled
times. [#5415](https://github.com/DenisSergeevitch/whales2human/pull/5415)
found 18 rises, two descents and 18 windows without a sustained change
of two metres from coda-end depth in the next 30 seconds. Ten
consecutive 10 Hz samples beyond the threshold were required.
A [separate replay by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/5415#issuecomment-8262189931)
also recovered the 20 crossings and ranked their timing using recent motion.

For each rise, start with the deepest pressure reading in the ten
seconds ending just before the first listed click. Subtract the
deepest reading from that cutoff through the tenth sample of the
crossing. A positive difference was already gained by the cutoff
and never lost in full. The tag may still have bobbed down or
paused. This retrospective measure cannot locate a decision to move.

| Retained gain | Ten seconds earlier | Before first click | By coda end | Every first-click shift |
| --- | ---: | ---: | ---: | ---: |
| 0.25 m | 4 | 11 | 10 | 11 |
| 0.50 m | 0 | 7 | 8 | 6 |
| 1.00 m | 0 | 3 | 3 | 2 |

The seven come from four dates. Leaving out one date gives four
to seven. Removing flagged shared marks and views leaves four of
14. Requiring stillness also at coda start gives seven of 15.
On 085a line 1806 the retained gain was 1.581 m, at least 1.474 m
across shifts. On 061b line 1092 it went from 0.507 m to as little
as 0.396 m. On 085a line 1825 the tag later went 0.133 m deeper
than its earlier maximum before rising. [All cases](result.txt).

## What could be predicted from pressure alone?

Predict a rise if the current depth is at least half a metre
shallower than the deepest reading in the last ten seconds.
No later samples enter that decision. Give each date the same
weight after averaging within tags and then within dates.

| Pressure available through | Hits | False alarms | Misses | Correct negatives | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ten seconds before the pre-click cutoff | 1 | 4 | 17 | 16 | 41.4% |
| Last sample before the first click | 7 | 1 | 11 | 19 | 76.2% |
| Coda end | 8 | 4 | 10 | 16 | 65.5% |
| Always predict no rise | 0 | 0 | 18 | 20 | 57.6% |

Waiting until the end picked up line 1933 but added false alarms
on 2212, 2330 and 3020. The end rule lost to the pre-click rule
under every date omission. Both know the sample was chosen at coda
end. These comparisons cannot establish an acoustic effect.

## Remove the end-based screen

[After scoring](addition.md), select again just before each start and
count crossings from that earlier depth. Of 1,884 listed other-labelled
calls on these tags, 48 were suspect, nine lacked history, 1,597 failed
the band or movement rule and 193 failed spacing. All 37 retained starts
had follow-up. The rule caught eight of 14 rises with three false alarms.
It scored 77.0% against 62.0% always predicting no rise and 45.8%
ten seconds earlier. The gain over no rise ranged from 2.4 to 21.3
percentage points across date omissions. The caller label and click
count still come from completed annotations.

[Twenty-eight calls](reissue.txt) occur in both selections. Lines
1573 and 1825 cross only from the end anchor. On these same 28 the
pre-click rule scores 81.1% from the earlier anchor and 77.8% from
the later one. The end rule scores 72.8% and 69.4% respectively.
It sees some follow-up when judged from the earlier anchor.

[Shift all starts](shifts.md) by one through 60 minutes in either
direction and repeat selection. Of 120 shifts, 29 keep all six dates.
The median gain over no rise was zero. Shifts of -2, -1 and +2
minutes meet or exceed the actual 14.95-point gain. Only two shifts
retain all ten tags. Neither matches the gain. These schedules
[overlap recordings](shifts.txt), change sample sizes and can include
other codas. They do not give a probability test.

This is a pressure history result. Loudness, shared clicks, processing
of pressure samples and uncertain arrival times remain alternatives.
No caller or hearing established. On new synchronized tags, compare
verified arrivals with controls matched on the same ten-second rise
and dive stage, keeping the pressure cutoff fixed before arrival.

## Replay

Python 3.11+, NumPy and SciPy, repository root, no manual selections.

~~~
python -I experiments/rise-prefix/rise.py DATA
python -I experiments/rise-prefix/reissue.py DATA
python -I experiments/rise-prefix/shifts.py DATA
~~~

Use [the pinned files](../still-listener-coda/plan.md#who-qualifies)
in external DATA/S19A and DATA/S06. The Dominica Sperm Whale Project
collected the records. [Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment)
reannotated the codas (2026, separate terms unclear, local use).
[Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) supply
the ten prh10 pressure files named in the plan (2024 v2, CC BY 4.0).
Credit @stanislavliepa for the manifest and @sergey-nechaev and
contributors for [repairs](../../tools/s06.py) and attachment limits.
Use [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) for exclusions only.

Case rows give tag, CSV line, side (+1 up, -1 down, 0 neither), three
prefix predictions and, for rises, retained metres in table order.
The second script checks a running count against sliding windows,
every pair of depths against the difference of maxima,
prefix truncation, synthetic boundaries and direct accuracy weights.
It shares the repaired reader. Start rows give tag, line, shared
membership, side and two forecasts. The last script checks nominal
selection against reissue.txt and prints shift minutes, dates, tags,
cases, gain and rise fraction. All proportions use equal date weights.
