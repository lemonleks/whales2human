"""T-5551. Field coverage and catch/echo distributions. Print aggregates only."""
from datetime import datetime, timedelta, timezone
from itertools import combinations
from pathlib import Path
import math
import re
import subprocess
import sys

import numpy as np
import pandas as pd
import pyreadr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import field


def azores(folder):
    path = folder / "azores_derived_buzz_metrics.csv"
    field.pin(path, "bfac88cba63c22ed8709d9fe3333124345422b92bb9f232a2656126df88e2fb1")
    a = pd.read_csv(path).sort_values(["dive_no", "buzz_no_in_dive"])
    count = a.prey_echo_count
    print("Azores windows, dives, sum, zeros", len(a), a.dive_no.nunique(),
          count.sum(), (count == 0).sum())
    for name in ["prey_echo_count", "nearest_prey_range_m", "mean_prey_depth_m"]:
        x = a[name].dropna()
        if name != "prey_echo_count":
            assert (a[name].notna() == (count > 0)).all()
        print(name, len(x), *(f"{v:.6f}" for v in [x.min(), x.median(), x.max()]))
    print("dive windows echoes-known possible-neighbours complete hit all-pairs hit")
    for band in [100, 50, 200]:
        scores, totals = [], np.zeros(7, dtype=int)
        for dive, g in a.groupby("dive_no"):
            ids = g.buzz_no_in_dive.to_numpy()
            assert np.all(np.diff(ids) == 1)
            z = g.mean_prey_depth_m.to_numpy()
            pairs = [(i, j, abs(x-y) <= band) for (i,x),(j,y) in
                     combinations(enumerate(z),2) if math.isfinite(x+y)]
            all_hits = [v for i,j,v in pairs]
            adj = [v for i,j,v in pairs if j == i+1]
            row = [len(g), np.isfinite(z).sum(), len(g)-1, len(adj), sum(adj),
                   len(pairs), sum(all_hits)]
            if band == 100:
                print(dive, *row)
            totals += np.asarray(row, int)
            if adj:
                scores.append([np.mean(adj), np.mean(all_hits)])
        v = np.array(scores)
        dif = v[:,0]-v[:,1]
        leave = (dif.sum()-dif)/(len(dif)-1)
        print("totals", band, *totals)
        print("matched dives, positive, adjacent, all, difference, omission range",
              len(v), (dif > 0).sum(), *("%.8f" % n for n in
              [*v.mean(0), dif.mean(), min(leave), max(leave)]))


def lines(path, digest):
    field.pin(path, digest)
    return subprocess.check_output(["pdftotext","-layout",str(path),"-"]).decode().splitlines()


def anchors(folder):
    # Read public deployment anchors for the location screen. No tracks inferred.
    text = lines(folder/"tag.pdf",
                 "204ab773f3a29f212563e7c801afc54b4640a433c03f39f147d762a3b3a0ec07")
    tags = {}
    for i, line in enumerate(text):
        row = line.split()
        if not row or row[0].lower() not in field.GROUP or "˚" not in line:
            continue
        def coord(s):
            deg, minutes = s[:-1].split("˚")
            return float(deg) + float(minutes)/60
        start = text[i+1].split()
        t = datetime.strptime(row[2]+" "+start[0], "%d/%m/%Y %H:%M:%S")
        tags[row[0].lower()] = (t, coord(row[3]), coord(start[1]))
    assert len(tags) == 9
    return tags


def trawls(folder):
    rows = lines(folder/"egga.pdf",
                 "2022156bee264737a3b55eb9d8a707b0bf3bdedee8c5bfb44d825a27ccc37e8c")
    stations = {}
    for line in rows:
        if not re.match(r"^\s*\d\d\.09\.2019\s+73\d{3}\s", line):
            continue
        parts = line.split()
        t, u = [datetime.strptime(parts[0]+" "+h, "%d.%m.%Y %H:%M")
                for h in re.findall(r"\d\d:\d\d", line)]
        if u < t:
            u += timedelta(days=1)
        assert t < u < t+timedelta(hours=1) and parts[1] not in stations
        stations[parts[1]] = (t, u, parts[2])
    assert len(stations) == 116
    gonatus = [line.split()[1:] for line in rows if line.strip().startswith("Gonatus ")]
    assert ["1", "99", "3"] in gonatus
    print("Egga rows, midwater, Gonatus table values", len(stations),
          sum(v[2]=="3535" for v in stations.values()), gonatus)
    return stations


def fish(folder, gear):
    path = folder / "redfish_station_data.rds"
    field.pin(path, "88d716d3ebfd1695c5718c1d4dada284c2f6eb7d3731b375faf942cfb4403f13")
    r = pyreadr.read_r(str(path))[None]
    r = r[(r.startyear == 2019) & r.month.isin([8,9])]
    group = r.groupby(["cruise", "serialnumber"], observed=True)
    for k in ["stationstartdate","stationstopdate","latitudestart","longitudestart",
              "bottomdepthstart","distance"]:
        assert r[k].notna().all() and (group[k].nunique() == 1).all()
    assert (group.commonname.nunique() == 3).all() and (group.size() == 3).all()
    assert r.biomass.notna().all() and (r.biomass >= 0).all()
    stations = group.first()
    stations["caught"] = group.biomass.sum() > 0
    stations = stations.reset_index()
    egga = stations[stations.cruise == "2019860"]
    for s in egga.itertuples():
        t, u, kind = gear[str(s.serialnumber)]
        assert kind != "3535" and t == s.stationstartdate.floor("min")
        assert u == s.stationstopdate.floor("min")
    print("bottom stations, cruises, Egga checked against UTC table",
          len(stations), stations.cruise.nunique(), len(egga))
    for lo, hi in zip([0,400,500,700,1000], [400,500,700,1000,np.inf]):
        e = egga[(egga.bottomdepthstart >= lo) & (egga.bottomdepthstart < hi)]
        print("Egga bottom depth interval, catch, sampled", lo, hi, e.caught.sum(), len(e))
    return stations


def ms(t):
    return round(t.replace(tzinfo=timezone.utc).timestamp()*1000)


def distance(tag, station):
    a, b, x, y = map(math.radians, [*tag[1:], station.latitudestart, station.longitudestart])
    h = math.sin((x-a)/2)**2 + math.cos(a)*math.cos(x)*math.sin((y-b)/2)**2
    return 12742*math.asin(math.sqrt(h))


def overlap(tags, rows, gear, stations):
    # Positive time overlap with a cue minute. Even a tow ending later is
    # allowed for this permissive screen. It is never used as a predictor.
    print("Norwegian 2019 cue rows", len(rows))
    for delta in [0,-120,120]:
        cue = rows.utc.to_numpy()+delta*field.M
        for kind in ["3535","3184"]:
            count, n = 0, 0
            for t, u, g in gear.values():
                if g != kind:
                    continue
                hit = (cue < ms(u)) & (cue+field.M > ms(t))
                count += int(hit.any())
                n += hit.sum()
            print("shift, gear, tows, row links", delta, kind, count, n)
    print("bottom screen by tag pair, distinct stations, positive catch, closest later deployment km")
    hits, positive, km, required = set(), set(), [], []
    for key, g in rows.groupby(rows.pair.map(lambda p: tuple(sorted(p.split("/"))))):
        recent = max(tags[t] for t in key)
        cue = g.utc.to_numpy()
        close, n = [], 0
        for s in stations.itertuples():
            start, end = ms(s.stationstartdate), ms(s.stationstopdate)
            ok = (cue < end) & (cue+field.M > start)
            if not ok.any():
                continue
            hits.add(s.Index)
            positive.update([s.Index] if s.caught else [])
            n += int(s.caught)
            d = distance(recent, s)
            close.append(d)
            km.append(d)
            seconds = (min(end, max(cue[ok])+field.M)-ms(recent[0]))/1000
            assert seconds > 0
            required.append((d - 1.852*s.distance - 10)*1000 / seconds)
        print(*key, len(close), n, "%.3f" % min(close) if close else "-")
    print("bottom distinct, positive, closest km, min speed for 10 km scenario m/s",
          len(hits), len(positive), "%.3f" % min(km), "%.3f" % min(required))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    azores(folder)
    gear = trawls(folder)
    stations = fish(folder, gear)
    tags = anchors(folder)
    d = field.observations(field.inputs(folder))
    overlap(tags, d[d.group >= 3], gear, stations)
