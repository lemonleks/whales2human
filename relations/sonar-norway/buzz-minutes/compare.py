"""Join the two public releases for the affected tags; print only discrepancies.

Usage: python compare.py Supplementary_data.Rdata mtabs.rd > minutes.csv
Dependencies: pyreadr and pandas. Input links are on the offer page.
"""

import hashlib
import sys

import pandas as pd
import pyreadr


def load(path, sha256):
    with open(path, "rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != sha256:
            raise SystemExit(f"Wrong input version: {path}")
    return pyreadr.read_r(path)


def compare(paper_path, osf_path):
    source = load(paper_path, "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    osf = load(osf_path, "d400813cf6e4485c13ea6d9cfe15bb9f378a61cecac0a6ea0d19752641bfb0fe")["mtab"]
    paper = source["mtab"]
    forage = paper.state.isin({"Descent", "LRS", "Ascent"})
    paper = pd.DataFrame({
        "utc_minute": pd.to_datetime(paper.datetime, utc=True).dt.floor("min"),
        "paper_tag": paper.ind,
        "BUZZ_pres": paper.BUZZ_pres,
        "state_paper": paper.state,
        "enters_exposure_model": forage & source["fitBool_exposures"].iloc[:, 0],
        "enters_baseline": forage & source["fitBool_baseline"].iloc[:, 0],
    })
    joined = []
    # UTC tag-on minutes from Wensveen et al. Table 1. The depth traces
    # agree at zero minute lag, including the OSF composite sw19_255ab.
    for tag, osf_tag, tag_on in (
        ("sw19_244a", "sw19_244a", "2019-09-01 19:20"),
        ("sw19_255b", "sw19_255ab", "2019-09-12 07:11"),
    ):
        rows = osf.loc[osf.ind.eq(osf_tag)]
        other = pd.DataFrame({
            "utc_minute": pd.Timestamp(tag_on, tz="UTC") + pd.to_timedelta(rows.sfromtot // 60, unit="min"),
            "osf_tag": osf_tag,
            "nBUZZ": rows.nBUZZ,
            "state_osf": rows.state,
            "session_osf": rows.Session,
        })
        joined.append(paper.loc[paper.paper_tag.eq(tag)].merge(other, on="utc_minute", validate="one_to_one"))
    minutes = pd.concat(joined, ignore_index=True)
    columns = ["utc_minute", "paper_tag", "osf_tag", "BUZZ_pres", "nBUZZ", "state_paper",
               "state_osf", "enters_exposure_model", "enters_baseline", "session_osf"]
    different = minutes.loc[minutes.BUZZ_pres.eq(0) & minutes.nBUZZ.gt(0), columns].sort_values("utc_minute")
    different[["BUZZ_pres", "nBUZZ"]] = different[["BUZZ_pres", "nBUZZ"]].astype(int)
    return different


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python compare.py Supplementary_data.Rdata mtabs.rd")
    compare(*sys.argv[1:]).to_csv(sys.stdout, index=False, date_format="%Y-%m-%dT%H:%M:00Z")
