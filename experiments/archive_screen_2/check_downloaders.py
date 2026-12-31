"""Offline check that the downloaders of this screen never replace a file they did not verify.

Usage: python3 -I experiments/archive_screen_2/check_downloaders.py

Uses temporary folders and a stand-in for the network, so nothing is downloaded.
For each narwhal script: (1) an unrelated file of the same name stays byte-identical and
stops the script before any request, (2) a verified file is reused without a
request, (3) a file that appears during the download is kept, (4) a missing file
is fetched, (5) a download with a wrong MD5 leaves nothing behind, (6) all this
also works where hard links are not supported, and (7) with two names a wrong
second file stops the script before the first is fetched. For beluga_heads.py:
an unrelated journal.txt is kept.
"""
import contextlib
import hashlib
import importlib.util
import io
import itertools
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GOOD, OTHER = b"expected contents\n", b"# my own project notes\n"
MD5 = hashlib.md5(GOOD).hexdigest()


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def no_links(*a, **k):
    raise OSError(45, "Operation not supported")


def run(mod, name, d, body=GOOD, during=None, links=True):
    """Run one downloader on one file; return (exit message or None, requests made)."""
    calls = []

    def urlopen(req, timeout=None):
        calls.append(req.full_url)
        if during is not None:
            with open(os.path.join(d, name), "wb") as f:
                f.write(during)
        return io.BytesIO(body)

    old = mod.urllib.request.urlopen, sys.argv, os.link
    mod.urllib.request.urlopen, sys.argv = urlopen, ["x", d]
    if not links:
        os.link = no_links
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.fetch(d) if hasattr(mod, "fetch") else mod.main()
        return None, len(calls)
    except SystemExit as e:
        return str(e.code), len(calls)
    finally:
        mod.urllib.request.urlopen, sys.argv, os.link = old


def main():
    bad = 0
    for script, name in (("narwhal_pairs", "README.md"), ("fetch_narwhal", "Thora_FS.txt")):
        mod = load(script)
        mod.FILES = {name: MD5} if isinstance(mod.FILES, dict) else [(name, 1, MD5)]
        for links, (label, before, during, body, stops, requests, after) in itertools.product((True, False), (
                ("unrelated file present", OTHER, None, GOOD, True, 0, OTHER),
                ("verified file present", GOOD, None, GOOD, False, 0, GOOD),
                ("other file appears during download", None, OTHER, GOOD, True, 1, OTHER),
                ("same file appears during download", None, GOOD, GOOD, False, 1, GOOD),
                ("file missing", None, None, GOOD, False, 1, GOOD),
                ("download has a wrong MD5", None, None, b"damaged", True, 1, None))):
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, name)
                if before is not None:
                    with open(p, "wb") as f:
                        f.write(before)
                msg, n = run(mod, name, d, body, during, links)
                left = sorted(os.listdir(d))
                got = None
                if os.path.exists(p):
                    with open(p, "rb") as f:
                        got = f.read()
                ok = ((msg is not None) == stops and n == requests and got == after
                      and left == ([name] if after is not None else []))
                bad += not ok
                print("PASS" if ok else "FAIL", script, name, "|", label, "| stopped:", msg is not None,
                      "| requests:", n, "" if links else "| no hard links")
        two = ["a.txt", name]
        mod.FILES = {k: MD5 for k in two} if isinstance(mod.FILES, dict) else [(k, 1, MD5) for k in two]
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, name), "wb") as f:
                f.write(OTHER)
            msg, n = run(mod, name, d)
            with open(os.path.join(d, name), "rb") as f:
                ok = msg is not None and n == 0 and f.read() == OTHER and os.listdir(d) == [name]
            bad += not ok
            print("PASS" if ok else "FAIL", script, "| second of two files wrong | stopped:", msg is not None, "| requests:", n)
    mod = load("beluga_heads")
    real = mod.fetch
    mod.fetch = lambda url, rng=None: (200, GOOD)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "journal.txt")
        with open(p, "wb") as f:
            f.write(OTHER)
        old, sys.argv = sys.argv, ["x", d]
        msg = None
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                mod.main()
        except SystemExit as e:
            msg = str(e.code)
        finally:
            sys.argv, mod.fetch = old, real
        with open(p, "rb") as f:
            ok = msg is not None and f.read() == OTHER
        bad += not ok
        print("PASS" if ok else "FAIL", "beluga_heads journal.txt | unrelated file present | stopped:", msg is not None)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
