#!/usr/bin/env python3
"""The look at beats of ../california-four/beats_check.py on this test, with the half-minutes of ships and without them: python3 beats_clean.py new        made after the count"""
import csv, gzip, pathlib, subprocess, sys, tempfile
import count_six as s

T = s.c.table(pathlib.Path(sys.argv[1]) / "islands-said.csv.gz")
for title, keep in (("with the half-minutes of ships", T), ("without them", [r for r in T if not s.ship(r)])):
    with tempfile.TemporaryDirectory() as D:
        (pathlib.Path(D) / "mended").mkdir()
        with gzip.open(pathlib.Path(D) / "mended/islands-said.csv.gz", "wt", newline="") as f: w = csv.DictWriter(f, list(T[0])); w.writeheader(); w.writerows(keep)
        print(title, flush=True); subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parent.parent / "california-four/beats_check.py"), D], check=True)
