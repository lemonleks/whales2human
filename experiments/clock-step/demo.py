"""Generate paired synthetic timestamps for the CLI without any audio."""
import random
import sys

kind = sys.argv[1] if len(sys.argv)>1 else "step"
if kind not in ("step","smooth","steady"):
    raise SystemExit("Use step, smooth or steady")
rng = random.Random(5562)
print("side,time_ms")
for i in range(5000,105000,140):
    t = i+rng.randrange(100)
    shift = {"step":400*(t>=55000),"smooth":round(400*min(1,max(0,(t-45000)/20000))),
             "steady":0}[kind]
    print(f"A,{t}")
    print(f"B,{t-1200+shift}")
