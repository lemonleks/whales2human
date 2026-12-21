# Paired-tag identity check, 20 May 2018 (exploratory, not a PR)

Inputs: S04 worksheets and FLACs for sw140a_Coda_15/16 and sw140b_Coda_19/21 (all eight files match `sensor-shape.sha256` on main; checked with shasum, not by the script), and T-1056's `remote_shortage.py` at `8dc0d7c4` (SHA-256 `6ebd0ee5…`) for the pulse-interval estimator. Written after T-1056 and T-1059; not pre-registered.

```text
python3 -I notes/pair_identity.py "$DATA_DIR"
pair | first click (s, tag a) | clicks | Focal a/b | level a/b (dB) | louder | IPI on a / on b (ms, * = reliable) | sheet IPI a/b
sw140a_Coda_15/sw140b_Coda_19 | 2.224 | 7 | 0/0 | 74.0/78.4 | b | 3.299* / 3.363* | 3.21/3.48
sw140a_Coda_15/sw140b_Coda_19 | 34.487 | 5 | 1/1 | 84.9/78.7 | a | 3.241* / 3.213* | 3.31/3.16
sw140a_Coda_15/sw140b_Coda_19 | 38.471 | 5 | 1/1 | 84.8/79.1 | a | 3.239* / 3.264* | 3.2/3.19
sw140a_Coda_15/sw140b_Coda_19 | 44.145 | 5 | 1/1 | 85.0/83.4 | a | 3.237* / 3.244* | 3.31/3.2
sw140a_Coda_15/sw140b_Coda_19 | 84.985 | 7 | 0/0 | 63.6/74.9 | b | 3.337* / 3.404* | 3.27/3.37
sw140a_Coda_15/sw140b_Coda_19 | 120.438 | 7 | 0/1 | 72.0/82.0 | b | 3.380* / 3.361* | 3.38/3.3
sw140a_Coda_15/sw140b_Coda_19 | 125.810 | 5 | 1/0 | 84.9/69.3 | a | 3.307* / 3.302* | 3.31/3.3
sw140a_Coda_15/sw140b_Coda_19 | 133.010 | 7 | 0/1 | 73.1/80.6 | b | 3.358* / 3.338* | 3.32/3.45
sw140a_Coda_15/sw140b_Coda_19 | 152.014 | 8 | 1/0 | 84.9/62.1 | a | 3.292 / 2.177 | 3.05/3.35
sw140a_Coda_16/sw140b_Coda_21 | 34.859 | 4 | 0/1 | 71.5/89.0 | b | 3.344* / 3.344* | 3.43/3.37
sw140a_Coda_16/sw140b_Coda_21 | 53.766 | 4 | 0/1 | 71.4/89.1 | b | 3.177* / 3.334* | 3.21/3.32
sw140a_Coda_16/sw140b_Coda_21 | 76.212 | 4 | 1/1 | 82.8/86.2 | b | 3.331* / 3.345* | 2.81/3.37
sw140a_Coda_16/sw140b_Coda_21 | 81.470 | 4 | 1/1 | 83.3/88.6 | b | 2.400* / 3.334* | 2.47/3.33
sw140a_Coda_16/sw140b_Coda_21 | 95.428 | 4 | 1/1 | 86.8/84.9 | a | 3.312* / 3.364* | 3.34/3.24
sw140a_Coda_16/sw140b_Coda_21 | 100.228 | 4 | 1/1 | 88.3/85.5 | a | 3.286* / 3.352* | 3.27/3.3
sw140a_Coda_16/sw140b_Coda_21 | 104.634 | 4 | 1/1 | 86.7/85.4 | a | 3.341* / 3.349* | 3.35/3.34
sw140a_Coda_16/sw140b_Coda_21 | 111.211 | 5 | 1/1 | 88.5/86.4 | a | 3.241* / 3.267* | 3.29/3.3
sw140a_Coda_16/sw140b_Coda_21 | 116.274 | 5 | 1/0 | 89.0/81.0 | a | 3.243* / 3.251* | 3.21/3.23
sw140a_Coda_16/sw140b_Coda_21 | 119.498 | 4 | 0/1 | 72.5/89.0 | b | 3.324* / 3.316* | 3.32/3.31
sw140a_Coda_16/sw140b_Coda_21 | 124.973 | 4 | 0/1 | 85.8/89.0 | b | 3.330* / 3.331* | 3.31/3.38
sw140a_Coda_16/sw140b_Coda_21 | 125.818 | 5 | 1/0 | 89.1/71.9 | a | 3.234* / 3.284* | 3.19/3.26
sw140a_Coda_16/sw140b_Coda_21 | 136.892 | 4 | 0/1 | 70.8/86.1 | b | 1.917 / 3.352* | 2.77/3.37
shared codas 22; credited to both 9; to neither 2; to one 11, of which the louder tag agrees 11
level difference a - b (dB): -4.4, +6.2, +5.6, +1.5, -11.3, -9.9, +15.6, -7.5, +22.8, -17.5, -17.8, -3.5, -5.3, +1.9, +2.8, +1.4, +2.1, +8.0, -16.5, -3.2, +17.2, -15.3
reliable on both tags (caller by louder tag): caller, IPI on caller's tag, IPI on the other tag, difference
   b: 3.363 3.299 -0.064
   a: 3.241 3.213 -0.027
   a: 3.239 3.264 +0.024
   a: 3.237 3.244 +0.007
   b: 3.404 3.337 -0.067
   b: 3.361 3.380 +0.019
   a: 3.307 3.302 -0.005
   b: 3.338 3.358 +0.020
   b: 3.344 3.344 +0.000
   b: 3.334 3.177 -0.158
   b: 3.345 3.331 -0.014
   b: 3.334 2.400 -0.934
   a: 3.312 3.364 +0.051
   a: 3.286 3.352 +0.066
   a: 3.341 3.349 +0.008
   a: 3.241 3.267 +0.027
   a: 3.243 3.251 +0.009
   b: 3.316 3.324 +0.008
   b: 3.331 3.330 -0.001
   a: 3.234 3.284 +0.049
```
