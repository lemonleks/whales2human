"""The pass rule of PLAN.md and its trial on made-up studies (questions 1 to 3).  python -P rule.py
A study: for each of two seeds, arm less control: strict, its lower range, loose, planted hunting, planted coda; false clicks a minute of arm and control, dolphin and quiet, at the control's loose cut."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[2] / "five-questions")]
import math
def marks(S, new=True):
    """new: mark 3 on the two seeds together, dolphins at most half more, quiet sea at most 1 a minute more. old: each seed, at most a quarter more (ARRAY_PLAN.md)"""
    m1 = all(s["strict"] >= .05 and s["low"] > 0 and s["loose"] >= -.02 for s in S); m2 = all(min(s["hunting"], s["coda"]) >= -.04 for s in S); tot = lambda k: sum(s[k] for s in S)
    m3 = tot("arm_dolphin") <= 1.5 * tot("con_dolphin") and tot("arm_quiet") <= tot("con_quiet") + 2 * 1. if new else all(s["arm_" + k] <= 1.25 * s["con_" + k] for s in S for k in ("dolphin", "quiet"))
    return m1, m2, m3
def world(strict, loose, planted, dolphin, quiet):
    """true size of the arm; the wobble is that of trainings and redraws seen among the old control and planted networks (power.txt)"""
    def make(r):
        out = []
        for _ in range(2):
            d = max(-.21, r.gauss(strict, .065)); p = r.gauss(planted, .02); cd, cq = 9.4 * math.exp(r.gauss(0, .07)), max(1, sum(r.random() < .8 / 60 for _ in range(840))) / 14; out.append(dict(strict=d, low=d - .02 - .35 * max(0, d) * r.random(), loose=r.gauss(loose, .08), hunting=p + r.gauss(0, .005), coda=p + r.gauss(0, .005), arm_dolphin=dolphin * 9.4 * math.exp(r.gauss(0, .28)), con_dolphin=cd, arm_quiet=quiet * .8 * math.exp(r.gauss(0, .5)), con_quiet=cq))
        return out
    return make
WORLDS = dict(perfect=world(.75, .35, .15, 0, 0), nothing=world(0, 0, 0, 1, 1), real=world(.25, .15, 0, 1, 1))
MORE = {"half the gain asked for (+.12), false as control": world(.12, .08, 0, 1, 1), "gain +.25, false clicks truly 1.5 times": world(.25, .15, 0, 1.5, 1.5), "gain +.25, false clicks truly twice": world(.25, .15, 0, 2, 2), "like the old arm real, planted loss mended": world(.5, .25, 0, 5, 8), "the old arm real": world(.5, .25, -.13, 5, 8)}
if __name__ == "__main__":
    from five_questions import try_rule
    for name, new in (("old rule, mark 3 of ARRAY_PLAN.md", False), ("changed rule, decides here", True)):
        print(name)
        for k, v in try_rule(lambda S: all(marks(S, new)), {**WORLDS, **MORE}).items(): print("  ", k, [round(float(x), 3) for x in v])
