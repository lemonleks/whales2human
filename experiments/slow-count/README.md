# T-5189 · How many recordings have slow clicks from two directions?

**42 of 615 recordings with slow clicks (6.8%)**, across 35 dates. The 13.2% in [T-2038](../../discoveries/slow-click-listeners.md) is correct **per bout**. Its 97 positive bouts include 47 whose only qualifying partners started earlier. This comparison measures co-occurrence. It cannot establish whether another whale replied.

31 December 2026 · @Graff23 with OpenAI Codex · [#5189](https://github.com/DenisSergeevitch/whales2human/pull/5189) · [Plan](plan.md) in [6fff596](https://github.com/Graff23/whales2human/commit/6fff596aaa8807ac1ceb74da6062b905c901a721), public before recounting. Exploratory correction on spent recordings, no new test of whales. [Slow-click guide](../../theories/current/slow-click-summary.md).

## Where the extra votes come from

A bout is a series of at least five slow clicks. For each bout the [published program](../slow-listeners/slow.py) asks whether another listed bout in the file came from over 15° away. A pair gives **two** positive votes. In 30 files two bouts voted yes, in 11 files three did and in one file four did. That gives 97 votes in 42 files. The other 573 occupied files gave none. The 5,734 files without listed bouts can still serve as nearby comparisons.

| Deployment and listed dates | Listed files | Files with a pair / occupied | Positive bouts / bouts | Positive bout–neighbor pairs / pairs |
| --- | ---: | ---: | ---: | ---: |
| AMAR511, 9 Jan 2022 – 9 Feb 2023 | 3,654 | 23/361 | 53/439 | 162/1,334 |
| AMAR370, 9 Apr 2024 – 15 Apr 2025 | 2,695 | 19/254 | 44/298 | 152/857 |
| Both | 6,349 | **42/615** | **97/737** | **314/2,191** |

The file percentage is **6.33 percentage points lower** than the bout percentage (weekly 95% interval for file minus bout −8.06 to −4.60). Leaving out any one of the 63 weeks gives −6.48 to −5.77 points. This is the size of the change in units, with the same observations throughout.

**Order at the recorder.** In 47 positive bouts the other starts are all earlier, in 43 all later, in seven on both sides, with no ties. For example, in [AMAR370.20240612T194124Z](../slow-listeners/2024-bouts.csv), the bout at 238.38 s (41.2°) qualifies because of the one at 191.52 s (−167.1°). The earlier start cannot be a subsequent start in this file. We have no arrival times at the whales. The separate [T-2619](../../theories/current/slow-click-answers.md) timing comparison includes the development season and its own selection. Its 18/56 is unchanged.

## Which comparison survives?

The [original score](../slow-listeners/test.txt) compares each bout with all listed files beginning 15–45 minutes away, earlier or later. Each of the 737 bouts has a neighbor. The same file can serve several times. No pair crosses a deployment or week boundary. Below, the nearby event is at least one listed bout over 15° from the anchor. All intervals are new weekly resamples. Differences are percentage points.

| Weight | Same file | Nearby | Same minus nearby (95%) |
| --- | ---: | ---: | ---: |
| Published, per bout vs pooled bout–neighbor pairs | 13.16% | 14.33% | −1.17 (−5.04 to +2.70) |
| Each bout gets one vote on each side | 13.16% | 13.44% | −0.28 |
| One uniformly chosen bout per occupied file, averaged over choices | 6.83% | 12.91% | −6.08 (−9.48 to −2.88) |
| Same file weighting, only neighbors with equal recorded whale count | 8.15% | 12.90% | −4.75 (−8.54 to −1.25) |

All bouts in each positive file qualified, so the uniform choice happens to give the same 6.83% as the any-pair count. They could differ if only some bouts had a partner. Matching on the recorded count leaves 368 files in 58 weeks, excluding 247 files. This is only a proxy for company.

**Why the lower file rate says nothing by itself about avoidance.** Consider two fixed directions over 15° apart. Each independently produces one bout with probability *p* per file. Among occupied files the fraction with both is *p*²/(2*p* − *p*²) = *p*/(2 − *p*). For a bout chosen across all bouts the other direction appears with probability *p*. It also appears with probability *p* in an independent neighboring file. For small *p*, the occupied-file fraction is about half as large even though neither source affects the other. This illustration was added after the count and fits nothing to the data.

**The original numerical bound survives.** The original program compared the upper limit for the difference with half the observed nearby rate. Recomputing both rates together, same minus 1.5 times nearby is −8.34 points (−13.29 to −3.55) for the published weighting and −12.54 (−17.33 to −7.90) with equal file weights. This bounds these detection statistics under weekly resampling. It does not bound the fraction of whales that answered. Both files could sample one prolonged exchange, or the same favorable listening conditions. The separate average hunting-click and drift scores were not retested.

## Inputs, checks and limits

[University of New Hampshire and JASCO Applied Sciences, AEON (2025), via NOAA NCEI](https://doi.org/10.25921/3xxc-dy12) · [S-AEONL, terms and overlap](../../SOURCES.md#s-aeonl-aeon-slow-clicks) · [@abarsegov's tables](../slow-listeners/). Both scripts check the four 2022 and 2024 recording and bout CSVs against [prior SHA-256 values](../slow-answers/prefix/inputs.sha256). No new sound, source files or individual identifications. The archive names no specific licence in the ledger. Only derived counts and a public example are given here. AMAR700 excluded.

Run at the repository root with Python 3.9 or later, standard library only.

```sh
python3 -I experiments/slow-count/audit.py
python3 -I experiments/slow-count/check_independent.py
```

[Main output and all 206 occupied dates](output.txt) · [Independent count](recount.txt). A separate Codex agent worked from the plan and public sources without the audit program or its results. It enumerated unordered pairs, looked up neighbors by minute and used exact fractions for averaging. Counts and point estimates agree. The audit uses 10,000 Python draws of occupied weeks instead of the original 4,000 NumPy draws, so interval endpoints need not match. The plan was unchanged. After the score we printed the number of positive dates, partially positive files and weeks with matched controls to explain the denominators.

The four-channel array supplies relative bearings. The same angle survives mirroring and rotation. A bearing is no identity. Missed bouts, multiple paths, false detections and movement could change attribution. We did not remeasure masked clicks, drift or propagation. A missing mark cannot prove silence. Weeks may share whales. A response test needs new encounters with two independently located animals, the cue arrival at the second, its activity beforehand, and monitored coverage through the response window.
