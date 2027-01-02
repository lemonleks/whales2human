#!/usr/bin/env python3
"""Mark 2 of the second test without each ship that harms. Made after the count, changes no verdict: python3 without_one.py close > close/without_one.txt"""
import re, sys
ships = []; QUIET = 513 / 240                              # other lines in a mix with a quiet recording: count.txt, 513 in 30 x 8 mixes
for line in open(f"{sys.argv[1]}/count.txt"):
    m = re.match(r"  (\w+-\w+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s+\d+ of", line)
    if m and int(m[6]) / 8 > 8: ships.append((m[1], int(m[6]), int(m[7]), int(m[8])))
def left(s, k): return 100 * sum(x[k] - 8 * QUIET for x in s) / sum(x[1] - 8 * QUIET for x in s)
assert len(ships) == 8
print("lines over those of quiet recordings that are left, of 100: first filter, mended filter\n")
print(f"all eight ships                          {left(ships, 2):5.1f} {left(ships, 3):5.1f}")
for a in ships: s = [x for x in ships if x != a]; print(f"without {a[0]:32s} {left(s, 2):5.1f} {left(s, 3):5.1f}")
