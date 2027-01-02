"""Show both group gains and their paired difference on a common scale."""
import math
from pathlib import Path


def plot(lines):
    rows = [r.split() for r in lines if r.startswith("mean ")]
    values = {r[1]: tuple(float(r[k])*1e6 for k in (2, 4, 5)) for r in rows if len(r) == 9}
    groups = next(r.split() for r in lines if r.startswith("groups "))
    pairs = next(r.split() for r in lines if r.startswith("pairs "))
    panels = [
        ("all", f"Before matching ({int(groups[1]):,} crossed upward and {int(groups[2]):,} stayed high)"),
        ("match", f"Wider comparison within 0.00005 ({int(pairs[2]):,} pairs)"),
        ("tight", f"Primary comparison within 0.00001 ({int(pairs[3]):,} pairs)"),
    ]
    data = [values[key+group] for key, _ in panels for group in ("LH", "HH", "D")]
    lo = min(0, min(v[1] for v in data))
    hi = max(0, max(v[2] for v in data))
    if not hi > lo:
        raise ValueError("expected distinct endpoints")
    unit = 10**math.floor(math.log10((hi-lo)/6))
    step = next(k*unit for k in (1, 2, 2.5, 5, 10) if hi-lo <= 8*k*unit)
    start, end = math.floor(lo/step), math.ceil(hi/step)

    def x(v):
        return round(302+530*(v/step-start)/(end-start), 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="922" viewBox="0 0 1220 922" role="img">',
           '<title>Weight comparison with and without matching on the current RMS gap</title>',
           '<desc>Gain for histories crossing upward, gain for histories staying high, and the difference '
           'between them. The same scale applies throughout. See tight29.txt for full results.</desc>',
           '<rect width="1220" height="922" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#17324d" font-size="18">']

    def text(px, py, label, anchor="start", size=18, bold=False):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}">{label}</text>')

    text(28, 46, "Does the advantage of the constant weight differ between groups?", size=30, bold=True)
    text(28, 83, "Gain is RMSE with the upper weight minus RMSE with the constant, in millionths of a correlation unit.")
    text(28, 112, "Positive gains favor the constant. A positive difference means its relative advantage is greater for crossings.")
    text(958, 156, "Estimate", "end", bold=True)
    text(1192, 156, "95% interval", "end", bold=True)
    for tick in range(start, end+1):
        text(x(tick*step), 156, f"{tick*step:g}", "middle")
    for j, (_, heading) in enumerate(panels):
        y = 201+218*j
        text(28, y, heading, size=21, bold=True)
        for tick in range(start, end+1):
            color = "#425970" if tick == 0 else "#d3dfe9"
            svg.append(f'<path d="M{x(tick*step)} {y+18}V{y+166}" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
        for i, label in enumerate(("Crossed upward", "Stayed high", "Difference")):
            estimate, lower, upper = data[3*j+i]
            py = y+43+49*i
            color = ("#006f68", "#a84419", "#17324d")[i]
            text(28, py+6, label, bold=i == 2)
            svg.append(f'<path d="M{x(lower)} {py}H{x(upper)}" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
            svg.append(f'<circle cx="{x(estimate)}" cy="{py}" r="7" fill="{color}" stroke="white"/>')
            text(958, py+6, f"{estimate:+.3f}", "end", bold=i == 2)
            text(1192, py+6, f"[{lower:+.3f}, {upper:+.3f}]", "end")

    text(28, 858, "All scores use shift 0.50. The group labels also use the gap at shift 0.45. The cutoff is 0.580.")
    text(28, 889, "Intervals account for 341 comparisons across 256 independent pools. The tight sample is primary.")
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("tight29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
