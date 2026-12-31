"""Fetch the three narwhal call tables of figshare 10.6084/m9.figshare.15050277.

Usage: python3 -I experiments/archive_screen_2/fetch_narwhal.py DIR

Downloads to a temporary name, checks figshare's MD5, then gives it the final
name, so a partial file never carries it (on a disk without hard links the last
step is a copy, and a run killed during it leaves a file that the next run
refuses). Reuses a file already present if its MD5 matches. Any other file of
the same name is left unchanged and stops the script before any download. Prints SHA-256 for experiments/inputs.sha256.
"""
import hashlib
import os
import shutil
import sys
import urllib.request

FILES = [("Eistla_FS.txt", 28944786, "ec951ae1ce3140efc5ad1d38187b6d7d"),
         ("Freya_FS.txt", 28944789, "c4ec1434270ac27d2fe6efa604bafaf0"),
         ("Thora_FS.txt", 28944792, "efbc4771f21e1160c6892d20497de5f9")]
UA = {"User-Agent": "whales2human-archive-screen/1.0"}


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def place(tmp, dest, want, digest):
    """Give tmp its final name without ever replacing a file already there."""
    try:
        try:
            os.link(tmp, dest)  # fails if dest exists, unlike os.replace
        except FileExistsError:
            raise
        except OSError:  # no hard links here (exFAT, some network drives)
            with open(tmp, "rb") as src, open(dest, "xb") as out:  # "x" refuses an existing name
                shutil.copyfileobj(src, out)
    except FileExistsError:
        if not (os.path.isfile(dest) and digest(dest) == want):
            sys.exit(f"{dest} appeared during the download with other contents. It was left "
                     "unchanged; use an empty folder.")
    finally:
        os.remove(tmp)


def have(dest, want, digest):
    """True for a verified file, False for none; stop on any other file."""
    if not os.path.lexists(dest):
        return False
    if os.path.isfile(dest) and digest(dest) == want:
        return True
    sys.exit(f"{dest} exists but is not the expected file. It was left "
             "unchanged; use an empty folder.")


def md5sum(path):
    return digest(path, "md5")


def main():
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    present = {n: have(os.path.join(d, n), m, md5sum) for n, _, m in FILES}  # all names first
    for name, fid, md5 in FILES:
        dest = os.path.join(d, name)
        if not present[name]:
            tmp = dest + f".part-{os.getpid()}"
            req = urllib.request.Request(f"https://ndownloader.figshare.com/files/{fid}", headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            got = digest(tmp, "md5")
            if got != md5:
                os.remove(tmp)
                sys.exit(f"MD5 mismatch for {name}: {got} != {md5}")
            place(tmp, dest, md5, md5sum)
        print(digest(dest, "sha256"), " ", name, " md5 OK")


if __name__ == "__main__":
    main()
