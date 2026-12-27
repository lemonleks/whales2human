"""What each neighbour did after a buzz: writes towards-ways.csv, one line for each of the 808 cases of towards.py

    python3 towards_ways.py OUT FOLDER     as for towards.py. Needs buzzes.csv for the names, the links and what the readers say"""

import csv
import sys

import numpy as np

import towards

HERE = towards.HERE


def main(out, folder):
    _, _, cases = towards.read(out, folder, True)
    names = {}
    for r in csv.DictReader(open(HERE / "buzzes.csv")):
        names.setdefault((r["recorder"], r["buzz"].split("_")[1], r["whale"]), []).append((float(r["buzz"].split("_")[2]), r))
    rows = []
    for c in cases:
        apart, buzz = min(((abs(t - c["t"]), r) for t, r in names[c["day"].split()[0], c["recording"], c["a"]]), key=lambda q: q[0])
        assert apart < .02, (c, apart)
        sign = np.sign(c["side"])
        rows.append(dict(
            buzz=buzz["buzz"], start_utc=buzz["start_utc"], place=buzz["place"], a=c["a"], b=c["b"], a_minus_b_deg=f"{c['side']:.0f}", metres=f"{c['metres']:.0f}" if c["sure"] else "",
            both_say_buzz=buzz["both_say_buzz"], a_stops=buzz["usual_clicks_stop"], first_heard="yes" if c["first"] else "no", before_deg_min=f"{sign * c['one']:.2f}", after_deg_min=f"{sign * c['two']:.2f}",
            had_it_turned_deg_min=f"{sign * c['turned']:.2f}", recording=buzz["recording"], second=buzz["second_in_recording"]))
    rows.sort(key=lambda r: (float(r["metres"] or 1e9), r["buzz"], r["b"]))
    with open(HERE / "towards-ways.csv", "w", newline="") as f:
        o = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        o.writeheader()
        o.writerows(rows)
    near = [r for r in rows if r["metres"]]
    print(f"{len(rows)} cases, {len({r['buzz'] for r in rows})} buzzes. Distance between the two known in {len(near)}: {sum(float(r['metres']) <= 1000 for r in near)} up to 1,000 m, {sum(float(r['metres']) <= 500 for r in near)} up to 500 m, nearest {near[0]['metres']} m")
    k = [r for r in near if float(r["metres"]) <= 1000]
    print(f"Up to 1,000 m: a buzz for both readers {sum(r['both_say_buzz'] == 'yes' for r in k)}, and A's usual clicks stop {sum(r['both_say_buzz'] == 'yes' and r['a_stops'] == 'yes' for r in k)}. Up to 500 m {sum(r['both_say_buzz'] == 'yes' for r in k if float(r['metres']) <= 500)} and {sum(r['both_say_buzz'] == 'yes' and r['a_stops'] == 'yes' for r in k if float(r['metres']) <= 500)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
