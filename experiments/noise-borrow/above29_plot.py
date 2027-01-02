"""Plot group differences and their contributions on separate scales."""
import math
from pathlib import Path


def plot(lines):
    rows = [r.split() for r in lines if r.startswith("mean ")]
    values = {r[1]: tuple(float(r[k])*1e6 for k in (2, 4, 5)) for r in rows if len(r) == 9}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="805" viewBox="0 0 1220 805" role="img">',
           '<title>Comparing the upper and constant weights on shared histories</title>',
           '<desc>Differences in RMSE within groups, then contributions to the pooled difference at 0.50. '
           'The two panels use different scales. Full estimates in above29.txt.</desc>',
           '<rect width="1220" height="805" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#17324d" font-size="18">']

    def text(x, y, label, anchor="start", size=18, bold=False):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}">{label}</text>')

    def panel(y, heading, labels, keys):
        data = [values[key] for key in keys]
        lo = min(0, min(v[1] for v in data))
        hi = max(0, max(v[2] for v in data))
        if not hi > lo:
            raise ValueError("expected distinct endpoints")
        unit = 10**math.floor(math.log10((hi-lo)/6))
        step = next(k*unit for k in (1, 2, 2.5, 5, 10) if hi-lo <= 8*k*unit)
        start, end = math.floor(lo/step), math.ceil(hi/step)

        def x(v):
            return round(302+530*(v/step-start)/(end-start), 2)

        text(28, y, heading, size=22, bold=True)
        text(974, y+42, "Estimate", "end", bold=True)
        text(1192, y+42, "95% interval", "end", bold=True)
        for tick in range(start, end+1):
            px = x(tick*step)
            text(px, y+42, f"{tick*step:g}", "middle")
            color = "#425970" if tick == 0 else "#d3dfe9"
            svg.append(f'<path d="M{px} {y+57}V{y+212}" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
        for i, (label, (estimate, lower, upper)) in enumerate(zip(labels, data)):
            py = y+82+i*52
            color = "#006f68" if estimate < 0 else "#a84419"
            text(28, py+6, label)
            svg.append(f'<path d="M{x(lower)} {py}H{x(upper)}" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
            svg.append(f'<circle cx="{x(estimate)}" cy="{py}" r="7" fill="{color}" stroke="white"/>')
            text(974, py+6, f"{estimate:+.3f}", "end", bold=True)
            text(1192, py+6, f"[{lower:+.3f}, {upper:+.3f}]", "end")

    text(28, 46, "Which weight works better above 0.580?", size=31, bold=True)
    text(28, 84, "Negative values favor the upper weight. Positive values favor the constant.")
    text(28, 112, "Differences in RMSE are in millionths of a correlation unit. Each panel has its own scale.")
    panel(174, "Difference within each group",
          ["Stayed high at 0.45", "Stayed high at 0.50", "Crossed up at 0.50"],
          ["HH45", "HH50", "LH50"])
    panel(467, "Contributions to the overall difference at 0.50",
          ["Stayed high", "Crossed up", "Overall difference"],
          ["partHH50", "partLH50", "ALL50"])
    text(28, 735, "Both rules use the same weight below 0.580. Those histories contribute zero to the overall difference.")
    text(28, 766, "Intervals account for all 403 comparisons. The upper group includes exact ties at 0.580.")
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("above29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
