"""Show the two paired comparisons, with all thirty exclusions for context."""
import math
from pathlib import Path


def plot(lines):
    rows = [line.split() for line in lines if len(line.split()) == 9]
    groups = [[r for r in rows if r[1] == key] for key in ("L-A", "B-A")]
    if any([r[0] for r in g] != [*map(str, range(1, 31)), "mean"] for g in groups):
        raise ValueError("expected thirty exclusions and their mean")
    lo = min(0, *(float(r[4])*1e6 for g in groups for r in g))
    hi = max(0, *(float(r[5])*1e6 for g in groups for r in g))
    unit = 10**math.floor(math.log10((hi-lo)/6))
    step = next(k*unit for k in (1, 2, 2.5, 5, 10) if hi-lo <= 8*k*unit)
    start, end = math.floor(lo/step), math.ceil(hi/step)

    def x(value):
        return round(278+550*(value/step-start)/(end-start), 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="520" viewBox="0 0 1220 520" role="img">',
           '<title>Does choosing a weight by noise scale reduce error?</title>',
           '<desc>Gain against each fixed choice with simultaneous 95% intervals. Positive favors the scale rule. '
           'See select29.txt for all numbers.</desc>',
           '<rect width="1220" height="520" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#17324d" font-size="18">']

    def text(px, py, label, anchor="start", size=18, bold=False):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}">{label}</text>')

    text(28, 48, "Does choosing the weight by noise scale reduce error?", size=31, bold=True)
    text(28, 86, "Gain is fixed RMSE minus rule RMSE, in millionths of a correlation unit. Positive favors the rule.")
    text(28, 116, "The rule uses the constant below a residual RMS of one and the upper weight otherwise.")
    text(960, 171, "Mean gain", "end", bold=True)
    text(1192, 171, "95% interval", "end", bold=True)
    for tick in range(start, end+1):
        px = x(tick*step)
        text(px, 171, f"{tick*step:g}", "middle")
        color = "#425970" if tick == 0 else "#d3dfe9"
        svg.append(f'<path d="M{px} 186V392" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
    for i, g in enumerate(groups):
        py = 219+115*i
        value, lower, upper = [float(g[-1][k])*1e6 for k in (2, 4, 5)]
        label = ("Against the constant", "Against the upper weight")[i]
        text(28, py+6, label, bold=True)
        text(28, py+42, "Training exclusions", size=16)
        svg.append(f'<path d="M{x(lower)} {py}H{x(upper)}" stroke="#116c78" stroke-width="5" stroke-linecap="round"/>')
        svg.append(f'<circle cx="{x(value)}" cy="{py}" r="8" fill="#116c78" stroke="white"/>')
        for r in g[:-1]:
            px = x(float(r[2])*1e6)
            svg.append(f'<path d="M{px} {py+28}V{py+46}" stroke="#ad481c" stroke-width="1.5"/>')
        text(960, py+6, f"{value:+.3f}", "end", bold=True)
        text(1192, py+6, f"[{lower:+.3f}, {upper:+.3f}]", "end")

    text(28, 445, "Each orange mark omits one training run. Marks may overlap. All 30 choices use the same test histories.")
    text(28, 479, "Intervals account for 62 comparisons. Both mean intervals must be above zero for the rule to win.")
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("select29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
