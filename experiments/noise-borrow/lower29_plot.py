"""Draw the paired gains and changes using the lower29 summary."""
import math
from pathlib import Path


def plot(lines):
    panels = ["E45", "E50", "M45", "M50", "S", "C", "R"]
    titles = ["Separate at 0.45", "Separate at 0.50", "Shared at 0.45", "Shared at 0.50",
              "Separate change", "Shared change", "Separate minus shared"]
    rows = [line.split() for line in lines if line.startswith("mean ") and ":" in line]
    if [r[1] for r in rows] != [p+":"+q for p in panels for q in ("P-L", "B-L")]:
        raise ValueError("expected both mean comparisons for all seven panels")
    data = [tuple(float(r[j])*1e6 for j in (2, 4, 5)) for r in rows]
    low, high = min(0, min(r[1] for r in data)), max(0, max(r[2] for r in data))
    if not high > low:
        raise ValueError("expected distinct endpoints")
    step = 10**math.floor(math.log10((high-low)/6))
    step *= next(k for k in (1, 2, 2.5, 5, 10) if high-low <= 8*step*k)
    start, end = math.floor(low/step), math.ceil(high/step)

    def x(value):
        return round(315+535*(value/step-start)/(end-start), 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1210" height="856" viewBox="0 0 1210 856" role="img">',
           '<title>Changing only the lower weight at two shifts</title>',
           '<desc>Mean gains over a constant and over the full rule, then changes between shifts. '
           'Intervals are simultaneous over 434 comparisons. See lower29.txt for all estimates.</desc>',
           '<rect width="1210" height="856" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#193551" font-size="18">']

    def text(px, py, value, anchor="start", size=18, bold=False):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}">{value}</text>')

    text(28, 43, "Changing only the lower weight", size=30, bold=True)
    text(28, 77, "L changes the lower weight only. P keeps the constant. B changes both weights.")
    text(28, 105, "Positive gains favor L. All differences in RMSE are in millionths of a correlation unit.")
    text(28, 151, "Gain by population", bold=True)
    text(974, 151, "Estimate", "end", bold=True)
    text(1184, 151, "95% interval", "end", bold=True)
    text(28, 506, "Change in gain from 0.45 to 0.50 and the difference between changes", size=20, bold=True)
    for top, bottom in ((166, 461), (528, 746)):
        for tick in range(start, end+1):
            px = x(tick*step)
            color = "#465d75" if tick == 0 else "#d5e1ec"
            svg.append(f'<path d="M{px} {top}V{bottom}" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
            text(px, 151 if top == 166 else 775, f"{tick*step:g}", "middle")
    for i, (estimate, lo, hi) in enumerate(data):
        j, k = divmod(i, 2)
        y = (185+76*j if j < 4 else 547+76*(j-4))+30*k
        if k == 0:
            text(28, y+21, titles[j], size=17, bold=True)
        text(257, y+6, ("P - L", "B - L")[k], "middle")
        color = ("#006c6b", "#ad471a")[k]
        svg.append(f'<path d="M{x(lo)} {y}H{x(hi)}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
        svg.append(f'<circle cx="{x(estimate)}" cy="{y}" r="5" fill="{color}"/>')
        text(974, y+6, f"{estimate:+.3f}", "end")
        text(1184, y+6, f"[{lo:+.3f}, {hi:+.3f}]", "end")
    text(28, 817, "Shared histories pass both screens at both shifts. Each interval accounts for 434 comparisons.")
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("lower29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
