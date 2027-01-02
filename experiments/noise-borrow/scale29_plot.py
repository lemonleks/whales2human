"""Plot the four group contrasts and their paired changes on separate axes."""
import math
from pathlib import Path


def plot(lines):
    rows = [r.split() for r in lines if r.startswith("mean ")]
    values = {r[1]: tuple(float(r[k])*1e6 for k in (2, 4, 5)) for r in rows if len(r) == 9}
    pairs = next(int(r.split()[2]) for r in lines if r.startswith("pairs "))
    panels = [
        (f"Difference in gains across {pairs:,} matched pairs", [
            ("ownD", "Original scales"),
            ("mixD", "Balanced scales"),
            ("swapD", "Exchanged scales"),
            ("centerD", "Changed center only"),
        ]),
        ("Changes in that difference (expanded scale)", [
            ("effect", "Balanced minus original"),
            ("exchange", "Exchange minus original"),
            ("centers", "Center minus original"),
            ("endpoint", "Exchange minus center"),
        ]),
    ]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="908" viewBox="0 0 1220 908" role="img">',
           '<title>Noise scale and the difference in gains between matched groups</title>',
           '<desc>Crossings minus histories that stayed high, followed by changes in this difference. '
           'The second panel has its own scale. See scale29.txt for the complete results.</desc>',
           '<rect width="1220" height="908" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#17324d" font-size="18">']

    def text(px, py, label, anchor="start", size=18, bold=False):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}">{label}</text>')

    text(28, 46, "Does balancing noise scales change the gap between groups?", size=30, bold=True)
    text(28, 83, "Gain is RMSE with the upper weight minus RMSE with the constant, in millionths of a correlation unit.")
    text(28, 112, "A positive difference means the constant does relatively better on crossings than on histories that stayed high.")
    for j, (heading, panel) in enumerate(panels):
        data = [values[key] for key, _ in panel]
        lo = min(0, min(v[1] for v in data))
        hi = max(0, max(v[2] for v in data))
        if not hi > lo:
            raise ValueError("expected distinct endpoints")
        unit = 10**math.floor(math.log10((hi-lo)/6))
        step = next(k*unit for k in (1, 2, 2.5, 5, 10) if hi-lo <= 8*k*unit)
        start, end = math.floor(lo/step), math.ceil(hi/step)

        def x(v):
            return round(302+530*(v/step-start)/(end-start), 2)

        y = 165+320*j
        text(28, y, heading, size=22, bold=True)
        text(958, y+40, "Estimate", "end", bold=True)
        text(1192, y+40, "95% interval", "end", bold=True)
        for tick in range(start, end+1):
            text(x(tick*step), y+40, f"{tick*step:g}", "middle")
            color = "#425970" if tick == 0 else "#d3dfe9"
            svg.append(f'<path d="M{x(tick*step)} {y+56}V{y+258}" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
        for i, (key, label) in enumerate(panel):
            estimate, lower, upper = values[key]
            py = y+79+52*i
            primary = key == "effect"
            color = "#a84419" if primary else ("#006f68", "#17324d")[j]
            text(28, py+6, label, bold=primary)
            svg.append(f'<path d="M{x(lower)} {py}H{x(upper)}" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
            svg.append(f'<circle cx="{x(estimate)}" cy="{py}" r="7" fill="{color}" stroke="white"/>')
            text(958, py+6, f"{estimate:+.3f}", "end", bold=primary)
            text(1192, py+6, f"[{lower:+.3f}, {upper:+.3f}]", "end")

    text(28, 806, "Balancing gives each partner both scales and averages squared errors before taking the square root.")
    text(28, 838, "The last two rows split the full exchange into a change of center and a change of starting sample.")
    text(28, 870, "Intervals account for 498 comparisons across 256 independent pools. All scores use shift 0.50.")
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("scale29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
