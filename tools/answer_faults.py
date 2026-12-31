"""Optional diagnostic for known faults of tables named in a program. Reads programs as text and never runs them.

    python3 -I tools/answer_faults.py experiments/mine/score.py    one or more programs
    python3 -I tools/answer_faults.py --base origin/main           programs that this branch adds or changes in experiments/

Exit 1 reports unanswered prompts. Exit 0 says nothing about correctness. An answer is a comment line of at least four words in the program:
    # fault coda-two-dates: what the program does about it, or why it does not matter here
Standard library only, Python 3.9 or later. What it cannot see: tools/answer-faults.md."""
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from known_faults import ROOT, load  # noqa: E402

WORDS = 4


def tables(manifest):
    """{fingerprint or file name: source IDs}, from experiments/inputs.sha256"""
    out = {}
    for line in manifest.splitlines():
        digest, _, path = line.partition("  ")
        source = path.split("/")[0]
        if re.fullmatch(r"S\d\w*", source):
            for key in (digest, path.split("/")[-1]):
                out.setdefault(key, set()).add(source)
    return out


def used(text, known):
    """Sources whose files a program names"""
    return {s for key, sources in known.items() if key in text for s in sources}


def answered(fault, text):
    return any(len(a.split()) >= WORDS for a in re.findall(rf"^[ \t]*#[ \t]*fault {re.escape(fault)}:(.*)$", text, re.M))


def unanswered(text, rows, known):
    sources = used(text, known)
    return [r for r in rows if sources & set(r["sources"].split()) and not answered(r["id"], text)]


def changed(base, root=ROOT):
    """Programs under experiments/ that are new or changed since base. Tests are left out."""
    out = subprocess.run(["git", "-C", str(root), "diff", "--name-only", "-z", "--no-renames", "--diff-filter=AM", f"{base}...HEAD", "--", "experiments"],
                         check=True, capture_output=True, text=True).stdout
    return [root / p for p in out.split("\0") if p.endswith(".py") and not Path(p).name.startswith("test_")]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("program", nargs="*", type=Path)
    a.add_argument("--base", help="check the programs that differ from this commit")
    a = a.parse_args()
    if bool(a.program) == bool(a.base):
        print(__doc__)
        return 2
    programs = a.program or changed(a.base)
    known, rows, red = tables((ROOT / "experiments/inputs.sha256").read_text(encoding="utf-8")), load(), 0
    for p in programs:
        for r in unanswered(p.read_text(encoding="utf-8", errors="replace"), rows, known):
            red += 1
            print(f"{p}: no answer to {r['id']}\n  {r['recordings']} · {r['field']}\n  {r['fault']}\n  Do: {r['do']}\n  See: {r['evidence']}\n")
    if red:
        print(f"{red} known faults without an answer. For each one, first change the program if the fault touches your numbers. "
              "Then add a line\n  # fault ID: what the program does about it, or why it does not matter here")
        return 1
    print(f"{len(programs)} programs checked, no known fault without an answer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
