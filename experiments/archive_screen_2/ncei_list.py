"""List every file of an NCEI archive accession directory (HTTPS index pages).

Usage: python3 -I experiments/archive_screen_2/ncei_list.py URL OUT.tsv

Walks the Apache index pages below URL and writes path, size and date of
each file. Fetches index pages only, no data files.
"""
import re
import sys
import urllib.request

UA = {"User-Agent": "whales2human-archive-screen/1.0"}
ROW = re.compile(r'<a href="([^"?/][^"]*)">[^<]*</a>\s*</td><td[^>]*>([^<]*)</td><td[^>]*>\s*([^<]*)</td>')


def walk(url, out, depth=0):
    page = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "replace")
    for href, date, size in ROW.findall(page):
        if href.endswith("/"):
            if depth < 8:
                walk(url + href, out, depth + 1)
        else:
            out.append((url + href, size.strip(), date.strip()))


def main():
    url, dest = sys.argv[1], sys.argv[2]
    if not url.endswith("/"):
        url += "/"
    out = []
    walk(url, out)
    with open(dest, "w") as f:
        for row in out:
            f.write("\t".join(row) + "\n")
    print(len(out), "files")


if __name__ == "__main__":
    main()
