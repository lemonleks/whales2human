"""Does the short list of borrowed_faults.py ask about the faults that change what a program says? Plan: plan.md beside this file.

    RESULTS.csv is experiments/try-faults/results.csv. For the first score, outside the repository:
    git show 404eadde37:experiments/try-faults/results.csv > RESULTS.csv
    python3 -I tools/borrowed-faults/score.py RESULTS.csv [--first 21 --last 60] [--each]

Programs 1 to 20 were for building the tool, 21 to 60 count. Reads programs as text and runs none."""
import argparse
import csv
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import borrowed_faults as bf  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("results", type=Path)
ap.add_argument("--first", type=int, default=21)
ap.add_argument("--last", type=int, default=60)
ap.add_argument("--cost", action="store_true", help="only seconds and words of the whole tool, with the search for a parent")
ap.add_argument("--each", action="store_true", help="show each fault that matters and is not asked")
args = ap.parse_args()

with open(args.results, encoding="utf-8", newline="") as f:
    lot = [r for r in csv.DictReader(f) if r["lot"] == "A" and args.first <= int(r["n"]) <= args.last]
if args.cost:
    def cost(r):
        start = time.perf_counter()
        done = subprocess.run([sys.executable, "-I", str(ROOT / "tools/borrowed_faults.py"), str(ROOT / r["program"])], capture_output=True, text=True, encoding="utf-8", check=True).stdout
        first = done.split("\nYour code does not name the columns")[0]
        return time.perf_counter() - start, len(first.split()), len(done.split()), "Parent: unknown" not in done, "Tables: unknown" not in done
    with ThreadPoolExecutor(4) as pool:
        got = list(pool.map(cost, lot))
    for name, i in (("seconds, four at a time", 0), ("words up to the last group", 1), ("words in all", 2)):
        some = sorted(g[i] for g in got)
        print(f"{name}: median {statistics.median(some):.0f}, {some[0]:.0f} to {some[-1]:.0f}")
    print(f"a lead to a parent: {sum(g[3] for g in got)} of {len(got)}, a table found: {sum(g[4] for g in got)} of {len(got)}")
    sys.exit()
faults = {r["id"]: r for r in bf.load()}
tried = [c for c in lot[0] if c in faults]
assert len(tried) == 14
seen = matter = missed = idle_all = idle_short = unknown = 0
split = {"changes": [0, 0], "stops": [0, 0], "unchanged": [0, 0]}      # of the pairs that matter, of these missed
absent, by_fault = [], {f: [0, 0, 0, 0] for f in tried}              # matters, of these missed, does not, of these asked
for r in lot:
    path = ROOT / r["program"]
    if not path.is_file():
        absent.append(r["program"])
        continue
    seen += 1
    mine = bf.Program(path.read_text(encoding="utf-8", errors="replace"))
    read, _ = bf.sort_faults([faults[f] for f in tried], {"S19A"}, mine, bf.modules(path, ROOT))
    asked = {x[0]["id"] for x in read}
    for f in tried:
        if r[f].startswith("stops") and "+" not in r[f] or not r[f]:       # + goes before stops: the fault is in another table too
            unknown += 1
        elif r[f].startswith("changes") or "+" in r[f]:
            by_fault[f][0] += 1
            by_fault[f][1] += f not in asked
            kind = next((k for k in ("changes", "stops") if r[f].startswith(k)), "unchanged")
            split[kind][0] += 1
            split[kind][1] += f not in asked
            if args.each and f not in asked:
                print(f"missed: {r['n']} {r['program']} {f} ({r[f]})")
        else:
            by_fault[f][2] += 1
            by_fault[f][3] += f in asked
matter, missed, idle_all, idle_short = (sum(v[i] for v in by_fault.values()) for i in range(4))
print(f"programs {args.first} to {args.last}: {seen} read, {len(absent)} not on main {absent or ''}")
if not matter or not idle_all:
    sys.exit("Nothing to score. If your checkout is partial, get the programs first: git sparse-checkout add experiments")
print(f"pairs of program and fault: {matter} matter, {idle_all} do not, {unknown} unknown")
print(f"missed by the short list: {missed} of {matter}, {missed / matter:.1%} (at most 5%)")
print(f"questions that do not matter: {idle_short} instead of {idle_all}, {1 - idle_short / idle_all:.1%} fewer (at least 25%)")
print("  chosen after the score, decides nothing. What happens to the output when the fault is put right in S19A alone:")
print(f"    it changes in {split['changes'][0]}, missed {split['changes'][1]}")
print(f"    it stays, but another table has the fault too (+), in {split['unchanged'][0]}, missed {split['unchanged'][1]}")
print(f"    unknown, the program stops, but another table has the fault too (+), in {split['stops'][0]}, missed {split['stops'][1]}")
some, lost = matter - split["stops"][0], missed - split["stops"][1]
print(f"  + goes before stops in the count above. Without any program that stops: {lost} of {some}, {lost / some:.1%}")
print("fault: matters, of these missed | does not matter, of these asked")
for f, v in by_fault.items():
    print(f"  {f}: {v[0]}, {v[1]} | {v[2]}, {v[3]}")
print("HOLDS" if missed / matter <= .05 and 1 - idle_short / idle_all >= .25 else "DOES NOT HOLD")
