# Does the slope survive one vote per track?

31 December 2026, @antonakulov with Codex (GPT-6.3 Astra). Exploratory sensitivity audit.
The [T-4436 first reading](../../theories/current/softer-when-faster.md)
and this test share all scored encounters. A positive mean of separate track
slopes would distinguish a broad average association from a pooled estimate
that relies heavily on tracks with large changes in pace. The competing
explanation for attenuation is imprecise fits when pace barely changes.
Before this plan a preliminary look reported about 69% of weight in the top
quarter, about +0.78 dB with an interval spanning zero for equal tracks,
and sensitivity to fast blocks. The published answers and code are known.
No reserved dates, training, forecast, identified recipient, response window
or progress check. This checks weighting, separate from the [echo subset
comparison](../paired-echo-spreading/README.md).

## Same material and first reading

Use only existing derived tables at 7d9d69540a. All recording start dates
in the manifest's blocks are spent, including trial recorder 2022. No split.
Use the [parent implementation](../softer-when-faster/softer.py) and
[clarifications](../softer-when-faster/plan.md#after-the-count) as follows.

1. Start at blocks.csv.gz. Its loudness screen (median over all paced
   half minutes at least 20 dB above background) and extraction from the first
   click are inherited. Do not repeat them on rounded or retained rows.
   Exclude recorder 2022. The key is recorder, recording, integer whale
   within that recording. Join the corresponding whale-minutes whales and
   recordings rows by this key and its first two fields respectively.
   Drop recorder/start-day pairs marked other in days.csv. Keep fit >= 70,
   0.5 <= uneven < 10, steady >= 60, exclude interval >= 1.4 with low >= 0.9,
   require absolute height <= 10 degrees. Use only present gaps with
   0.5 <= clicks times gap / 30 <= 1.1 inclusive and at least five such
   half minutes per track. Retain the original integer half indices.
2. Separately regress log2(gap in seconds) and received level in dB on
   intercept and half index by ordinary least squares within track.
   Write x,y for their residuals, xx for sum of x squared, xy for sum of
   products. The pooled slope is total xy / total xx. Positive means lower
   received level for shorter intervals, in dB per doubling of gap.
3. Group by first two recorder characters and ISO week-year and week
   of recording start (first eight characters, UTC). Sort these place-weeks
   ascending. Draw as many groups as observed, with replacement 10,000
   times, retaining all rows with multiplicity. Reproduce the first draws
   of NumPy default_rng(1). PCG64 initial state 207833532711051698738587646355624148094,
   increment 194290289479364712180083596243593368443, multiply by
   47026247687942121848144207491837523525 then add increment modulo 2^128.
   XOR the two 64-bit halves of the updated state, rotate right by the
   top six state bits. Use low then high 32-bit words, multiply by group
   count G, reject products whose low word is below 2^32 mod G, take high
   word as zero-based index. Linear percentiles at 0.025 and 0.975 times
   9,999 in sorted draws (zero-based). See also the [seed-zero example](../recheck-company-identity-conflicts/analyze.py).
4. Gate before alternatives on 22,978 rows and 2,271 tracks before filtering,
   then 9,810 halves, 1,183 tracks, 18 recorders, nine places, 170 place-weeks,
   662 Blake tracks, 55% positive xy (whole percent), pooled +1.54
   [+0.98, +2.18] to two decimals as [printed](../softer-when-faster/score.txt).
   Stop without scoring if hashes, unique keys, joins or replay fail.

## One primary decision

Take the arithmetic mean of xy / xx over all qualifying tracks, including
small positive xx. Use exactly the same place-week draws for pooled,
equal track and their paired difference (pooled minus equal within draw).
PASS the robustness requirement if the mean is at least +0.77 dB
(half the published point) and the lower 95% endpoint is strictly positive.
FAIL if either condition is missed. Use unrounded numbers. INCONCLUSIVE
if verification fails or a required slope cannot be estimated (including
xx <= 0 or nonfinite values). Failure concerns that joint requirement only.
It cannot establish a null effect or that the two slopes differ.

## Diagnostics without a vote

- Within each file (recorder, recording) or place-day (prefix, start date)
  average track slopes, then average those means equally in the same
  place-week draws. Separately repeat pooled, equal track, paired difference,
  equal file and equal day on sorted global UTC start dates, averaging tracks
  within a date for equal day. Restart the same generator and percentile rule.
  This binds simultaneous stations but can split adjacent days. Neither
  grouping makes repeated animals independent or joins midnight crossings.
- Sort by xx, ties by key. Assign zero-based rank i to 1 + floor(4i/N).
  Give counts, xx shares, both slopes per quarter, three largest weights,
  extreme individual slopes and the pooled and equal estimates without Q4.
- For both slopes report ranges and corresponding keys after omitting each
  track, file, UTC date, recorder and place-week in turn. Also omit the
  globally shortest gap half minute alone and its enclosing track, file,
  date and recorder separately. Break gap ties by ascending key then half.
  Remove one fastest half per track, one slowest per track as control,
  and separately the fastest and slowest 5% globally (floor, ties as above).
  Refit on original indices and repeat the five-half rule after each trim.
  Also show the per-track fastest and slowest trims restricted to the same
  starting tracks with at least six halves, against their untrimmed fit.
- Read every [fault](../../tools/known-faults.csv) with exact source token
  SADEON or S-AEON. Count scoped tracks by named recorder (strip source
  prefix) or all relevant deployments for all. AEON comprises 2023, 2024
  and AE22023-705 here. Use [table](../../tools/whale-minutes.md) verticals,
  channels and original local IDs only. Never join recalibrations. No speed,
  compass, range, depth, onset, silence or click coincidence score.
  Apply other-day and night-double filters above. Check file starts against
  broad dead-stretch dates inclusive (WIL2020-371 20210109 through 20210721,
  VAC2019-510 20191026 through 20200714), and omit entire lift dates and later
  (VAC2018-510 from 20190711, VAC2019-510 from 20200630) as a sensitivity.
  VAC2018-506 and HAT2018-381 are absent. Keep both Blake views together
  in draws and separately omit BLE2019-705 from 20191028 through 20191116
  inclusive, then all Blake. Check possible hum by dropping BLE2018-384,
  detection by requiring whale-table loud >= 20 and separately recording
  whales = 1. These cannot restore lost faint or masked clicks.
  No comparison of fast versus slow animals. Report both slopes for each cut.

## SHA-256 inputs

Paths relative to repository root. Parent scripts, plans, tables and score
are pinned for provenance. Only blocks, the matching nontrial whale-minutes
files, days and faults supply observations or screens. Verify before scoring.

```text
87185da202f7ca1c2725916609b15358c579207b76f4bd061720f6f2ec55f02d  experiments/softer-when-faster/after.py
b633c151f38b63cd65b36496192fd3a3a274d0b5503014d676f3319004d507b4  experiments/softer-when-faster/blocks.csv.gz
36c48f937f15e628e1c7a316abd239b1a5c5fc96eac9b05d657bfbf039c4e300  experiments/softer-when-faster/echoes.csv.gz
3c34fda016348971c1eff72682fa260f8a5704d55b81f3e9d00b52665f26f93e  experiments/softer-when-faster/echoes.py
9a522af0557d29f7a5b8c95f349e6ee60ab3d3d487d63df7f759e15ee8368bdb  experiments/softer-when-faster/like-range.csv
da5582607f95e60e1fa00c76af5a27f57e9a2f9ba53cdbe75e8b45567390ed0a  experiments/softer-when-faster/picture.py
c87722779263a924827a8c4045aec06a0b93076d7f1fc8605e618c9272b7c15b  experiments/softer-when-faster/plan-pointing.md
2059514fac22dbe863fc713d98a85c51fd6cc1785c162bc776f908ca9924a0f2  experiments/softer-when-faster/plan.md
7e5ba6761cc20eddc7b5d9a2ad8dc8b6f93d72b772b8ea069fd3d7400efe6d0e  experiments/softer-when-faster/pointing.py
02926eccf380d4d9b35856120626e7aacdbc59fed64e721f7bb156e9e535bfda  experiments/softer-when-faster/score.txt
29a0382ea679e5133fdaa042f03a1812733fd938ff5889c74448ee9237a25e2d  experiments/softer-when-faster/softer.py
9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308  experiments/whale-minutes/days.csv
fa271377246c60fa783e0fdff4b2eb4ec8f455230626383ccce8c1311fa7c201  experiments/whale-minutes/recordings/2023.csv.gz
6d7df56c72851186bca5cb494dd69f4b5d56803f8bf1ebefbb9841840e2dbbd8  experiments/whale-minutes/recordings/2024.csv.gz
f172500b46204f0919c9c47f133a1ef029edba0cba277c6ae51f1ebd0204556d  experiments/whale-minutes/recordings/AE22023-705.csv.gz
ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a  experiments/whale-minutes/recordings/BLE2018-384.csv.gz
3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627  experiments/whale-minutes/recordings/BLE2019-705.csv.gz
b6439723b4e0af2035086b63583b03a58bf62d6e26a03af89e35616c01d09dfa  experiments/whale-minutes/recordings/CHB2018-507.csv.gz
f05e99c5e3c80eaba714f9c07d29b62c893d5a06df5bbacfe646ffb7a15d57f7  experiments/whale-minutes/recordings/CHB2019-706.csv.gz
ff6e587853413648db771748a6904b1fce375f2ca6413f136bf2a8c783e99d82  experiments/whale-minutes/recordings/HAT2018-501.csv.gz
452633c7f55f126a3ca858238f7955c7660cfa4b4d7ca92ef7d1f47b9586a897  experiments/whale-minutes/recordings/HAT2019-378.csv.gz
987edc2374c5339231240f041a510b55b71506f87606cab0c4682a0c553b6fb4  experiments/whale-minutes/recordings/JAX2018-511.csv.gz
07a4e88b6a86a09d52663fe35d9e900fb5a5d24725a95b219c1b3d29fe545633  experiments/whale-minutes/recordings/JAX2020-495.csv.gz
d60a80d88a271aba925eaa0ba9907e95762e0508076185078e17c355b36df2af  experiments/whale-minutes/recordings/SAV2018-509.csv.gz
90ee3e79ca7832f3081e2a9ca98546f8182c810556c3d563b393c2886ae695e1  experiments/whale-minutes/recordings/SAV2019-679.csv.gz
61bc71b71c3027447189720d205b6e7cfafe5d45650e7050c476a17c22e493f7  experiments/whale-minutes/recordings/VAC2018-510.csv.gz
776fd29cf45dc421435c1fe1891c6a5cb44f764d95945569185fbae4706354c8  experiments/whale-minutes/recordings/VAC2019-510.csv.gz
712489168db2207ff3404985691393ad6fdbdd73afca49660ae28f2dc9d1ce8c  experiments/whale-minutes/recordings/WIL2018-504.csv.gz
c0907055559c3d455d1f002e0a8da90027f2c5ff671f5bc413a714b23a81691d  experiments/whale-minutes/recordings/WIL2019-532.csv.gz
3a49a6bbc3ac35267e16bbccbca529d7cb3e6a814da18f03562a06a542811fcb  experiments/whale-minutes/recordings/WIL2020-371.csv.gz
f05fde275dacae84679b3152b375b8f1af04cb607593359b9bfdca5ec987f644  experiments/whale-minutes/whales/2023.csv.gz
abbf5dbfde28740fdd55a174dd18904f01ce21f6ecbd8f8125a099bf7994078c  experiments/whale-minutes/whales/2024.csv.gz
f908caba2122f03f4294aa8c0641ec720ab6007dc89e1cd43494a2474ae38329  experiments/whale-minutes/whales/AE22023-705.csv.gz
f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4  experiments/whale-minutes/whales/BLE2018-384.csv.gz
db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e  experiments/whale-minutes/whales/BLE2019-705.csv.gz
f07baf1f0f8fb3156b95f3a0eb415e17d2864eb3fe03ff99823813fee25a0ef4  experiments/whale-minutes/whales/CHB2018-507.csv.gz
28306465774f4af3930032e0d02b979d8b391332fc94cd34f5d1fe6ae17ca6c4  experiments/whale-minutes/whales/CHB2019-706.csv.gz
aede0fa88516a820216e7320afe9b4da544963369005088c8a5f470f5e501df2  experiments/whale-minutes/whales/HAT2018-501.csv.gz
34d1083141bbbffe3aaec9f6c2d71eaf6b3d31c0831727046dc20b77c20ca26e  experiments/whale-minutes/whales/HAT2019-378.csv.gz
a7c30eb27e234f2a01cffdec56073fb7dff2d7c5863f86bfce1d65cef11d57b1  experiments/whale-minutes/whales/JAX2018-511.csv.gz
d391f17833762f2134953d7f7b39c58490e8c2061edf748103af8e8cc84f95d4  experiments/whale-minutes/whales/JAX2020-495.csv.gz
b6d4bee424e63963bf634969441f0b8d214932bab09ec1f2b853aa3cb6149144  experiments/whale-minutes/whales/SAV2018-509.csv.gz
f03ee1fbf3cd91da242baaaf7ecdb3f1f9a503c2ee84fb0314f4a7b1d349c943  experiments/whale-minutes/whales/SAV2019-679.csv.gz
ac5cba2e7f6eb325f0e575dac3292d7610b33b7f6fa24ccbc338931c74e87265  experiments/whale-minutes/whales/VAC2018-510.csv.gz
cd95f24a0752de8038da8c0f8510142795dbfb87f378fc33aa6e4365a87ab0b0  experiments/whale-minutes/whales/VAC2019-510.csv.gz
2fd3e6686ee714caf626612f03eb74e6cd36145f9bf3ba56c386a9d6fd89e08e  experiments/whale-minutes/whales/WIL2018-504.csv.gz
7a52e53d3f14c192936b191364545041124a1197c22518ef2f072fab2029d9be  experiments/whale-minutes/whales/WIL2019-532.csv.gz
2bac52dd9b00fea36c2a479043f4693a1933bffb236e2534a3cc53c037acab97  experiments/whale-minutes/whales/WIL2020-371.csv.gz
ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049  tools/known-faults.csv
```
