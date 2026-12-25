"""One part of the rerun: python3 shard.py WORK D FIXED PART PARTS JOBS. Every PARTS-th block of commands that read a coda table, by tools/rerun.py as it is"""
import json, os, pathlib, sys

sys.path.insert(0, "tools")
import rerun as r

READS = os.environ.get("READS") or "retag|S19A|dialogues|DominicaCodas"
work, D, fixed = (pathlib.Path(p).resolve() for p in sys.argv[1:4])
part, parts, jobs = map(int, sys.argv[4:])
programs, wanted, _ = r.chosen(READS, "")
runs = work / "runs"
runs.mkdir(parents=True)
for n, (page, line, _) in enumerate(r.blocks(wanted, programs)[0]):
    if n % parts != part:
        (runs / f"{n:04d}.json").write_text(json.dumps(dict(page=page, line=line, done=["alike"], passes={})))
other = set(runs.iterdir())
r.run(work, D, {"alike": fixed}, READS, "", 120, jobs)
for p in other:
    p.unlink()
print(len(list(runs.iterdir())), "blocks of this part")
