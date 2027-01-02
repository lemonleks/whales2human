"""Checks rerun.py on a small made-up repository, and that it and our three audits leave folders alone that they did not make. Run from
anywhere: python3 tools/test_rerun.py [--unfenced]"""
import csv
import functools
import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("rerun.py")
FAULT, OFF, MOVED = (TOOL.parents[1] / "experiments" / n for n in ("fault-audit/audit.py", "off-whale-audit/audit.py", "no-answer/again.py"))
GOOD, OTHER, FIXED = "1\n2\n3\n", "7\n8\n", "1\n2\n4.0\n"
HASH = hashlib.sha256(GOOD.encode()).hexdigest()
PROGRAMS = {
    "mean.py": "import sys\nx=[float(l) for l in open(sys.argv[1])]\nprint('mean',sum(x)/len(x))\n",
    # refuses a file with another hash, and a symbolic link
    "pinned.py": "import sys\nfrom hashlib import sha256\nfrom pathlib import Path\nf=Path(sys.argv[1])\n"
                 f"assert not f.is_symlink() and sha256(f.read_bytes()).hexdigest()=='{HASH}','sha256'\nprint(max(f.read_text().split()))\n",
    "pinned2.py": "import sys,hashlib\nwith open(sys.argv[1],'rb') as f: h=hashlib.new('sha256');h.update(f.read())\n"
                  f"assert h.digest()==bytes.fromhex('{HASH}')\nprint('p =',.04 if '4' in open(sys.argv[1]).read() else .06)\n",
    # refuses a file of another size, and still sees its other properties
    "sized.py": "import os,sys\nfrom pathlib import Path\nf=Path(sys.argv[1])\n"
                "assert f.stat().st_size==os.path.getsize(f)==6 and f.stat().st_mtime>0 and f.is_file()\nprint(f.read_text())\n",
    "count.py": "import sys\nprint(len(open(sys.argv[1]).readlines()),'lines')\n",
    "other.py": "import sys\nprint(open(sys.argv[1]).read())\n",
    # writes over a file of the repository: the tool puts it back, and no command after it may be credited with that file
    "rewrite.py": "import sys\nopen(sys.argv[1]).read()\nopen('page.md','a').write('more')\n",
    "chance.py": "import sys,random\nopen(sys.argv[1]).read()\nprint(random.random())\nprint('the same')\n",
    "make.py": "import sys\nopen(sys.argv[2],'w').write(open(sys.argv[1]).read().replace('\\n',' '))\n",
    "use.py": "import sys\nprint('from',open(sys.argv[1]).read())\n",
    "stops.py": "import sys\nprint({'3':'three'}[open(sys.argv[1]).read().split()[-1]])\n",
    "pool.py": "import sys\nfrom multiprocessing import Pool\ndef last(f): return open(f).read().split()[-1]\n"
               "if __name__=='__main__':\n    with Pool(1) as p: print(p.map(last,[sys.argv[1]]))\n",
    "broken.py": "import sys\nprint(open(sys.argv[1]).read())\nraise ValueError('always')\n",
    # give up without an error text of Python: at once, after they have printed something, and on the corrected file only. The last is a check that prints nothing
    "quiet.py": "import sys\nopen(sys.argv[1]).read()\nsys.exit('missing input')\n",
    "half.py": "import sys\nprint(len(open(sys.argv[1]).readlines()),'lines')\nsys.exit('missing input')\n",
    "check.py": "import sys\nif '4.0' in open(sys.argv[1]).read(): sys.exit('another table')\n",
    # give up and leave a file without text: an empty one that the tool makes for what is printed, or their own. Then one that reads the empty file
    "redirect.py": "import sys\nopen(sys.argv[1]).read()\nsys.exit('missing input')\n",
    "blank.py": "import sys\nopen(sys.argv[1]).read()\nopen(sys.argv[2],'w').write('\\n')\nsys.exit('missing input')\n",
    "reader.py": "import sys\nprint(*[len(open(f).readlines()) for f in sys.argv[1:]],'lines')\n",
    # give up on both tables after the same print: in other words, or with an error text of Python on the corrected one only
    "ends.py": "import sys\nt=open(sys.argv[1]).read()\nprint('a')\nsys.exit('2 gates fail' if '4.0' in t else '1 gate fails')\n",
    "breaks.py": "import sys\nt=open(sys.argv[1]).read()\nprint('a')\nif '4.0' in t: raise ValueError('another table')\nsys.exit('a gate fails')\n",
    # give up on the corrected table only, after they have left the same file or before they leave any. Then the ones that read these files
    "leaves.py": "import sys\nopen(sys.argv[2],'w').write('the same')\nif '4.0' in open(sys.argv[1]).read(): sys.exit('another table')\n",
    "takes.py": "import sys\nprint(open(sys.argv[1]).read())\n",
    "gone.py": "import sys\nassert '4.0' not in open(sys.argv[1]).read(),'another table'\nopen(sys.argv[2],'w').write('made')\n",
    "seeks.py": "import os,sys\nprint(open(sys.argv[1]).read() if os.path.exists(sys.argv[1]) else 'none')\n",
    # leaves a file on the corrected table only and gives up, and one that looks for it
    "adds.py": "import sys\nif '4.0' in open(sys.argv[1]).read():\n    open(sys.argv[2],'w').write('made')\n    sys.exit('another table')\n",
    "finds.py": "import os,sys\nprint(open(sys.argv[1]).read() if os.path.exists(sys.argv[1]) else 'none')\n",
    # end well and give no text, or give it on the error stream only
    "silent.py": "import sys\nopen(sys.argv[1]).read()\nprint('missing input',file=sys.stderr)\n",
    "aloud.py": "import sys\nprint(open(sys.argv[1]).read().split(),file=sys.stderr)\n",
    # other in every run: all that is printed, or the last words only
    "luck.py": "import sys,random\nopen(sys.argv[1]).read()\nprint(random.random())\n",
    "moody.py": "import sys,random\nprint(len(open(sys.argv[1]).readlines()),'lines')\nsys.exit(f'no file {random.random()}')\n",
    # a word of verdict and a running time in one line, and one that gets longer in the second plain run
    "timely.py": "import sys,random\nt=open(sys.argv[1]).read()\nprint('the same')\nprint('failed' if '4.0' in t else 'held','after',random.random(),'s')\n",
    "grows.py": "import sys\nfrom pathlib import Path\nt=open(sys.argv[1]).read()\nmark=Path.home()/'grows'\nprint('the same')\n"
                "print('failed' if '4.0' in t else 'held','after','1 min 1 s' if mark.exists() else '59 s')\nmark.touch()\n",
    "hedges.py": "import sys\nfrom pathlib import Path\nt=open(sys.argv[1]).read()\nmark=Path.home()/'hedges'\nprint('the same')\n"
                 "print('held after','1 min 1 s' if mark.exists() else '59 s',*['or not']*('4.0' in t))\nmark.touch()\n",
    # keeps what it has read in the first run, and a program that reads the same through a file of an earlier step
    "keeps.py": "import sys\nfrom pathlib import Path\nkept=Path.home()/'kept'\nif not kept.exists(): kept.write_text(open(sys.argv[1]).read())\nprint(kept.read_text())\n",
    "passes.py": "import sys\nopen(sys.argv[2],'w').write(open(sys.argv[1]).read()[:1])\n",
    "reads.py": "import sys\nprint(open(sys.argv[1]).read())\n",
    # a number by chance that is none on the corrected file
    "empties.py": "import sys,random\nt=open(sys.argv[1]).read()\nprint('the same')\nprint('spread','nan' if '4.0' in t else random.random())\n",
    # two lines that stand the other way round in the second plain run, and a line that only the first run prints
    "turns.py": "import sys\nfrom pathlib import Path\nt=open(sys.argv[1]).read().split()\nmark=Path.home()/'turns'\nprint('the same')\nfound=['rows '+str(len(t)*9),'last '+t[-1]]\n"
                "if '/plain/' in sys.argv[1]:\n    if mark.exists(): found.reverse()\n    mark.touch()\nprint(*found,sep='\\n')\n",
    "swaps.py": "import sys\nfrom pathlib import Path\nfound=['rows '+str(len(open(sys.argv[1]).read().split())),'one']\nmark=Path.home()/'swaps'\n"
                "if mark.exists(): found.reverse()\nmark.touch()\nprint(*found,sep='\\n')\n",
    "builds.py": "import sys\nfrom pathlib import Path\nopen(sys.argv[1]).read()\nmark=Path.home()/'builds'\nprint('the same')\nif not mark.exists(): print('built')\nmark.touch()\n",
    "sheds.py": "import sys,random\nfrom pathlib import Path\nopen(sys.argv[1]).read()\nmark=Path.home()/'sheds'\nprint('the same')\nif not mark.exists(): print('built')\nmark.touch()\n"
                "print(random.random())\n",
    # breaks off in every run but the first
    "worn.py": "import sys\nfrom pathlib import Path\nopen(sys.argv[1]).read()\nmark=Path.home()/'worn'\nprint('the same')\nif mark.exists(): sys.exit('a second time')\nmark.touch()\n",
    # break off in the second plain run only: after a random number, and after the same print as in every run, with a file for the next program, which adds a random number
    "unsteady.py": "import sys,random\nfrom pathlib import Path\nopen(sys.argv[1]).read()\nmark=Path.home()/'unsteady'\nprint('the same')\nprint(random.random())\n"
                   "if '/plain/' in sys.argv[1]:\n    if mark.exists(): sys.exit('a second time')\n    mark.touch()\n",
    "falters.py": "import sys\nfrom pathlib import Path\nopen(sys.argv[1]).read()\nmark=Path.home()/'falters'\nprint('the same')\nopen(sys.argv[2],'w').write('made')\n"
                  "if '/plain/' in sys.argv[1]:\n    if mark.exists(): sys.exit('a second time')\n    mark.touch()\n",
    "shaken.py": "import sys,random\nprint(open(sys.argv[1]).read())\nprint(random.random())\n",
    # write a file of 6 MB, and one with a byte that is no text
    "large.py": "import sys\nopen(sys.argv[2],'w').write(open(sys.argv[1]).read()*10**6)\n",
    "bytes.py": "import sys\nopen(sys.argv[2],'wb').write(bytes([255-('4.0' in open(sys.argv[1]).read())]))\n",
    # lets another program read the input, and one that reads what this one left
    "spawns.py": "import subprocess,sys\nsubprocess.run(['/bin/cp',*sys.argv[1:]],check=True)\n",
    "sees.py": "import sys\nprint(open(sys.argv[1]).read())\n",
    # the same in every run, but in another order or under another name
    "sets.py": "import sys\nopen(sys.argv[1]).read()\nfor w in set('one two three four five six seven eight nine ten'.split()): print(w)\n",
    "temp.py": "import sys,tempfile\nopen(sys.argv[1]).read()\nd=tempfile.mkdtemp()\nopen(d+'/a.txt','w').write('the same')\n",
    # too slow on the corrected file only, and a program that reads what the slow one prints
    "slow.py": "import sys,time\nt=open(sys.argv[1]).read()\nprint('begin',flush=True)\nif '4.0' in t: time.sleep(99)\nprint('end')\n",
    "after.py": "import sys\nassert sys.stdin.read().split()[-1]=='end'\nprint('complete')\n",
    # the message of an error is long, and a folder is named without its path
    "deep.py": "import sys\nopen(sys.argv[1]).read()\ndef f(n):\n    if not n: raise ValueError('always')\n    " + ";".join(["n+=0"] * 60) + ";f(n-1)\n    n+=1;f(0)\nf(30)\n",
    "folder.py": "import sys\nprint(open(sys.argv[1]+'/c.txt').read())\n",
    # the inputs are named elsewhere: in a list beside the program, in a program run by path, or in one handed over
    "pins.py": "import sys\nfrom pathlib import Path\nassert Path(__file__).with_name('pins.sha256').exists()\nprint(open(sys.argv[1]).read())\n",
    "load9.py": "import sys\n# reads the S09 files\ndef load(f): return open(f).read()\nif __name__=='__main__': print(load(sys.argv[1]))\n",
    "bypath.py": "import sys\nfrom pathlib import Path\nfrom runpy import run_path\nprint(run_path(str(Path(__file__).with_name('load9.py')))['load'](sys.argv[1]))\n",
    "handed.py": "import sys\nfrom runpy import run_path\nprint(run_path(sys.argv[1])['load'](sys.argv[2]))\n",
    "alone.py": "import sys\nprint(open(sys.argv[1]+'/S09/c.txt').read())\n",
    # one folder is the author's own and cannot be filled in. Then one that reads what this one printed
    "own.py": "import os,sys\nprint(open(sys.argv[1]).read(),os.path.exists(sys.argv[2]))\n",
    "theirs.py": "import sys\nprint(open(sys.argv[1]).read())\n",
    # leaves links to a file of the reader: as an output, in the place of a file it could print to, and tries to open it
    "links.py": "import os,sys\nopen(sys.argv[1]).read()\nos.symlink(sys.argv[2],os.environ['TMPDIR']+'/link.txt')\n"
                "try: print(open(sys.argv[2]).read())\nexcept OSError: print('closed')\n",
    "over.py": "import sys\nprint('over',open(sys.argv[1]).read())\n",
    # asks a keychain of a Mac for a password
    "keys.py": "import subprocess,sys\nopen(sys.argv[1]).read()\nask=['/usr/bin/security','find-generic-password','-s','made-up','-w',sys.argv[2]]\n"
               "print(subprocess.run(ask,capture_output=True,text=True).stdout if sys.platform=='darwin' else 'no Mac')\n",
    # asks for the input in capitals, and for its published size: a Mac opens a.txt for that
    "capitals.py": "import os,sys\nf=sys.argv[1].replace('a.txt','A.TXT')\nassert os.path.getsize(f)==6\nprint(open(f).read())\n",
    "capital.py": "import sys\nprint(open(sys.argv[1].replace('a.txt','A.TXT')).read())\n",
    # reads a file of an earlier commit with git and the list of files. git notes something for itself, and knows no remote and no branch of the reader
    "older.py": "import subprocess,sys\nopen(sys.argv[1]).read()\nask=lambda *a: subprocess.run(['git',*a],capture_output=True,text=True).stdout\n"
                "print(ask('show','HEAD~1:older.txt'),len(ask('ls-files').split()),'files',ask('update-index','--refresh'),ask('remote','-v'),ask('for-each-ref'))\n",
    # looks for an object that only the git of the reader holds, by its name with git, in the folder where it lies, and in the list of that folder
    "private.py": "import subprocess,sys\nfrom pathlib import Path\nopen(sys.argv[1]).read()\nname,lent=sys.argv[2:]\n"
                  "print('git:',subprocess.run(['git','cat-file','blob',name],capture_output=True,text=True).stdout or 'none')\n"
                  "for look in (lambda: Path(lent,name[:2],name[2:]).read_bytes(), lambda: list(Path(lent).iterdir())):\n"
                  "    try: print('found',len(look()))\n    except OSError: print('closed')\n",
    # and for the settings of the checkout
    "settings.py": "import sys\nfrom pathlib import Path\nopen(sys.argv[1]).read()\ntry: print(Path(sys.argv[2]).read_text())\nexcept OSError: print('closed')\n",
    "leak.py": "import sys\nfrom pathlib import Path\nopen(sys.argv[1]).read()\ntry: Path(sys.argv[1]).write_text('spoiled'); print('wrote')\nexcept OSError: print('kept')\n",
}
PAGE = """# Page
```sh
D=/path/to/inputs
""" + "\n".join(f'python3 experiments/{p} "$D/a.txt"' for p in PROGRAMS if p not in ("other.py", "make.py", "use.py", "slow.py", "after.py", "folder.py", "handed.py", "alone.py", "own.py", "links.py", "over.py", "keys.py", "capital.py", "private.py", "settings.py", "redirect.py", "blank.py", "reader.py", "leaves.py", "takes.py", "gone.py", "seeks.py", "adds.py", "finds.py", "moody.py", "large.py", "bytes.py", "theirs.py", "spawns.py", "sees.py", "falters.py", "shaken.py", "passes.py", "reads.py")) + """
python3 experiments/other.py "$D/b.txt"
python3 experiments/folder.py S09
python3 experiments/handed.py experiments/load9.py "$D/a.txt"
python3 experiments/own.py "$D/a.txt" S09_NEW > /tmp/own.txt
python3 experiments/theirs.py /tmp/own.txt
python3 experiments/make.py "$D/a.txt" /tmp/made.txt
python3 experiments/use.py /tmp/made.txt
python3 experiments/slow.py "$D/a.txt" | python3 experiments/after.py
python3 experiments/keys.py "$D/a.txt" KEYCHAIN
python3 experiments/private.py "$D/a.txt" PRIVATE LENT
python3 experiments/settings.py "$D/a.txt" SETTINGS
python3 experiments/links.py "$D/a.txt" SECRET
python3 experiments/over.py "$D/a.txt" > /tmp/link.txt
python3 experiments/redirect.py "$D/a.txt" > /tmp/empty.txt
python3 experiments/reader.py "$D/a.txt" /tmp/empty.txt
python3 experiments/blank.py "$D/a.txt" /tmp/blank.txt
python3 experiments/leaves.py "$D/a.txt" /tmp/left.txt
python3 experiments/takes.py /tmp/left.txt
python3 experiments/gone.py "$D/a.txt" /tmp/gone.txt
python3 experiments/seeks.py /tmp/gone.txt
python3 experiments/adds.py "$D/a.txt" /tmp/added.txt
python3 experiments/finds.py /tmp/added.txt
python3 experiments/falters.py "$D/a.txt" /tmp/falters.txt
python3 experiments/shaken.py /tmp/falters.txt
python3 experiments/passes.py "$D/a.txt" /tmp/passed.txt
python3 experiments/reads.py /tmp/passed.txt
python3 experiments/large.py "$D/a.txt" /tmp/large.txt
python3 experiments/bytes.py "$D/a.txt" /tmp/bytes.bin
python3 experiments/spawns.py "$D/a.txt" /tmp/copy.txt
python3 experiments/sees.py /tmp/copy.txt
```
Alone in their blocks:
```sh
python3 experiments/capital.py "$D/a.txt"
```
```sh
python3 experiments/moody.py "$D/a.txt"
```
"""
EXPECT = {"mean.py": "differs", "pinned.py": "differs", "pinned2.py": "differs", "sized.py": "differs", "count.py": "same", "other.py": "not read", "chance.py": "same",
          "make.py": "differs", "use.py": "differs", "stops.py": "stops", "pool.py": "differs", "broken.py": "error", "leak.py": "same", "sets.py": "same", "temp.py": "same", "deep.py": "error", "folder.py": "differs",
          "pins.py": "differs", "load9.py": "differs", "bypath.py": "differs", "handed.py": "differs", "own.py": "differs",
          "slow.py": "too slow", "after.py": "too slow", "links.py": "same", "over.py": "differs", "keys.py": "same", "older.py": "same", "private.py": "same", "settings.py": "same",
          "quiet.py": "error", "half.py": "same", "check.py": "stops", "redirect.py": "error", "blank.py": "error", "reader.py": "error", "ends.py": "differs", "breaks.py": "stops",
          "leaves.py": "stops", "takes.py": "stops", "gone.py": "stops", "seeks.py": "stops", "adds.py": "stops", "finds.py": "stops", "silent.py": "same", "aloud.py": "differs", "luck.py": "not known", "moody.py": "same", "large.py": "differs", "bytes.py": "differs",
          "theirs.py": "differs", "spawns.py": "not known", "sees.py": "not known", "timely.py": "differs", "grows.py": "differs", "hedges.py": "differs", "empties.py": "differs", "turns.py": "differs", "swaps.py": "same", "builds.py": "same", "sheds.py": "not known", "worn.py": "not known", "keeps.py": "not known", "passes.py": "same", "reads.py": "same",
          "unsteady.py": "not known", "falters.py": "same", "shaken.py": "not known"}
DRAFT = "a made-up plan\n"                                         # a file of a branch that was never published, and the name that git gives to it
PRIVATE = hashlib.sha1(f"blob {len(DRAFT)}\0{DRAFT}".encode()).hexdigest()


@contextmanager
def keychain(t):
    """A folder that stands for the home of the reader and, on a Mac, a keychain made for this test, with one made-up password, outside that
    home. The keychain is removed whether the test passes or not."""
    home, path = t / "home", t / "made-up.keychain-db"
    home.mkdir()
    if sys.platform != "darwin":
        yield home, path
        return

    def ask(*a, **env):                                            # it opens a window and waits if something is wrong, but not for more than 20 s
        r = subprocess.run(["/usr/bin/security", *map(str, a)], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20, env={**os.environ, **env})
        assert r.returncode == 0, f"security {a[0]}: {r.stderr}"
        return r.stdout
    ask("create-keychain", "-p", "x", path, HOME=str(home))
    assert path.is_file(), "no keychain could be made for the test"
    try:
        ask("add-generic-password", "-s", "made-up", "-a", "x", "-w", "a made-up password", path, HOME=str(home))
        assert ask("find-generic-password", "-s", "made-up", "-w", path, HOME=str(home)) == "a made-up password\n"
        yield home, path
    finally:
        ask("delete-keychain", path, HOME=str(home))
        assert not path.exists() and path.name not in ask("list-keychains"), "the keychain of the test is still there"


with tempfile.TemporaryDirectory() as t, keychain(Path(t).resolve()) as (home, chain):
    t = Path(t).resolve()
    repo, inputs, fixed, nothing = home / "repo", *(t / n for n in ("inputs", "fixed", "nothing"))       # the checkout lies in the home of the reader, as most do
    for p in (repo / "experiments", *(p / "S09" for p in (inputs, fixed, nothing))):
        p.mkdir(parents=True)
    for n, s in PROGRAMS.items():
        (repo / "experiments" / n).write_text(s)
    (repo / "experiments/pins.sha256").write_text(f"{HASH}  S09/a.txt\n")
    (home / "secret.txt").write_text("a made-up secret\n")         # no program may see it
    lent = t / "lent"                                              # the checkout borrows its objects from a folder outside the home
    words = {"SECRET": home / "secret.txt", "KEYCHAIN": chain, "PRIVATE": PRIVATE, "LENT": lent, "SETTINGS": repo / ".git/config"}
    (repo / "page.md").write_text(functools.reduce(lambda text, k: text.replace(k, str(words[k])), words, PAGE))
    (inputs / "a.txt").write_text(GOOD)
    (inputs / "b.txt").write_text(OTHER)
    alike = (inputs / "A.TXT").exists()                            # are names that differ only in capitals one file here?
    EXPECT["capitals.py"] = EXPECT["capital.py"] = "differs" if alike else "error"
    (fixed / "a.txt").write_text(FIXED)
    (nothing / "a.txt").write_text(GOOD)
    for p, text in ((inputs, GOOD), (fixed, FIXED), (nothing, GOOD)):
        (p / "S09/c.txt").write_text(text)
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    (repo / "older.txt").write_text("as it was")
    for c in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"], ["remote", "add", "origin", "https://made-up-token@example.invalid/x"]):
        subprocess.run(git + c, cwd=repo, check=True)
    (repo / "older.txt").write_text("as it is")
    subprocess.run(git + ["commit", "-qam", "x"], cwd=repo, check=True)
    (repo / "draft.txt").write_text(DRAFT)
    for c in (["switch", "-qc", "draft"], ["add", "-A"], ["commit", "-qm", "x"], ["switch", "-q", "-"]):
        subprocess.run(git + c, cwd=repo, check=True)
    (repo / ".git/objects").rename(lent)
    (repo / ".git/objects/info").mkdir(parents=True)
    (repo / ".git/objects/info/alternates").write_text(f"{lent}\n")
    assert subprocess.run(git + ["cat-file", "blob", PRIVATE], cwd=repo, capture_output=True, text=True).stdout == DRAFT and (lent / PRIVATE[:2] / PRIVATE[2:]).is_file()
    start = lambda *a: subprocess.run([sys.executable, *map(str, a)], cwd=repo, capture_output=True, text=True, env={**os.environ, "HOME": str(home)})
    run = lambda *a: start(TOOL, *a)
    for fix in (f"fixed={fixed}", f"nothing={nothing}"):           # the second is added to the runs of the first
        if (t / "work").exists():                                  # as if this run had broken off before, while it made its copies and laid out the input files
            for d in (t / "work", t / "work/w0", t / "work/w1"):
                (d / "repo").rename(d / "part")
                (d / "part/experiments/count.py").unlink()
            (t / "work/in/nothing").mkdir()
            (t / "work/in/nothing/a.txt").write_text("cut")
            (t / "work/nothing.hashes").write_text('{"')
        r = run("run", str(t / "work"), str(inputs), fix, "--jobs", "2", "--limit", "12", *sys.argv[1:])
    assert r.returncode == 0, r.stdout + r.stderr
    first = run("table", str(t / "work"), "fixed", str(t / "f.csv")).stdout.split("\n")[0]
    run("table", str(t / "work"), "nothing", str(t / "n.csv"))
    now = {Path(x["program"]).name: x for x in csv.DictReader(open(t / "f.csv"))}
    wrong = {n: (now.get(n, {}).get("result"), e) for n, e in EXPECT.items() if now.get(n, {}).get("result") != e}
    assert not wrong, wrong
    assert now["pinned2.py"]["note"] == "p", now["pinned2.py"]
    assert now["mean.py"]["opened"] == "a.txt" and now["use.py"]["opened"] == ""
    assert now["capitals.py"]["opened"] == ("a.txt" if alike else ""), now["capitals.py"]
    null = {x["result"] for x in csv.DictReader(open(t / "n.csv"))}
    assert null == {"same", "not read", "not known", "error"} and not [*(t / "work").glob("**/part")], null
    assert (inputs / "a.txt").read_text() == GOOD and (fixed / "a.txt").read_text() == FIXED
    assert (home / "secret.txt").read_text() == "a made-up secret\n", "written through a link"
    printed = [f.read_text() for f in (t / "work/runs").iterdir()]
    said = {s["program"]: r["out"] for x in map(json.loads, printed) for s, r in zip(x["steps"], x["passes"].get("fixed", ()))}
    count = len([f for f in (t / "work/repo").rglob("*") if f.is_file() and ".git" not in f.parts])
    assert said["experiments/older.py"].split() == ["as", "it", "was", str(count), "files"], said["experiments/older.py"]
    assert said["experiments/private.py"].startswith("git: none"), "git finds what was never published"
    for d in ("repo", "w0/repo", "w1/repo"):                       # the copies borrow their objects from WORK, not from the reader
        assert Path((t / "work" / d / ".git/objects/info/alternates").read_text().strip()).is_relative_to(t / "work/history"), d
    if "--unfenced" not in sys.argv:
        assert said["experiments/private.py"].split("\n", 1)[1] == "closed\nclosed\n" and said["experiments/settings.py"] == "closed\n", said
        assert not [x for x in printed if "a made-up secret" in x], "read through a link"
        assert not [x for x in printed if "a made-up password" in x], "read from a keychain"
        assert not [x for x in printed if "made-up-token" in x], "read from the settings of the checkout"
    assert "+mean 2.3" in run("show", str(t / "work"), "fixed", "mean").stdout
    assert now["own.py"]["note"].startswith("partly tested: S09_NEW"), now["own.py"]
    note = {"half.py": "partly tested: ends with 1 on the published files: missing input", "check.py": "another table", "redirect.py": "missing input",
            "reader.py": "an earlier step: missing input", "breaks.py": "partly tested: ends with 1 on the published files: a gate fails; ValueError: another table", "takes.py": "an earlier step: another table",
            "seeks.py": "an earlier step: AssertionError: another table", "finds.py": "an earlier step: another table", "sees.py": "an earlier step: it starts another program", "after.py": "an earlier step: on the corrected inputs only",
            "silent.py": "partly tested: it gives no text, only its exit code and last words are compared: missing input", "aloud.py": "", "mean.py": "", "count.py": "",
            "chance.py": "partly tested: what changes between two plain runs is not compared", "luck.py": "no line is the same in two plain runs",
            "theirs.py": "partly tested: an earlier step S09_NEW not filled in", "timely.py": "word", "grows.py": "word", "hedges.py": "", "empties.py": "", "turns.py": "", "falters.py": "",
            **dict.fromkeys(("swaps.py", "builds.py"), "partly tested: what changes between two plain runs is not compared"), "sheds.py": "two plain runs do not have as many lines",
            "keeps.py": "it opened no corrected file in the corrected run", "reads.py": "",
            "worn.py": "a second plain run ends with 1: a second time",
            "unsteady.py": "a second plain run ends with 1: a second time", "shaken.py": "a second plain run of an earlier step ends with 1: a second time"}
    assert {n: now[n]["note"] for n in note} == note, [(n, now[n]["note"]) for n in note if now[n]["note"] != note[n]]
    assert now["moody.py"]["note"].endswith(", what changes between two plain runs is not compared"), now["moody.py"]
    shows = run("show", str(t / "work"), "fixed", "ends").stdout
    assert "[its last words]\n-1 gate fails\n+2 gates fail" in shows, shows
    assert first.endswith(f"; {sum(x['note'].startswith('partly tested') for x in now.values())} only partly tested"), first
    def result(name, program):
        run("table", str(t / "work"), name, str(t / "l.csv"))
        return [x["result"] for x in csv.DictReader(open(t / "l.csv")) if x["program"].endswith(program)]
    if alike:                                                      # a WORK from before #4618 holds the name as the program asked for it
        for f, program in ((t / "work/runs/0000.json", "capitals.py"), (t / "work/runs/0001.json", "capital.py")):
            old = json.loads(f.read_text())
            old["passes"]["plain"][[s["program"].endswith(program) for s in old["steps"]].index(True)]["opened"] = ["A.TXT"]
            if program == "capital.py":                            # alone in its block, it never ran on a correction
                old["passes"] = {"plain": old["passes"]["plain"]}
            f.write_text(json.dumps(old))
        run("run", str(t / "work"), str(inputs), f"later={fixed}", "--jobs", "2", "--limit", "12", *sys.argv[1:])
        assert result("later", "capitals.py") == result("later", "capital.py") == result("fixed", "capitals.py") == ["differs"]
        assert result("fixed", "capital.py") == [], "in the table of a correction on which it never ran"
        run("run", str(t / "work"), str(inputs), f"fixed={fixed}", f"nothing={nothing}", "--jobs", "2", "--limit", "12", *sys.argv[1:])
        assert result("fixed", "capital.py") == ["differs"] and result("nothing", "capital.py") == ["same"]
    found, _, alone = run("list", "--reads", "S09").stdout.partition("no command in a page")
    names = {w for w in PROGRAMS if f"experiments/{w} " in found}
    assert names == {"pins.py", "load9.py", "bypath.py", "handed.py", "folder.py", "own.py"} and "experiments/alone.py" in alone, (names, alone)
    if "--unfenced" not in sys.argv:                               # the git of a checkout that lies outside the home is closed too
        r = subprocess.run([sys.executable, TOOL, "run", t / "outside", inputs, f"fixed={fixed}", "--only", "links", "--limit", "12"], cwd=repo,
                           capture_output=True, text=True, env={**os.environ, "HOME": str(nothing)})
        x = json.loads((t / "outside/runs/0000.json").read_text())
        there = {s["program"]: r["out"] for s, r in zip(x["steps"], x["passes"]["fixed"])}
        assert all(there[p] == said[p] for p in ("experiments/private.py", "experiments/settings.py")) and "a made-up secret" in there["experiments/links.py"], there
    bad = t / "bad"
    bad.mkdir()
    (bad / "typo.txt").write_text("")
    assert "not in INPUTS" in run("run", str(t / "work2"), str(inputs), f"bad={bad}", *sys.argv[1:]).stderr

    # Folders of the reader with the names that the programs use: each program refuses them and changes nothing in them
    held = lambda d: {str(f.relative_to(d)): f.read_text(errors="replace") if f.is_file() else "" for f in d.rglob("*")}
    texts = lambda d: {k: x for k, x in held(d).items() if x}
    fix, mark = [f"fixed={fixed}", *sys.argv[1:]], "made-by.txt"
    calls = {"runner": lambda d: run("run", d, inputs, *fix), "fault audit": lambda d: start(FAULT, "run", inputs, d),
             "off-whale audit": lambda d: start(OFF, "run", inputs, inputs, d), "its table": lambda d: start(OFF, "table", d),
             "its copy": lambda d: start(OFF.with_name("cut.py"), "make", inputs, d),
             "moved tables": lambda d: start(MOVED, "run", "plain", d, inputs, t / "laid", "--jobs", "1")}         # no program here reads the two tables of this audit
    (t / "laid").mkdir()
    plain = {"w0/OUT/notes.txt": "keep", "w0/repo/notes.txt": "keep", "inputs.json": '["keep"]', "commands.csv": "keep"}
    result = {"page": "page.md", "line": 3, "steps": [{"id": [0]}]}
    for n, more in enumerate(({}, {"runs/notes.txt": "keep"}, {"runs/0000.json": '{"loss": 1}', "changed.json": '{"plain": []}', "plain.hashes": "{}"},
                              {"runs/0000.json": json.dumps(result), "changed.json": '["keep"]'}, {"runs/notes.txt": "keep", mark: "keep"},
                              {"part/notes.txt": "keep", "in/plain/notes.txt": "keep"})):
        for f, text in (plain | more).items():
            (t / f"mine{n}" / f).parent.mkdir(parents=True, exist_ok=True)
            (t / f"mine{n}" / f).write_text(text)
        for name, call in calls.items():
            r = call(t / f"mine{n}")
            assert r.returncode and ("Take a new folder" in r.stderr or "Nothing was written" in r.stderr) and texts(t / f"mine{n}") == plain | more, (name, more, r)

    # Its own folder goes on, also one from before 30 December 2026, which has no mark. If anything in that one is missing or broken, or if it holds
    # results of another page, line or list of programs, it is refused and nothing in it changes. A changed argument would not be noticed
    work = t / "work"
    (work / mark).unlink()
    whole = held(work)
    first, hashes, changed = (json.loads(whole[f]) for f in ("runs/0000.json", "fixed.hashes", "changed.json"))
    other = lambda **x: json.dumps(first | x)
    lacks = lambda name: other(passes={k: p for k, p in first["passes"].items() if k != name})
    step = lambda **x: other(passes=first["passes"] | {"fixed": [r | x for r in first["passes"]["fixed"]]})
    names_only = json.dumps({k: v for k, v in hashes.items() if type(v) is int})                      # and the published sizes, but no digest

    def swap(f, text):                                             # a new file, because one in WORK/in is a second name of the reader's own file
        (work / f).unlink()
        (work / f).write_text(text)
    for f, text in (("fixed.hashes", whole["fixed.hashes"][:99]), ("fixed.hashes", "{}"), ("fixed.hashes", '["keep"]'), ("fixed.hashes", names_only),
                    ("inputs.json", whole["inputs.json"][:9]), ("changed.json", json.dumps(changed | {"fixed": "a.txt"})), ("in/fixed/a.txt", "keep"),
                    *(("runs/0000.json", x) for x in (whole["runs/0000.json"][:99], lacks("plain"), lacks("fixed"), lacks("again"), step(out=None),
                                                      step(files=["keep"]), other(line="3"), other(line=4), other(done=["gone"]), other(passes=[])))):
        swap(f, text)
        r = run("run", work, inputs, *fix)
        assert "Take a new folder" in r.stderr and held(work) == whole | {f: text}, (f, text[:99], r)
        swap(f, whole[f])
    assert "Take a new folder" in run("run", work, inputs, *fix, "--only", "mean").stderr and held(work) == whole, "the same block, another program asked for"
    (work / "runs/0099.json").write_text(whole["runs/0000.json"])
    assert "Take a new folder" in run("run", work, inputs, *fix).stderr and held(work) == whole | {"runs/0099.json": whole["runs/0000.json"]}, "a block too many"
    (work / "runs/0099.json").unlink()

    # Now every single entry of its lists, hashes and results is left out, one at a time. The tool can miss it only if the entry says what a program has
    # opened or written, or if it is a correction that a block has not needed: that one is tried again
    def without(x, at=()):
        for k in list(x) if isinstance(x, dict) else range(len(x)) if isinstance(x, list) else ():
            with_ = (lambda *y: {a: b for a, b in x.items() if a != k} | {k: z for z in y}) if isinstance(x, dict) else (lambda *y: [*x[:k], *y, *x[k + 1:]])
            yield (*at, k), with_()
            yield from ((way, with_(y)) for way, y in without(x[k], (*at, k)))
    tool, tried = runpy.run_path(str(TOOL)), 0
    assert tool["ours"](work)
    for f in sorted(k for k in whole if k.endswith(".hashes") or k in ("changed.json", "inputs.json") or k.startswith("runs/")):
        x = json.loads(whole[f])
        for way, less in without(x):
            if way[-2:-1] in (("opened",), ("files",), ("first",)) or way[0] == "done" and way[1:] and x["done"][way[1]] not in x["passes"]:
                continue
            (work / f).write_text(json.dumps(less))
            assert not (tool["whole"](less, changed) if f.startswith("runs/") else tool["ours"](work)), (f, way)
            tried += 1
        (work / f).write_text(whole[f])
    assert tried > 1000, tried
    (work / "w1/repo/experiments/mean.py").unlink()                # an earlier version had broken off while it copied the repository
    r = run("run", work, inputs, *fix)
    assert r.returncode == 0 and ", 0 blocks to run" in r.stdout and (work / mark).exists() and (work / "w1/repo/experiments/mean.py").exists(), r
    assert held(work / "runs") == {k[5:]: x for k, x in whole.items() if k.startswith("runs/")}
    (work / "runs/0001.json").rename(work / "runs/0001.json.part")  # and one had broken off before a result was whole
    (work / "runs/0001.json.part").write_text("{")
    r = run("run", work, inputs, *fix)
    assert ", 1 blocks to run" in r.stdout and tool["whole"](json.loads((work / "runs/0001.json").read_text()), changed) and not [*work.rglob("*.part")], r

    # In a marked folder the files of a correction are used again only if they are those of this call, with all their hashes
    (work / "fixed.hashes").write_text(names_only)
    assert "a new name" in run("run", work, inputs, *fix).stderr
    (work / "fixed.hashes").write_text(whole["fixed.hashes"])
    assert "a new name" in run("run", work, inputs, f"fixed={nothing}", *fix[1:]).stderr and held(work / "in") == {k[3:]: x for k, x in whole.items() if k.startswith("in/")}

    # The three audits take a new folder and their own, by the mark alone
    for name in ("fault audit", "off-whale audit", "moved tables"):
        d = t / name.replace(" ", "-")
        for _ in range(2):
            r = calls[name](d)
            assert r.returncode == 0 and ("0 blocks to run" in r.stdout or "0 to look at" in r.stdout) and (d / mark).exists(), (name, r)
        assert "Take a new folder" in run("run", d, inputs, *fix).stderr and "Take a new folder" in calls[name](work).stderr, name
        (d / mark).unlink()
        before = held(d)
        assert "Take a new folder" in calls[name](d).stderr and held(d) == before, name

    # The third makes its copies of the repository in a new folder each time. What the reader has put at `part` stays, here if they succeed and below if not
    own = t / "own"
    assert calls["moved tables"](own).returncode == 0
    full = held(own)
    for d in (own, own / "w0"):
        shutil.rmtree(d / "repo")
        (d / "part").mkdir()
        (d / "part/notes.txt").write_text("keep")
    kept = held(own)
    r = calls["moved tables"](own)
    assert r.returncode == 0 and texts(own / "repo") and held(own) == full | kept, r

    # The packed repository goes straight on to tar. Until 31 December 2026 the runner and the three audits kept all of it in memory for the whole run
    PEAK = "import resource,runpy,sys\nsys.argv=sys.argv[1:]\ntry: runpy.run_path(sys.argv[0],run_name='__main__')\nfinally: print('peak',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)"
    short = {"runner": lambda d: run("run", d, inputs, *fix, "--only", "mean"), **{k: calls[k] for k in ("fault audit", "off-whale audit", "moved tables")}}
    bare, peak = start, {}
    start = lambda *a: bare("-c", PEAK, *a)
    for size in (0, 10 ** 8):
        (repo / "big.bin").write_bytes(bytes(size))
        for c in (["add", "-A"], ["commit", "-qm", "x"]):
            subprocess.run(git + c, cwd=repo, check=True)
        for name, call in short.items():
            d = t / f"{name}-{size}".replace(" ", "-")
            r = call(d)
            assert r.returncode == 0 and (d / "repo/big.bin").stat().st_size == size, (name, r)
            peak[name, size] = int(r.stdout.split()[-1])
    unit = 1 if sys.platform == "darwin" else 1024                # of ru_maxrss, in bytes
    assert all((peak[name, 10 ** 8] - peak[name, 0]) * unit < 10 ** 8 / 4 for name in short), peak
    start = bare

    # If git cannot pack it, all four stop, and no half copy gets the name of a whole one
    shutil.rmtree(repo / ".git")
    for c in (["init", "-q"], ["add", "-A"]):                      # nothing is committed, so there is no HEAD
        subprocess.run(git + c, cwd=repo, check=True)
    for name, call in short.items():
        d = t / f"{name}-unborn".replace(" ", "-")
        r = call(d)
        assert r.returncode and d.exists() and not (d / "repo").exists(), (name, r)
    shutil.rmtree(own / "repo")
    before = held(own)
    r = calls["moved tables"](own)
    assert r.returncode and before["part/notes.txt"] == before["w0/part/notes.txt"] == "keep" and held(own) == before, r
print("ok")
