"""Self-test of run.py and check.py on invented rows. No published table is read. Started by `run.py --self-test`."""
import csv, json, shutil, sys, tempfile
from pathlib import Path

import check
import run


def invented(path):
    """Five days of invented codas, one of them in June 1992 with gaps in steps of 12.5 ms."""
    rows = []
    for k, d in enumerate(["1985-03-01", "1985-03-02", "1987-05-01", "1992-06-24", "1995-01-09"]):
        for i in range(8):
            gap = [0.150, 0.165, 0.175] if d.startswith("1992") else [0.1512 + i / 10000, 0.1663, 0.1741]
            rows.append([str(100 * k + i), d, "3", f"{sum(gap):.6f}", *map(str, gap)])
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["coda_number", "date", "nclicks", "duration", "ICI1", "ICI2", "ICI3"])
        w.writerows(rows)


def main():
    work = Path(tempfile.mkdtemp()).resolve()
    try:
        source = work / "source"
        source.mkdir()
        for role in run.FILES:
            if role == "S02":
                invented(source / "S02.csv")
            else:
                (source / f"{role}.csv").write_text(f"invented {role}\n")
        files = {role: source / f"{role}.csv" for role in run.FILES}
        times = source / "times.csv"
        times.write_text("row,coda_number,time\n" + "".join(f"{n},{c},x\n" for n, c in ((1, 0), (25, 300), (33, 400))))
        for kind in run.FIRST_FIVE:
            run.table(work, kind, files, times)
        check.check_tables(work / "in")
        assert len(run.coarse.read(work / "in" / "without" / "pacific_coda_data.csv")[1]) == 32
        assert [r["row"] for r in check.table(work / "in" / "without" / "times.csv")] == ["1", "25"]
        # the child process gives a changed table the published hash and size
        program = work / "probe.py"
        program.write_text("import hashlib, os, sys\np = sys.argv[1]\nprint(hashlib.sha256(open(p, 'rb').read()).hexdigest(), os.stat(p).st_size)\n")
        seen = []
        for kind in ("plain", "without"):
            (work / "log").write_text("")
            r = run.subprocess.run([sys.executable, "-P", str(run.ROOT / "tools" / "rerun.py"), "--child", str(work / "log"), str(work / f"{kind}.hashes"),
                                    str(program), str(work / "in" / kind / "pacific_coda_data.csv")], capture_output=True, text=True, check=True)
            seen.append(r.stdout)
        assert seen[0] == seen[1], "the hash of a copy is not masked"
        # reading
        a = {"verdict": "SUPPORTED", "specs.P1.mean_stat": 0.2, "specs.P1.p_val": 0.004, "specs.P1.units": 7, "specs.P1.pos_units": 5, "specs.P1.ci95.0": 0.1}
        b = {"verdict": "NOT_SUPPORTED", "specs.P1.mean_stat": -0.01, "specs.P1.p_val": 0.03, "specs.P1.units": 6, "specs.P1.pos_units": 3, "specs.P1.ci95.0": -0.1}
        assert sorted(w for _, w in run.compare(a, b, [0.01])) == ["limit 0.01", "number", "number", "number", "sign", "verdict"]
        assert run.moves("specs.P1.mean_stat", 0.2, None, [0.01]) == ["gone"] and run.moves("specs.P1.mean_stat", 0.2, 0.2, [0.01]) == []
        assert run.limits('ok = p["p_val"] < 0.01 and g["p_day"] <= 0.025\nassert r["p_val"] > 0.10') == [0.01, 0.025]
        # classes on invented outputs of one study
        study = run.SMALL[0]
        said = run.published(study)
        other = "SUPPORTED" if said != "SUPPORTED" else "NOT_SUPPORTED"
        for name, on_without, on_sham, want in (("one", other, said, "1"), ("two", other, other, "2"), ("number", said, said, "3")):
            folder = work / name
            for kind in run.FIRST_FIVE:
                verdict = on_without if kind == "without" else on_sham if kind.startswith("sham") else said
                out = {"verdict": verdict, "specs": {"P1": {"mean_stat": 0.3 if kind == "without" else 0.2}}}
                record = folder / "runs" / study / f"{kind}.json"
                record.parent.mkdir(parents=True, exist_ok=True)
                record.write_text(json.dumps(dict(study=study, kind=kind, steps=[dict(program="score.py", code=0)], files={"score.json": json.dumps(out)})))
            rows, group, _ = run.read_json(folder, study)
            assert group == want, (name, group)
            table = folder / "t.csv"
            with open(table, "w", newline="") as f:
                w = csv.DictWriter(f, ("study", "statistic", *run.FIRST_FIVE, "moves", "same_on_shams", "class"))
                w.writeheader()
                w.writerows(rows)
            check.check_numbers(folder, table)
        # every study has its commands and every program exists
        for s in run.SMALL + run.OTHER:
            for path, _ in run.commands(s):
                assert (run.ROOT / path).is_file(), path
        print(f"SELF_TEST_PASS: {len(run.SMALL) + len(run.OTHER)} studies, {sum(len(run.commands(s)) for s in run.SMALL + run.OTHER)} commands")
    finally:
        shutil.rmtree(work, ignore_errors=True)
