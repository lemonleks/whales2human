"""Reproduce the nine observations in coverage.md in a fresh scratch directory."""

import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

core, dia, sheets, tags, clall = map(Path, sys.argv[1:])
versions = {
    "original": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "clicks": "58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071",
    "both": "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4",
    "exact": "d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f",
}
old = Path("old/experiments")
recent = Path("recent/experiments")


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def check_inputs():
    required = {
        line.split()[1]
        for line in (recent / "heard-call.sha256").read_text().splitlines()
        if " S06/" in line
    }
    required.update(
        "S06/" + name
        for name in ["sw15_061aprh10.mat", "sw15_061cprh10.mat", "sw15_090cprh10.mat"]
    )
    pins = {
        line.split()[1]: line.split()[0]
        for line in (recent / "inputs.sha256").read_text().splitlines()
        if " S06/" in line
    }
    for name in sorted(required):
        path = tags / Path(name).name
        if digest(path) != pins[name]:
            raise ValueError(f"Wrong S06 version for {name}")
    assert (
        digest(clall)
        == "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    )
    assert (
        digest(dia)
        == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    )


def replace(p, a, b):
    s = p.read_text()
    if a not in s:
        raise ValueError(f"Missing pin in {p}")
    p.write_text(s.replace(a, b))


def run(key, path, *args, rc=0):
    proc = subprocess.run(
        [sys.executable, "-I", path, *args], capture_output=True, check=False
    )
    (dest / f"{key}.out").write_bytes(proc.stdout)
    (dest / f"{key}.err").write_bytes(proc.stderr)
    if proc.returncode != rc:
        raise RuntimeError(
            f"{key} exited {proc.returncode}: {proc.stderr.decode()[-800:]}"
        )
    return proc.stdout.decode().splitlines()


def show(key, lines, *prefixes):
    chosen = [s.strip() for s in lines if s.strip().startswith(prefixes)]
    if not chosen:
        raise ValueError(key)
    for line in chosen:
        print(key, line)


def approach():
    root = dest / "sheets"
    names = [
        line.split()[1]
        for line in (old / "inputs.sha256").read_text().splitlines()
        if " S04/" in line and line.endswith(".xls")
    ]
    assert len(names) == 27
    manifest = ""
    for name in sorted(names + ["S01/sperm-whale-dialogues.csv", "S19A/retag.csv"]):
        file = root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.symlink_to(
            {"S01": dia, "S19A": raw}.get(file.parent.name, sheets / file.name)
        )
        manifest += digest(file) + "  " + name + "\n"
    script = dest / "approach.py"
    shutil.copyfile(old / "approach_independent.py", script)
    pin = "0ffed659c1fe896548dd6ad4bfeab11a5e5447314655bfeb9486380be07d6750"
    new = sha256(manifest.encode()).hexdigest()
    if version == "original":
        assert new == pin
    replace(script, pin, new)
    lines = run(151, script, root)
    print(151, len(lines), digest(dest / "151.out"))


def history():
    # The original input validator must reject changed bytes. Never use --fetch.
    bad = version != "original"
    lines = run(
        315,
        old / "descent-coordination/inputs.py",
        data,
        "--sources",
        "S19A",
        rc=int(bad),
    )
    assert lines[-1] == f"{int(not bad)}/1 files passed SHA-256"
    if bad:
        assert any("unexpected size or checksum" in s for s in lines)
    print(315, lines[-1])
    script = dest / "april/next_role_april.py"
    script.parent.mkdir()
    for p in old.glob("next_role*.py"):
        shutil.copyfile(p, script.parent / p.name)
    replace(script, versions["original"], digest(raw))
    obj = json.loads(run(758, script, dia, raw)[-1])
    assert obj["evidence"].pop("s22Sha256") == digest(raw)
    print(
        758,
        "JSON excluding evidence.s22Sha256",
        sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest(),
    )


def prepare():
    # Only alter copies. Re-pin the two manifests whose own hashes are checked.
    for p in [
        exp / "inputs.sha256",
        exp / "heard-call.sha256",
        exp / "same-call/inputs.sha256",
        exp / "partner-coda-first-click/lib.py",
        exp / "paired-cue-credit-pace/score.py",
        exp / "third-listener-depth/score.py",
    ]:
        replace(p, versions["original"], digest(raw))
    for target, manifest in [
        ("first-turn-time/inputs.txt", "inputs.sha256"),
        ("magnetic-twist/score.py", "heard-call.sha256"),
    ]:
        replace(exp / target, digest(recent / manifest), digest(exp / manifest))
    # Keep the pre-existing sample guard, with version-specific observed counts.
    counts = {
        "original": [2452, 84, 34, 20, 17],
        "clicks": [2452, 88, 35, 20, 17],
        "both": [2475, 95, 36, 21, 18],
        "exact": [2475, 95, 36, 21, 18],
    }
    replace(
        exp / "overlap-background/score.py",
        "[\n        2452,\n        84,\n        34,\n        20,\n        17,\n    ]",
        str(counts[version]),
    )


def diagnostics():
    show(
        28,
        run(28, exp / "first-turn-time/first.py", raw, tags),
        "tags ",
        "published routine ",
    )
    show(51, run(51, exp / "magnetic-twist/score.py", data), "all ")
    show(64, run(64, exp / "overlap-background/score.py", data), "total ", "advantage ")
    show(
        67, run(67, exp / "paired-cue-credit-pace/check.py", raw), "stable improvement"
    )
    show(109, run(109, exp / "surface-to-search/audit.py", raw, clall, tags), "linked ")
    show(
        119, run(119, exp / "third-listener-depth/posthoc.py", raw, tags), "leave out "
    )
    # Also test the regenerated links rather than relying solely on the historical ones.
    links = dest / "tools/coda-pairs.csv"
    previous = digest(links)
    shutil.copyfile(core / "linked" / version / "tools/coda-pairs.csv", links)
    replace(exp / "paired-cue-credit-pace/score.py", previous, digest(links))
    show(
        "67-relinked",
        run("67-relinked", exp / "paired-cue-credit-pace/check.py", raw),
        "stable improvement",
    )


check_inputs()
for version, pin in versions.items():
    print(version, flush=True)
    dest = Path.cwd() / version
    shutil.copytree("recent", dest)
    exp = dest / "experiments"
    data = dest / "data"
    data.mkdir()
    raw = core / "inputs" / version / "S19A.csv"
    assert digest(raw) == pin
    (data / "S19A").mkdir()
    for name in ["s.csv", "retag.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"]:
        (data / name).symlink_to(raw)
    (data / "S06").symlink_to(tags)
    for f in tags.glob("*.mat"):
        (data / f.name).symlink_to(f)
    prepare()
    approach()
    history()
    diagnostics()
