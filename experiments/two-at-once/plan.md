# Plan: is the shared pace off eastern Canada between two whales, or one whale heard again?

@solucas1 with Claude Code · 1 January 2027 · public before any pace of our own trains was compared

**This is a reanalysis of recordings that are already used.** It is no new observation of whales and passes no check of the progress bar.

## Question

[T-4020](../../discoveries/pace-hours-canada.md) (@cheack): at eight recorders off eastern Canada a train of clicks has a pace like a train heard 0.5 to 3.1 h earlier whose pulse spacing reads differently, +0.23 (0.20 to 0.25). [T-5150](../../discoveries/next-train-pace.md) (@levdikpavel): the earlier pace takes 5.72% off the squared error of a forecast of the later one. Both pages say that no second program has rebuilt the trains from the sound. Both leave one rival open: **the later "different" whale is the same whale heard again, with its spacing misread in one of the two trains.**

- **(a) Recount.** Does a second program that reads the same recordings find the same likeness and the same gain?
- **(b) Rival.** Are two trains that must come from two animals alike in pace: at the same moment, and hours apart?

It says nothing about listening. It decides what a claim of listening has to beat: a pace that different whales share, or only each whale's own habit.

**Expected:** (a) yes, somewhat weaker. (b) unsure.

## Closest results

T-4020 and T-5150: we share all their recordings and copy their measure. @siriusfreak, @crimeacs and @abarsegov recounted T-4020 from its table, not from the sound. Its author tested the rival with spacings 1 ms apart (+0.22) and with classes of difference; @abarsegov found a sorting of the pairs that leaves -0.03 for other whales. Whales heard at once share a pace in the Gulf of Mexico, +0.52 ([pace of the hour](../../discoveries/pace-of-the-hour.md)); off eastern Canada nobody has asked.

**What tells the explanations apart:** the paces of two trains that **overlap in time and do not repeat each other's clicks**. They are two animals, whatever their spacing reads. If pace is only each whale's own habit, they are no more alike than strangers.

| | Shared situation | One whale heard again | Fault of the first program |
| --- | --- | --- | --- |
| Likeness with our own trains (R) | about +0.2 | about +0.2 | near 0 |
| Two animals at once (T1) | clearly above 0 | about 0 | |
| One of them against a later train that reads like the other (T2) | about +0.2 | about 0 | |

A second reading of the spacing alone would not settle it. A click seen from the side shows extra pulses, and an echo off the sea floor can come some milliseconds late. Two methods then agree on the same wrong number. So we draw no verdict from it.

## Recordings

[S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), JASCO Applied Sciences for the Environmental Studies Research Fund, via NOAA NCEI. 64 s at 250,000 samples a second, one hydrophone on the sea floor. We read **every one of the 16,179 files named in T-4020's `clear-trains.csv.gz`**, and 1,000 others drawn with seed 0 from the first file of each 20 minutes on days with sperm whales, only to see what the choice of files misses. [`recordings.csv.gz`](recordings.csv.gz) lists them with size and MD5. The sound is streamed from NOAA's public bucket by a program (it has no robots file), checked against the MD5 and not kept.

Our programs were set up on **station 14**, which is in neither test: 1,900 recordings, 175 with trains. On these, 130 of 195 trains of the first program were found again with a pace within 3%, 160 with one within 8%; most of the others are pieces of a longer train. Where both gave a clear spacing it agreed within 0.15 ms in 19 of 22.

**Seen before this plan:** every number on the two pages; from the table, counts only (2,325 pairs of trains that overlap in one file, in 405 weeks). No pace compared.

## Reading a file ([`reader.py`](reader.py))

1. **Click.** Sound from 3 to 30 kHz (Butterworth of order 4 forwards and backwards), energy in bins of 0.2 ms, mean of 5 bins. A click is 12 dB or more above the median of its second and the largest within 15 ms on both sides. More than 4,000 clicks: no trains.
2. **Chain.** Each two unused clicks 0.30 to 2.2 s and at most 8 dB apart are tried as a start, and followed both ways. The next click is the unused one nearest to one interval later (median of the last three), within 10% of it and 8 dB of the start. Up to three missed clicks are bridged. A link scores -ln(p) - 1, where p is the chance that a click falls so near by accident at the rate of clicks in the 10 s around, and 1 less for each missed click. A side ends where its score was highest. The best chain is taken, then the next among the unused clicks, up to 8 with 14 clicks or more.
3. **A train counts** as in T-4020: 25 clicks or more, pace (median of the intervals below 1.5 times the median) below 1.2 s, median step between neighbouring log intervals below 0.045.
4. **Spacing.** Each click from 1 ms before to 11 ms after its peak. Amplitude spectrum 4 to 24 kHz over its mean in 2 kHz, transformed back, envelope. Mean over the odd and over the even clicks, less a running median over 1.5 ms, over the scatter. **Clear:** the highest peak of the smaller of the two is above 4 and 1.2 times the best one more than 0.2 ms away, between 2.2 and 9.0 ms, and both means peak within 0.1 ms. Odd clicks of one train with even clicks of another pass this in 0.6%.
5. A second spacing from the logarithm of the spectrum from 3 to 30 kHz, no vote.

## Rules ([`rules.py`](rules.py), [`pairs.py`](pairs.py))

**Pace** is in log, less the mean of its deployment. **Likeness** as in T-4020: sum of w·x·y over sum of w·(x²+y²)/2, w = 1/√(pairs of the one × pairs of the other). **Unit:** a week (168 h from 1 January 2015, 00:00 UTC) of a deployment, by the earlier train. Weeks with pairs are drawn 4,000 times, seed 0, 95% interval from the percentiles. A row worth fewer than 15 equal weeks, (Σw)²/Σw², has no vote.

- **Sure train.** In a crowded recording chains come out of clicks that belong together by chance, and their pace follows the crowd. So we move every click of a recording by up to 3 s at random, five times, and note the best score of a chain. A train is sure if its recording has 600 clicks or fewer, it counts, and its score is 1.2 times that or more.
- **Firm train:** a sure train of 35 clicks or more whose score is 2.0 times the best of the shuffled ones or more.
- **At once:** two firm trains of one file share 10 s or more and have 8 clicks or more each in that time. Their spacing need not be clear.
- **Copy:** an echo off the surface, one train split in two, or two whales in step. Take the clicks of the sparser train in the shared time, and the share of them that the other train repeats within 12 ms, at one lag up to 4 s (forwards or backwards) that may drift by up to 6 ms a second. From 0.5 on the pair is a copy and is left out, and from 0.35 on if the two paces are within 3%.
- **R:** clear trains of one deployment, 0.5 to 3.1 h apart, spacings 0.15 ms or more apart; less the same 24 to 72 h apart. **RS:** the same with sure trains only.
- **F:** T-5150's `score.py`, unchanged, on our table of clear trains.
- **T1:** pairs at once that are no copy. Means of deployments over firm trains. **The likeness that our program makes by itself (G5) is taken off**, draw by draw, so that its error counts too. *No* is judged without taking it off. **Control:** each of these trains with every firm train of its deployment 24 to 72 h away at the same clock hour (within 90 minutes). It takes out the season and the hour.
- **T2:** X and Y are a pair of T1 with clear spacings 1.0 ms or more apart. B is a sure, clear train 0.5 to 3.1 h away, earlier or later, within 0.15 ms of X and 1.0 ms or more from Y. Y is scored with B. Control as in T1, with clear trains.

| Row | Yes | No |
| --- | --- | --- |
| R, RS | lower end above 0, and lower end less days above 0 | upper end below +0.08 |
| F | saving of 1% or more, lower end above 0 | saving 0 or less |
| T1, T2 | lower end above +0.05, and lower end less the control above +0.05 | upper end below +0.10 |

Anything else is undecided. Yes is looked at first. T1 and T2 have to pass +0.05 because what our program makes by itself is known only roughly (G5).

**Verdict (a):** *rebuilt from the sound* if R is yes, *and not made by crowded recordings* if RS is yes, *the forecast too* if F is yes, *not rebuilt* if R is no, else *undecided*.

**Verdict (b):**

| T1 | T2 | |
| --- | --- | --- |
| yes | yes | Different whales share a pace, at once and hours apart. The rival is not the whole explanation. |
| yes | undecided or no vote | Shared at once. Open for hours apart. |
| yes | no | Shared at once, not seen hours apart. The rival stays for the hours. |
| no | no, undecided, no vote | Nothing shared by two animals at once. The rival stands. |
| no | yes | Contradiction. Look for a fault first. |
| undecided, no vote | any | Undecided. |

## Gates, before any pace is compared

A row whose gate fails has no vote. Nothing is loosened.

- **G2** Every listed file read, MD5 right.
- **G3** In 500 files of the table (seed 0) we find 70% or more of its trains, half or more of the shorter one shared in time and pace within 8%. Fails: R and F are told without a vote.
- **G4** T2 only. The two halves of a clear train, where each is clear by itself, read within 0.15 ms in 80% or more. Pairs of T1 with clear spacings read within 0.15 ms of each other in 25% or fewer, else the spacing belongs to the place and not to the whale.
- **G5** T1. **Made-up company:** the clicks of two, and of three, recordings of one deployment, each with exactly one train and that a sure one, 10 days or more apart, are laid over each other (time and level above the noise; of two within 15 ms the louder stays) and read again from step 2 with the rules of T1. 12,000 sums of each; those of more than 600 clicks are left out as real ones are. All pairs count, whichever recording their clicks come from. Their likeness must be within 0.03 of the likeness of the same trains read alone, each of the one recording with each of the other. The whole likeness, not only the difference, is taken off T1, the larger of the two.
- **G6** Copies: trains laid over themselves with a lag of 0.03 to 2.7 s, drift up to 4 ms a second, a quarter of the clicks lost: 95% or more called copies. Unrelated trains: 8% or fewer.
- **G7** Power on the real pairs and weeks of T1, 1,000 worlds each, with the error of what is taken off. In worlds without a link, and in worlds with only a slow level that fades in ten days (+0.20), yes in 5% or fewer. With +0.20 shared within hours, in all or in half of the deployments, yes in 80% or more. The same with real paces: strangers from 10 days or more away at the same clock hour, and the first train's own pace put in for a fifth of them.
- **G8** Shuffled clicks give 2% or fewer as many sure trains as the real ones.

## Without a vote

T1 and T2 without each deployment (both extremes), less the mean of deployment and hour of the day, and with copies from 0.35 or 0.4 at any pace. T1 by spacing (alike, 0.15 to 1, 1 ms or more, not clear), by difference in level and by number of firm trains in the file, without paces within 3%. T2 with limits of 0.5 and 0.10 ms. T1 from the first program's own table with its own overlaps. R with the second spacing, with 1 ms, and by campaign. Trains of ours in the 1,000 other files. Regular machines and paces that repeat to 0.1 ms. Twenty pairs of T1 drawn with seed 0 and looked at before the score.

## Changed before the score, 1 January 2027, while the sound was being read

A separate reviewer (Claude) tried the first version of this plan on station 14 and on made-up clicks. Three things were wrong with it, and no pace of two real trains of the eight stations had been compared.

- Crowded recordings give false trains, as many from shuffled clicks as from real ones above 640 clicks, and these look alike (+0.22 on station 14). Hence *sure trains*, RS and G8. On the first 400 recordings of the eight stations 364 trains came out of shuffled clicks and 4 of them were sure; of 1,059 real ones 792 were.
- T1 was compared with zero only. The page of T-4020 gives +0.13 for other days at the same hour. Hence the control.
- Two echoes at once slipped through the copy rule in 4% of made-up cases. Hence the stricter limit for paces within 3%.

Then our own first try of G5 with sums of four recordings gave +0.11 too much likeness. In recordings of 400 to 800 clicks sums of two or three gave nothing extra (0.00, error 0.02). Hence the limit of 600 clicks. T2 will have few pairs and may get no vote. The first version is in commit af459cd59.

**One number seen too early.** The programs were tried on made-up paces (the real ones dealt out at random). One side row reads the first program's own table and so printed real numbers: trains of that table that overlap by 10 s or more are alike by +0.30 (0.24 to 0.36), those with spacings 1 ms or more apart by +0.18 (0.07 to 0.29), echoes and false trains not taken out. No rule was changed after that.

## Changed again before the score, 1 January 2027, after all sound was read

No pace of two real trains of ours had been compared.

- **G4 failed, so T2 has no vote.** Pairs of T1 with clear spacings read within 0.15 ms of each other in 34% (limit 25%; trains 10 days apart in 7%). The spacing does not tell companions apart well here. This also weakens the word "different" in R.
- **G5 was too kind.** It counted only pairs whose trains come from different recordings. In a quarter of the pairs in made-up sums both trains come mostly from one recording: a real train, and a second one out of its leftover clicks. With these the rules for sure trains give a likeness of +0.135 (error 0.009) out of nothing, and even pairs from different recordings +0.08. Hence firm trains, which cut T1 from 6,652 to 1,453 pairs, and the subtraction of what is left. We tried about ten rules on made-up sums and took one of the best, so the gate draws new sums. The limit of 0.03 above the same trains read alone stays. The whole likeness is taken off as well, which the old rule did not do. (For a short while an unpublished draft of this change judged the likeness against 0 with a limit of 0.06 and left the trains read alone out of it. By that draft sums of two fail by a hair, +0.061, because the trains read alone already give +0.059. We went back to the published comparison after seeing this.)
- **G7 failed at first.** With a level that fades in ten days T1 said yes in 29.6% of the worlds, because trains one to three days away have already lost a part of it. So the lower end less the control has to pass +0.05 and not 0. New worlds were drawn with another seed (3 in place of 1).

## Added after the score, 1 January 2027

Nothing above was changed. A separate reviewer (Claude) found:

- **G5 was centred wrongly.** Lone trains are slower than firm ones at all 16 deployments, and we measured them from the mean of the firm ones. That makes both numbers of the gate too large, the sums and the trains read alone. `gates.py company` now prints both ways. So +0.061 was not the right amount to take off. The planned score keeps it.
- G4 reads 30.0% with firm trains. The 34% above is from before that change.
- The twenty pairs of T1 were not looked at before the score.

## Limits

The files were chosen by the first program. One hydrophone: T1 proves two sources, not who they are, and is about one minute, not hours. T2 needs the spacing to mark one whale over hours, which cannot be proven here. Weeks next to each other are not independent. A pace that two animals share can come from food, depth or noise.

**Stops the finding:** T1 no. **Next test if T1 is yes:** the same pairs where a tag tells each whale's own earlier pace.
