"""Strictly read-only prior-work and Python-clone finder for whales2human.

Python 3.9+ standard library only; never writes to disk. The only other program it starts is `git ls-files`,
to say which files a partial checkout keeps from the search.

Usage:
    python3 -I tools/prior_work_scan.py --query theories/current/dive-intention.md --top 8
    python3 -I tools/prior_work_scan.py --query "coda tempo matching within 5 seconds" --top 8
    python3 -I tools/prior_work_scan.py --query my-plan.md --plans --prs open-prs.json
    python3 -I tools/prior_work_scan.py --clones experiments/my_script.py --against experiments/
"""
from __future__ import annotations

import argparse
import math
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

WORD_RE = re.compile(r"[a-z0-9_]+")
CORPUS_DIRS = ("discoveries", "theories/current", "theories/failed")
SHORT_MODE = "0.5*3-gram containment + 0.5*IDF-weighted token containment"
LONG_MODE = "0.7*3-gram Jaccard + 0.3*token Jaccard"
STOPWORDS = frozenset({
    "the", "and", "for", "that", "with", "this", "from", "are", "not", "was",
    "were", "have", "has", "had", "but", "all", "can", "one", "two", "more",
    "than", "when", "what", "which", "each", "into", "over", "after", "before",
    "only", "also", "been", "does", "did", "its", "their", "there", "these",
    "those", "same", "other", "both", "about", "between", "against", "under",
})


def iter_corpus_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for rel in CORPUS_DIRS:
        base = root / rel
        if not base.is_dir():
            continue
        for p in sorted(base.glob("*.md")):
            if p.name.lower() == "readme.md":
                continue
            files.append(p)
    return files


def absent(folder: Path, wanted) -> int:
    """How many files git lists below a folder that are not there, as in a partial checkout. 0 also if git cannot tell."""
    try:
        done = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", str(folder), "ls-files", "-z"], capture_output=True, check=False, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return 0
    names = {os.fsdecode(n) for n in done.stdout.split(b"\0") if n} if done.returncode == 0 else set()
    return sum(1 for n in names if wanted(n) and not os.path.lexists(folder / n))


def not_here(counts: dict[str, int]) -> list[str]:
    """One line for the reader if files are missing, otherwise none."""
    some = " and ".join(f"{n} {what}" for what, n in counts.items() if n)
    return [f"NOT searched: {some}. Git lists them, but they are not in this checkout. See git sparse-checkout list."] if some else []


def is_page(name: str) -> bool:
    folder, _, file = name.rpartition("/")
    return folder in CORPUS_DIRS and file.endswith(".md") and file.lower() != "readme.md"


def extract_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#"):
            return s.lstrip("#").strip()
    return fallback


def tokenize(text: str) -> list[str]:
    return [w for w in WORD_RE.findall(text.lower()) if len(w) >= 2 and w not in STOPWORDS]


def shingles(tokens: list[str], k: int = 3) -> set[tuple[str, ...]]:
    if len(tokens) < k:
        return {tuple(tokens)} if tokens else set()
    return {tuple(tokens[i : i + k]) for i in range(len(tokens) - k + 1)}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    if inter == 0:
        return 0.0
    return inter / (len(a) + len(b) - inter)


def _safe_is_file(arg: str, root: Path | None = None) -> Path | None:
    try:
        p = Path(arg)
        if p.is_file():
            return p
        if root is not None and not p.is_absolute():
            candidate = root / p
            if candidate.is_file():
                return candidate
        return None
    except OSError:
        return None


def _resolve_path(path: Path, root: Path, *, require_file: bool = False) -> Path:
    if path.is_absolute():
        return path
    exists = path.is_file() if require_file else path.exists()
    if exists:
        return path
    candidate = root / path
    cand_exists = candidate.is_file() if require_file else candidate.exists()
    if cand_exists:
        return candidate
    return path


def query_prior_work(root: Path, query_arg: str, top_k: int = 8) -> tuple[list[dict], str, int]:
    q_file = _safe_is_file(query_arg, root=root)
    exclude_resolved: Path | None = None
    if q_file is not None:
        q_text = q_file.read_text(encoding="utf-8", errors="replace")
        exclude_resolved = q_file.resolve()
    else:
        q_text = query_arg

    q_toks = tokenize(q_text)
    q_sh3 = shingles(q_toks, 3)
    q_uni = set(q_toks)
    if not q_uni:
        return [], "empty", 0

    docs: list[tuple[Path, str, list[str], set[str], set[tuple[str, ...]]]] = []
    df: Counter[str] = Counter()
    for p in iter_corpus_files(root):
        if exclude_resolved is not None and p.resolve() == exclude_resolved:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        toks = tokenize(text)
        uni = set(toks)
        sh3 = shingles(toks, 3)
        docs.append((p, extract_title(text, p.stem), toks, uni, sh3))
        for w in uni:
            df[w] += 1

    n_docs = len(docs)
    short_query = (exclude_resolved is None) and (len(q_toks) < 30)
    mode = SHORT_MODE if short_query else LONG_MODE

    idf = {w: math.log((n_docs + 1.0) / (df[w] + 1.0)) + 1.0 for w in q_uni}
    q_idf_sum = sum(idf.values()) or 1.0

    scored: list[dict] = []
    for p, title, _toks, uni, sh3 in docs:
        if short_query:
            matched_idf = sum(idf[w] for w in (q_uni & uni))
            j1 = matched_idf / q_idf_sum
            j3 = (len(q_sh3 & sh3) / len(q_sh3)) if q_sh3 else 0.0
            score = 0.5 * j3 + 0.5 * j1
        else:
            j3 = jaccard(q_sh3, sh3)
            j1 = jaccard(q_uni, uni)
            score = 0.7 * j3 + 0.3 * j1
        if score > 0.0:
            scored.append({
                "path": str(p.relative_to(root)),
                "title": title,
                "score": round(score, 4),
                "shingle3": round(j3, 4),
                "token_score": round(j1, 4),
            })

    scored.sort(key=lambda r: (-r["score"], -r["shingle3"], r["path"]))
    top = scored[:top_k]
    ties_at_cutoff = 0
    if top and len(scored) > top_k:
        cutoff = top[-1]["score"]
        ties_at_cutoff = sum(1 for r in scored[top_k:] if r["score"] == cutoff)
    return top, mode, ties_at_cutoff


def _norm_lines(path: Path) -> list[str]:
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = re.sub(r"\s+", " ", line.strip())
        if s and not s.startswith("#"):
            out.append(s)
    return out


def stdlib_clone_scan(target: Path, against: Path, threshold: float = 0.5, top_k: int = 10) -> list[dict]:
    if not target.is_file():
        raise SystemExit(f"Error: --clones target must be an existing file (got {target}).")
    if not against.exists():
        raise SystemExit(f"Error: --against path does not exist ({against}).")
    t_lines = _norm_lines(target)
    t_sh = shingles(t_lines, 5)
    if not t_sh:
        return []
    t_res, top = target.resolve(), against.resolve()
    candidates = [against] if against.is_file() else sorted(against.rglob("*.py"))
    hits: list[dict] = []
    for p in candidates:
        try:
            real = p.resolve()
        except (OSError, RuntimeError):     # links in a ring, up to Python 3.12
            continue
        # Before reading: a link that leads out is not opened. One in a ring or to nothing cannot be
        if real == t_res or not real.is_relative_to(top) or not real.is_file():
            continue
        sh = shingles(_norm_lines(p), 5)
        sim = jaccard(t_sh, sh)
        if sim >= threshold:
            hits.append({"file": str(p), "line5_jaccard": round(sim, 4)})
    hits.sort(key=lambda r: (-r["line5_jaccard"], r["file"]))
    return hits[:top_k]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Read-only prior-work and Python-clone finder for whales2human.")
    ap.add_argument("--root", type=Path, default=Path("."), help="Repository root (default: .)")
    ap.add_argument("--query", help="Draft markdown path or free-text query to match against discoveries/ and theories/")
    ap.add_argument("--top", type=int, default=8, help="Number of closest prior studies to display (default: 8)")
    ap.add_argument("--plans", action="store_true", help="With --query: also search the plans under experiments/ and show each study once")
    ap.add_argument("--prs", type=Path, metavar="FILE", help="With --query: also search a snapshot of open pull requests made by tools/pr_snapshot.py")
    ap.add_argument("--clones", type=Path, help="Python file to check for 5-line shingle overlap")
    ap.add_argument("--against", type=Path, default=None, help="Reference file or directory for --clones (default: <root>/experiments)")
    ap.add_argument("--threshold", type=float, default=0.5, help="Similarity threshold for --clones (default: 0.5)")
    args = ap.parse_args(argv)

    if (args.plans or args.prs) and not args.query:
        ap.error("--plans and --prs need --query")
    did_work = False
    if args.query and (args.plans or args.prs):
        did_work = True
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import prior_studies
        print("\n".join(prior_studies.report(args.root, args.query, args.top, args.plans, args.prs)))
    elif args.query:
        did_work = True
        hits, mode, ties = query_prior_work(args.root, args.query, top_k=args.top)
        print("".join(f"{x}\n" for x in not_here({"pages": absent(args.root, is_page)})), end="")
        print(f"Top {len(hits)} closest prior studies ({mode}):")
        for h in hits:
            print(f"  {h['score']:.4f} (3g={h['shingle3']:.4f}, tok={h['token_score']:.4f})  {h['path']}  |  {h['title']}")
        if ties:
            print(f"  (+{ties} additional page(s) tied at score {hits[-1]['score']:.4f})")

    if args.clones:
        did_work = True
        clones_path = _resolve_path(args.clones, args.root, require_file=True)
        against_path = (
            args.root / "experiments"
            if args.against is None
            else _resolve_path(args.against, args.root, require_file=False)
        )
        hits = stdlib_clone_scan(clones_path, against_path, threshold=args.threshold)
        if against_path.is_dir():
            print("".join(f"{x}\n" for x in not_here({"programs": absent(against_path, lambda n: n.endswith(".py"))})), end="")
        print(f"5-line shingle matches >= {args.threshold} ({len(hits)} shown):")
        for h in hits:
            print(f"  {h['line5_jaccard']:.4f}  {h['file']}")

    if not did_work:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
