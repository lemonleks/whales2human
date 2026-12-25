"""The two tables of the page, in Markdown, from res/*.csv."""
import numpy as np
import report as r
NAME = dict(
 a1=("recipient-pitch", "nose down after a fast opening"), a2=("recipient-roll", "roll after a slow opening"),
 a3=("turn-window", "less turning after a coda"), a4=("level-pitch", "flatter posture after shrinking gaps"),
 a5=("delayed-motion", "a jerk 4 to 6 s after a coda"), a6=("vowel-move", "deeper after an *a* coda"),
 a7=("pitch-neighbour", "nose follows the rhythm of the other's gaps"), a8=("depth-order", "deeper after an opening that speeds up"),
 b1=("buzz-depth-target", "towards the depth of a feeding buzz"), b2=("delayed-buzz", "own feeding 11 to 13 min after a buzz"))
# the planted answer, and the mean change of the scored target over all scored calls when all are answered (moved worlds)
PLANT = dict(
 a1=("1.9° down", lambda x: f"{x:.1f}°"), a2=("4.3° roll", lambda x: f"rolls of 10° in {100*x:.0f} more calls of 100"),
 a3=("turning halved", lambda x: f"about {100*(1-np.exp(x)):.0f}% less turning"), a4=("tilt halved", lambda x: f"{-x:.0f}° flatter"),
 a5=("one jolt of 1 s", lambda x: f"a jerk in {100*x:.0f} more calls of 100"), a6=("0.21 m deeper", lambda x: f"{x:.2f} m"),
 a7=("3.3° for each step of the rhythm", lambda x: f"{x:.1f}°"), a8=("0.52 m deeper", lambda x: f"{x:.2f} m"),
 b1=("70 m, at most 90 m", lambda x: f"{x:.0f} m"), b2=("a feeding minute after each fifth buzz minute", lambda x: f"{100*x:.0f} more feeding minutes in 100"))
ORDER = ["b1", "a4", "a7", "a3", "a5", "b2", "a1", "a2", "a6", "a8"]


def pct(x):
    return "0" if x == 0 else "100" if x == 1 else "<1" if x < .005 else ">99" if x > .995 else f"{100*x:.0f}"


def no_gain(rows):
    """Share of the worlds with a gain at or below zero, among those where the program prints one."""
    x = np.array([r.num(v["stat"]) for v in rows])
    return (x[np.isfinite(x)] <= 0).mean()


def two_panels(rows):
    """depth-order asks for a gain on two sets of tags. Shares with none on the first, on the second, on at least one."""
    a = np.array([r.num(v["stat"]) for v in rows]) <= 0
    b = np.array([float(v["note"].split("transfer_gain=")[1].split()[0]) for v in rows]) <= 0
    return a.mean(), b.mean(), (a | b).mean()


if __name__ == "__main__":
    S = {t: {k: r.summary(v, r.PUBLISHED[t]) for k, v in r.load(t).items() if k != "errors"} for t in ORDER}
    join = lambda t, ks, f: " / ".join(pct(S[t][k][f]) for k in ks)
    star = lambda t: "" if r.label(t, S[t])[2]["base_ok"] else " †"
    print("| Test | Planted answer | What arrives on average | Yes, moved | Yes, in place |\n| --- | --- | --- | ---: | ---: |")
    for t in ORDER:
        page, what = NAME[t]
        print(f"| [{page}](../failed/{page}.md) · {what} | {PLANT[t][0]} | {PLANT[t][1](S[t][r.GRID[t][0]]['change'])} | "
              f"{join(t, r.GRID[t][:3], 'passed')} | {join(t, r.GRID[t][4:7], 'passed')}{star(t)} |")
    print("\n| Test | No answer | All | Half | A fifth |\n| --- | ---: | ---: | ---: | ---: |")
    for t in ORDER:
        print(f"| {NAME[t][0]}{star(t)} | " + " | ".join(pct(S[t][k]["low"]) for k in ["zero"] + r.GRID[t][:3]) + " |")
    print("\nWhen all calls are answered, moved / in place. First: enough cases, but the rule for the idea to survive fails")
    print("(for vowel-move and pitch-neighbour: any condition of the rule fails). Second: gain at or below zero, other conditions ignored")
    for t in ORDER:
        c, g = r.load(t), r.GRID[t]
        print(NAME[t][0], *(pct(S[t][k]["support"] - S[t][k]["survive"]) for k in (g[0], g[4])), "|", *(pct(no_gain(c[k])) for k in (g[0], g[4])))
    print("depth-order, gain at or below zero on the seven development tags, on 103a, on at least one of the two:")
    for k, name in ((r.GRID["a8"][0], "moved"), (r.GRID["a8"][4], "in place"), ("zero", "nothing planted")):
        print(" ", name, *(pct(x) for x in two_panels(r.load("a8")[k])))
    print("\nworlds", {t: (S[t]["zero"]["n"], S[t][r.GRID[t][0]]["n"], S[t][r.GRID[t][4]]["n"]) for t in ORDER})
    print("zero pass", {t: round(S[t]["zero"]["passed"], 4) for t in ORDER})
