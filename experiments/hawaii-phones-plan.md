# Plan of the check on the front phones, #433

Saved 2026-12-25, 01:37:45 UTC, after we had read the [recount](https://github.com/DenisSergeevitch/whales2human/pull/433#issuecomment-8025924475) and before we opened a recording. Copied without change, except that @sergey-nechaev is "they" here. It is not the [plan of the main test](hawaii-center-plan.md). [The page](../theories/current/hawaii-center.md#found-after-the-result-faulty-front-phones) says what differs in the end. The plan is published only together with the result, so its time is our own statement.

Two jobs for PR 433. The published outcomes, ours and @sergey-nechaev's, are visible, so everything here is a check or a reproduction, not a confirmation. The planned verdict of the page (inconclusive) stays whatever comes out.

## A. The SHA-256 list
Download each of the 46 FLACs of `hawaii-center.tsv` and `hawaii-center-next.tsv` by its recorded generation from the public NOAA bucket. Compute size, MD5 and SHA-256 myself. Pass = size and MD5 equal our lists and SHA-256 equals the posted list, 46 of 46. Any difference is reported by name.

## B. The point about faulty phones (their comments of 24 December, 08:03 and 09:05)
Units are raw 16-bit counts. Band 3 to 20 kHz, third-order causal Butterworth, as in our frozen scorer. Written before looking at their program; their comment gives no exact definition of "level" or "size", so these are mine.

1. **Level of a phone.** Native 500 kHz. (a) RMS of the filtered first 4 s, as their table; (b) median of the RMS in 10 ms cells over seconds 1 to 59, which short loud sounds hardly move. Compare (a) with their table, median over the files of a row. Same row = within 10% or 1 count.
2. **Weak phone.** A front phone is weak in a minute when (b) is under one third of the median of phones 4, 5 and 6 in that minute. Loud = more than three times that median. The claim "phone 1 nearly dead for part of 15 July" holds if phone 1 is weak in the files of 15:44 to 16:08 and 22:11 to 22:34 and not in those of 02:25 to 02:59.
3. **Size of a pulse.** On the 578 tests of the three July 16 minutes (189 + 200 + 189, anchors of our unchanged detector). Window of 80 samples at 100 kHz, as the scorer. Size on phone 3 at the expected time = (i) RMS there over RMS on phone 2, best of the +-80 us window by match, noise included; (ii) the part shaped like the phone 2 pulse (projection). Same for phone 1 against phone 2. "Phone 3 mostly misses the pulse" holds if more than half of the 578 are under 20% by (ii) while the median of phone 1 is above 50%.
4. **Copy of phone 2.** On the near-zero matches, projection of phone 3 on the phone 2 pulse at delay exactly zero: median and quartiles per minute. The copy explanation needs a nearly constant value: quartile range under a third of the median in each minute, and medians within .03 of each other. A real second arrival would vary and be nearer the size on phone 1.
5. **Leak in the other direction.** In the quiet 10 ms cells of our frozen control: slope of phone 2 on phone 3 at zero delay, per minute. Also the slope of 3 on 2, and in the loud pulses of phone 2.
6. **Take the copy off.** Phone 3 minus .15 of phone 2, then our unchanged match and classes on the same 578 tests. Count how many of the 240 near-zero matches are left. Also with .10, .125, .16, .17, .20, and the same subtraction on the October pilot (222 tests) as a control that should lose nothing. The copy explanation fails if more than half of the 240 stay.
7. **All 46 files.** Correlation at zero delay between every pair of the six phones in quiet cells (cells at or under the file median on phones 4, 5 and 6, so that a bad front phone cannot choose them). Leak = .1 or more, their limit.
8. **Their narrowing to 15 July to 1 August and 27 to 28 August.** The 46 files leave gaps. Take, by name only, for every UTC date from 14 July to 31 August with recordings of cruise 1706 the complete files nearest 06:00 and nearest 18:00 UTC, read the first 3 s and repeat 1 and 7. This is a sample chosen by a rule, not their 78 minutes. Their findings on the other pages are theirs; I check none of them and say so.

If a part fails its rule above, the page says which part. What passes is added as found after the result, with credit.
