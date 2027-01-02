"""Show the gains and the separate 0.01% decision on the same scale."""
import math
from pathlib import Path


def plot(lines):
    keys = ("L-A", "B-A", "margin_L", "margin_B")
    data = {r[0]: tuple(float(r[i])*1e6 for i in (1, 3, 4))
            for r in map(str.split, lines) if r and r[0] in keys}
    n = sum(map(int, next(line.split()[1:] for line in lines if line.startswith("groups "))))
    lo = min(0, *(v[1] for v in data.values()))
    hi = max(0, *(v[2] for v in data.values()))
    unit = 10**math.floor(math.log10((hi-lo)/6))
    step = next(k*unit for k in (1, 2, 2.5, 5, 10) if hi-lo <= 8*k*unit)
    start, end = math.floor(lo/step), math.ceil(hi/step)

    def x(value):
        return round(278+550*(value/step-start)/(end-start), 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="584" viewBox="0 0 1220 584" role="img">',
           '<title>Testing a fitted scale cutoff against two fixed weights</title>',
           '<desc>Paired gains and gains beyond a 0.01% reduction in error, with simultaneous 95% intervals. '
           'Positive favors the fitted rule. See cut29.txt for full results.</desc>',
           '<rect width="1220" height="584" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#17324d" font-size="18">']

    def text(px, py, label, anchor="start", size=18, bold=False):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}">{label}</text>')

    text(28, 48, "Does the fitted cutoff save at least 0.01% in error?", size=31, bold=True)
    text(28, 86, f"{n:,} new test histories. Estimates are in millionths of a correlation unit. Positive favors the fitted rule.")
    text(28, 116, "The gain is the fixed weight's RMSE minus the fitted rule's RMSE. The margin subtracts 0.01% of the fixed RMSE.")
    text(960, 171, "Estimate", "end", bold=True)
    text(1192, 171, "95% interval", "end", bold=True)
    for tick in range(start, end+1):
        px = x(tick*step)
        text(px, 171, f"{tick*step:g}", "middle")
        color = "#425970" if tick == 0 else "#d3dfe9"
        svg.append(f'<path d="M{px} 186V463" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
    for i, key in enumerate(keys):
        py = 222+60*i+26*(i//2)
        value, lower, upper = data[key]
        label = ("Gain vs constant", "Gain vs upper", "Margin vs constant", "Margin vs upper")[i]
        text(28, py+6, label, bold=i >= 2)
        color = "#176a78" if i < 2 else "#9c431b"
        svg.append(f'<path d="M{x(lower)} {py}H{x(upper)}" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
        svg.append(f'<circle cx="{x(value)}" cy="{py}" r="8" fill="{color}" stroke="white"/>')
        text(960, py+6, f"{value:+.3f}", "end", bold=True)
        text(1192, py+6, f"[{lower:+.3f}, {upper:+.3f}]", "end")

    text(28, 513, "Both margin intervals must lie entirely above zero to meet the stated goal.")
    text(28, 547, "Intervals account for four comparisons. The cutoff was frozen before the independent test.")
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("cut29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
