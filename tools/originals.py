"""Get the original files of a study, each checked by its SHA-256.

  python3 tools/originals.py get FOLDER WHAT [--most 200]    fetch into FOLDER every file that a list of this repository pins, under the names pinned there.
                                                             WHAT is a regular expression for the list or the name: experiments/duet, S06, 'S01|S19A'
                                                             Files over --most MB are only named. What is there already is not fetched again
  python3 tools/originals.py show WHAT                       the same files with their size and address, nothing is fetched
  python3 tools/originals.py add SHA256 URL                  fetch a file, compare it and add its address to the register

The register is originals.csv: SHA-256, bytes, how the address was checked, address. Where the owners give a link on a page, that is the page, a space and a pattern for the link.
The lists are the *.sha256 and inputs.tsv files. An address that no longer gives the pinned file is reported, and nothing is kept of it. Terms and credits of every source are in
SOURCES.md. Python 3.11 or later, standard library only."""

import argparse
import collections
import csv
import hashlib
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
REGISTER = pathlib.Path(__file__).resolve().with_name("originals.csv")
PIN = re.compile(r"^([0-9a-f]{64})[ \t]+\*?(\S+(?: \S+)*)", re.MULTILINE)  # two spaces or a tab end the name, some lists have more columns


def pinned(what):
    """{name: hash} for all lists and names that fit. A name that two lists give to different files goes into a folder of its list"""
    lists = sorted([*ROOT.rglob("*.sha256"), *ROOT.rglob("inputs.tsv")])
    found = collections.defaultdict(dict)
    for p in lists:
        for h, name in PIN.findall(p.read_text(encoding="utf-8", errors="replace")):
            name = re.sub(r"^(?:\$\{?\w+\}?/|\./|/)+", "", name)
            here = p.relative_to(ROOT).as_posix()
            if ".." not in name.split("/") and re.search(what, f"{here}: {name}"):
                found[name].setdefault(h, here)
    return {(name if len(hashes) == 1 else f"{pathlib.PurePath(here).stem}/{name}"): h for name, hashes in found.items() for h, here in hashes.items()}


def register():
    with REGISTER.open(encoding="utf-8") as f:
        return {r["sha256"]: r for r in csv.DictReader(f)}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def opened(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (whales2human)"}), timeout=120)


def fetch(url, path, most=1e6):
    """The SHA-256 and length of what the address gives. It lies beside `path` until the caller has compared it"""
    part, s = path.with_name(path.name + ".part"), hashlib.sha256()
    path.parent.mkdir(parents=True, exist_ok=True)
    page, _, pattern = url.partition(" ")
    if pattern:
        with opened(page) as r:
            link = re.search(pattern, r.read().decode("utf-8", "replace"))
        if not link:
            raise OSError("the link is gone from the page")
        url = link[0].replace("dl=0", "dl=1")  # Dropbox: the file and not its page
    with opened(url) as r:
        size = int(r.headers.get("Content-Length") or 0) / 1e6
        if size > most:
            raise OSError(f"{size:.0f} MB, not fetched")
        try:
            with part.open("wb") as f:
                while block := r.read(1 << 20):
                    f.write(block)
                    s.update(block)
        except BaseException:
            part.unlink()
            raise
    return part, s.hexdigest(), part.stat().st_size


def get(folder, what, most):
    known, have, bad = register(), {}, []
    names = pinned(what)
    if not names:
        sys.exit("no list and no name fits")
    for name, h in sorted(names.items(), key=lambda q: (q[1], q[0])):
        path, r = folder / name, known.get(h)
        if path.is_file() and digest(path) == h:
            have[h] = path
        elif h in have:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.unlink(missing_ok=True)
            path.hardlink_to(have[h])  # one file under several names
        elif not r:
            bad.append(f"no address known   {name}")
        elif float(r["bytes"] or 0) > most * 1e6:
            bad.append(f"{int(r['bytes']) / 1e6:.0f} MB, not fetched   {name}   {r['url']}")
        else:
            try:
                part, seen, _ = fetch(r["url"], path, most)
            except OSError as e:
                bad.append(f"{e}   {name}   {r['url']}")
                continue
            if seen == h:
                have[h] = part.replace(path)
                print(name, flush=True)
            else:
                part.unlink()
                bad.append(f"another file now   {name}   {r['url']}")
    print(f"{len(names) - len(bad)} of {len(names)} files are in {folder}")
    if bad:
        sys.exit("\n".join(bad))


def show(what):
    known = register()
    for name, h in sorted(pinned(what).items()):
        r = known.get(h)
        size = f"{int(r['bytes']) / 1e6:.1f} MB" if r and r["bytes"] else "size not known"
        print(f"{name}   {size}   {r['url']}" if r else f"{name}   no address known")


def add(h, url):
    if h in register():
        sys.exit("the register has this file")
    part, seen, size = fetch(url, REGISTER.with_name(h))
    part.unlink()
    if seen != h:
        sys.exit(f"the address gives another file: {seen}")
    with REGISTER.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerow([h, size, "fetched", url])


if __name__ == "__main__":
    if sys.argv[1:2] == ["get"]:
        a = argparse.ArgumentParser()
        a.add_argument("folder", type=pathlib.Path)
        a.add_argument("what")
        a.add_argument("--most", type=float, default=200)
        a = a.parse_args(sys.argv[2:])
        get(a.folder, a.what, a.most)
    elif sys.argv[1:2] == ["show"] and len(sys.argv) == 3:
        show(sys.argv[2])
    elif sys.argv[1:2] == ["add"] and len(sys.argv) == 4:
        add(*sys.argv[2:])
    else:
        sys.exit(__doc__)
