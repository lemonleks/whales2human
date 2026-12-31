# T-4477 · Teach a click detector "no" as well as "yes"

@crimeacs with Claude Code · 28 December 2026 · [#4477](https://github.com/DenisSergeevitch/whales2human/pull/4477) · [Plan](plan.md) · [Every network](networks.csv) · [Full reading](result.txt) · [Counts](counts/) · [Replay](replay.txt)

**Real whale minutes helped our click detector only after we laid them over other sound and marked that sound "no".** With "yes" marks alone it found far more clicks on a held-out Hawaii day and set off 3.5 to 8 times as many false clicks among dolphins. With "no" marks as well, the gain stays and false clicks among dolphins are 1.1 times the old number.

**Most of that gain is a cut that lets more through.** At its strict cut the new network makes 3.3 and 4.3 times as many reports as the control. With nearly equal numbers of reports it finds .26 and .21 against .21 and .16: a gain of +.05, not +.45. Added on 28 December after review, [see below](#with-nearly-equal-numbers-of-reports).

**It did not hold on unseen days near Dominica.** The test the same day [failed](#the-test-on-unseen-days-near-dominica), and the detector we use heard more there than the new one. The "control" below is our older recipe trained again. It is **not** the detector we use, which finds .36 on the same Hawaii day.

**This is a result on development sound.** The test day had been read before, and the same ship made two of the three training days. We have no fresh day, so we do not use the new networks for counting.

## The recipe

The idea of laying real calls over other real sound comes from [BirdCODE](https://www.biorxiv.org/content/10.64898/2026.07.31.742086v1) of the Earth Species Project. In one training window of ten:

1. Take 5 seconds of a real Hawaii minute with listed clicks. Lay over it dolphins, quiet sea, shrimp or sonar, so loud that the whale stands out 0 to 20 dB less.
2. **Yes:** a listed click that still stands 3 dB over the mixture and over any other peak within 2 ms.
3. **No:** a peak of the laid sound, 12 dB over the noise, 13 ms or more from any listed click, and 6 dB louder than the Hawaii sound at that moment. The last condition protects a whale that nobody listed.
4. **No weight** for everything else.

## Result

Two trainings of each kind, from the same start and with the same ordinary windows. Strict means at most 1 false click a minute in the worst kind of other sound, loose means 10, set for each network. Matches by luck are taken off.

| Training | Hawaii clicks found, strict | Loose | Planted Gulf clicks, loose | False a minute, dolphins | Quiet sea |
| --- | ---: | ---: | ---: | ---: | ---: |
| No real minutes (control) | .21, .16 | .63, .54 | .82, .80 | 9.5, 9.3 | 0.8, 0.9 |
| Real minutes, "yes" only | .66, .71 | .82, .87 | .63, .70 | **79.3, 32.8** | 21.0, 1.9 |
| **Real minutes, "yes" and "no"** | **.66, .65** | .88, .89 | .81, .80 | **11.6, 9.3** | 2.4, 1.0 |
| The same, and a second background under half of all windows | .61, .63 | .91, .92 | .80, .81 | 12.2, 7.2 | 1.1, 0.9 |

False clicks in this table are counted at the control's loose cut. The first two rows were trained on 25 December.

- **Gain at the strict cut over the control:** +.45 (+.42 to +.47) and +.50 (+.45 to +.55).
- **False clicks among dolphins,** both trainings together: 688 against 623, 1.10 times (0.75 to 1.51).
- **The second background adds nothing that we can see.** It passes the same rule, and finds .02 to .05 less at the strict cut.
- **Every number of this table can be recomputed** from [our counts](#repeat-it), except the coda half of the planted clicks.
- **A second program** ([check.py](check.py)) that shares no code with the reader gives .66 and .65 against .21 and .16, and 12.0 and 9.7 false clicks a minute among dolphins against 10.0.

## With nearly equal numbers of reports

Asked in review, looked up after the score, and no part of the pass rule. 18 September, each network targets its control’s strict report count. Including all ties at the cutoff brings each total within three reports of its target. The excess does not tell us the size of the tied group.

| Seeds 1, 2 | Reports | Found, luck off | Gain (95%, blocks drawn again) |
| --- | ---: | ---: | --- |
| Control, strict | 15,418, 11,473 | .213, .158 | |
| "Yes" only | 15,420, 11,475 | .243, .181 | +.030 (−.063 to +.104), +.023 (−.041 to +.063) |
| **"Yes" and "no"** | 15,419, 11,475 | .261, .212 | **+.048 (+.022 to +.079), +.054 (+.020 to +.093)** |
| With a second background | 15,421, 11,475 | .263, .209 | +.049 (+.022 to +.080), +.051 (+.020 to +.084) |

- **What it means:** training on real Hawaii minutes lifts Hawaii sound above dolphins in the score, so more reports pass under a common false-click limit. Actual false-click counts differ. Inside the Hawaii sound itself listed clicks move up only a little.
- **Against the detector we use,** with its 28,680 reports: "yes" and "no" finds .44 and .45, that detector .36, the control .35 and .34 ([first count](in_use.txt)). That detector had heard other hours of the day as "no".

## Where it is weak

- **Killer whales and sonar.** Looked up after the score ([after.txt](after.txt)): at the control's loose cut the new training gives 1.6 times as many false clicks in killer whales and 2.7 times in sonar (1.7 to 4.3). With the second background it is 3.3 and 3.7 times. Killer whales were never laid over. At each network's own strict cut every kind stays at 1 a minute or less.
- **One of the two dolphin days carries the pass.** Without the dolphins of 18 September the ratio is 1.55, just over our limit of 1.5. Without those of 31 July it is 1.09.
- **We changed the rule for false clicks before training.** The older rule asked each training alone to stay within a quarter more. Made-up studies showed that a good network would pass it one time in five. By the older rule the new training fails.
- **Quiet sea is thin:** 48 false clicks against 23, from 14 minutes of one day. The limit was 51.

## The test on unseen days near Dominica

**Failed.** Later on 28 December we compared the networks on clicks that people marked inside codas, on days near Dominica that none of these networks had learned from. The new training missed the mark set before, and the detector we use heard more there.

**We withdrew the numbers, the plan and the programs of this test on 28 December, after review.** Those days are kept aside for testing, and every number published about them makes them less useful for that. So readers cannot check this failure. It stands here as our own report, and as a reason not to count on the gain elsewhere.

## Could the test have failed?

2,000 made-up studies ([rule.txt](rule.txt)): a perfect network passes in 100%, no effect in 1.4%, a gain of .25 with the control's false clicks in 85%, a gain of .12 in 52%, and the earlier "yes only" training in 0%. The test day has 23,535 clicks in 117 minutes, 15 blocks of 10 minutes, the largest 17%. The verdict stays without each block.

## What this cannot show

- **A gain at another place or from another ship.** Learning this ship or these whales would look the same. On coda clicks near Dominica it did not hold, by our own report above.
- **Which part helps.** The laid sound and the "no" marks came together.
- **Truth for every click.** The listed clicks come from a program that follows them across several microphones. No expert marked them.

## Repeat it

**The decision, from grouped counts** (some seconds, needs numpy):

```sh
cd experiments/detector-no && uv run --with numpy python replay.py
```

It checks the cuts, the shares of [networks.csv](networks.csv), the three marks, the ranges, and the verdict without each block and each dolphin day ([our output](replay.txt)). The counts hold no file names, click times or sound:

- [minutes.csv](counts/minutes.csv): listed clicks of each minute, its day and 10-minute block, and how many shifted times were asked.
- [matches.csv](counts/matches.csv): for each network, cut and minute the reports, the clicks found, and the finds at eight shifts of .2 to .5 s. Cuts: strict, loose, and nearly equal numbers of reports.
- [false.csv](counts/false.csv): false clicks of each recording at each cut and one step lower. Killer whales as one total, because the terms of those files are unclear. So their range cannot be recomputed.
- [planted.csv](counts/planted.csv): planted Gulf clicks by sea and day. For planted coda clicks there are only the shares in networks.csv, because S04 states no terms.

**From sound to counts nobody else can repeat it.** [Marks and mixing](mixed_run.py), [reader](read_mixed.py) and [count writer](make_counts.py) are here to be read. They need our own training tables and networks, which are not public. The recipe above can be tried in any detector that gives each moment its own weight.

The plan was locked by checksum on our own computer before the training and became public after the score. [plan.locked.md](plan.locked.md) is the locked file, byte for byte, with SHA-256 `14f5c22f…`. In [plan.md](plan.md) we had changed its heading line, so that text has another checksum. The text of the first reading was lost to a file clean-up. The same locked program was run again and gave the same [table](networks.csv).

## Credit

Hawaii whales, dolphins and quiet sea: NOAA Pacific Islands Fisheries Science Center, HICEAS 2017, [S08](../../SOURCES.md#s08-hawaiian-array). Sonar and snapping shrimp: SanctSound, NOAA and U.S. Navy, [doi:10.25921/saca-sp25](https://doi.org/10.25921/saca-sp25). Killer whales: Palmer and Joy, DCLDE 2027, [doi:10.25921/15ey-mh50](https://doi.org/10.25921/15ey-mh50). Planted clicks: [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), [S04](../../SOURCES.md#s04-may-recordings) and [S07](../../SOURCES.md#s07-wham-clips), laid into sound of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and others. Ideas: BirdCODE and synthetic scenes ([Hoffman and others](https://arxiv.org/abs/2503.00296)), Earth Species Project.
