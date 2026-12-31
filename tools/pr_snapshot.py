"""Save the titles and plans of all open pull requests for prior_work_scan.py --prs.

    python3 -I tools/pr_snapshot.py OUT.json [--repo OWNER/NAME]

Needs the network and the GitHub CLI, logged in. Reads titles, file names and files named like a plan
under experiments/, at the head commit of each request. It asks for no other file, no comment and no description,
and runs nothing it fetches. Titles and plans are saved as their authors wrote them, so OUT.json can hold account
names, code and anything else that stands in a plan. Keep it outside the repository and do not publish it.
A plan is cut after 400,000 characters. The snapshot says which plans were cut and what could not be read.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prior_studies import is_page, is_plan  # noqa: E402

LIMIT, LONGEST = 1000, 400_000


def gh(*args: str) -> str:
    """What gh prints. A dropped connection is tried three times, an answer such as 404 once."""
    for _ in range(3):
        try:
            done = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", check=False, timeout=90)
        except subprocess.TimeoutExpired:
            why = "no answer in 90 seconds"
            continue
        if not done.returncode:
            return done.stdout
        why = done.stderr.strip().splitlines()[-1] if done.stderr.strip() else f"gh ended with {done.returncode}"
        if "HTTP 4" in why:
            break
    raise RuntimeError(why)


def snapshot(repo: str, ask=gh, jobs: int = 6) -> tuple[dict, list[str]]:
    """The snapshot, and what could not be read."""
    captured = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    listed = json.loads(ask("pr", "list", "-R", repo, "--state", "open", "--limit", str(LIMIT), "--json", "number,title,url,headRefOid,files"))
    missing = [f"only the first {LIMIT} requests were listed"] if len(listed) >= LIMIT else []

    def plan(job):
        pr, path = job
        try:
            text = ask("api", "-H", "Accept: application/vnd.github.raw", f"repos/{repo}/contents/{quote(path)}?ref={pr['headRefOid']}")
        except RuntimeError as error:                # for example a plan that the request deletes
            return pr["number"], path, None, str(error)
        return pr["number"], path, text, None

    wanted = [(pr, f["path"]) for pr in listed for f in pr["files"] if is_plan(f["path"])]
    with ThreadPoolExecutor(jobs) as pool:
        got = list(pool.map(plan, wanted))
    missing += [f"#{number} {path}: {error}" for number, path, text, error in got if text is None]
    missing += [f"#{pr['number']}: GitHub lists only the first 100 of its files" for pr in listed if len(pr["files"]) >= 100]
    cut = [f"#{number} {path}" for number, path, text, _ in got if text is not None and len(text) > LONGEST]
    requests = [dict(number=pr["number"], title=pr["title"], url=pr["url"], head=pr["headRefOid"],
                     files=[f["path"] for f in pr["files"] if is_page(f["path"]) or is_plan(f["path"])],
                     plans=[dict(path=path, text=text[:LONGEST]) for number, path, text, _ in got if number == pr["number"] and text is not None])
                for pr in listed]
    return dict(repository=repo, captured=captured, missing=missing, cut=cut, pull_requests=requests), missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--repo", default="DenisSergeevitch/whales2human")
    args = parser.parse_args(argv)
    out = args.out.resolve()
    if Path(__file__).resolve().parents[1] in out.parents:
        parser.error("keep the snapshot outside the repository")
    try:
        data, missing = snapshot(args.repo)
    except RuntimeError as error:
        raise SystemExit(f"Error: the open pull requests could not be listed, nothing was saved ({error}).")
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(data['pull_requests'])} open pull requests, {sum(len(p['plans']) for p in data['pull_requests'])} plans, {data['captured']}")
    for line in missing:
        print("  not read:", line)
    for line in data["cut"]:
        print(f"  cut after {LONGEST:,} characters:", line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
