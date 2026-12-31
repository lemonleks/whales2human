"""List recent comments on merged PRs and exact links back to them. Read only."""

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta

REPO = "DenisSergeevitch/whales2human"
WEB = f"https://github.com/{REPO}"
COMMENT = re.compile(
    re.escape(WEB) + r"/pull/([0-9]+)(?:/files)?#(issuecomment-[0-9]+|discussion_r[0-9]+)\b",
    re.IGNORECASE,
)


def rows(path, since, fields):
    # GitHub filters by update time, strictly after the supplied second.
    start = datetime.fromisoformat(since) - timedelta(seconds=1)
    after = start.strftime("%Y-%m-%dT%H:%M:%SZ")
    sep = "&" if "?" in path else "?"
    query = f"repos/{REPO}/{path}{sep}since={after}&sort=updated&direction=asc&per_page=100"
    result = subprocess.run(
        [
            "gh",
            "api",
            "--hostname",
            "github.com",
            "--paginate",
            query,
            "--jq",
            f".[] | {fields} | @json",
        ],
        check=True,
        stdout=subprocess.PIPE,
        encoding="utf-8",
    )
    for line in result.stdout.split("\n"):
        if line:
            yield json.loads(line)


def collect(since):
    comments = []
    for path in ("issues/comments", "pulls/comments"):
        comments.extend(rows(path, since, "[.html_url, .created_at]"))
    # This endpoint includes pull requests, with their actual merge timestamp.
    items = rows("issues?state=all", since, "[.number, .pull_request.merged_at, .state, .body]")
    return review(since, comments, items)


def key(match):
    return int(match[1]), match[2].lower()


def review(since, comments, items):
    merged = {}
    links = defaultdict(set)
    for number, merged_at, state, body in items:
        if merged_at:
            merged[number] = merged_at
        for match in COMMENT.finditer(body or ""):
            if number != int(match[1]):
                links[key(match)].add((number, state))
    found = {}
    for url, created in comments:
        match = COMMENT.fullmatch(url)
        if not match:
            continue
        number, anchor = key(match)
        if number in merged and created >= since and created > merged[number]:
            found[number, anchor] = created
    return sorted(
        (when, n, anchor, sorted(links[n, anchor])) for (n, anchor), when in found.items()
    )


def report(since, entries):
    lines = [
        "## Comments after merge",
        "",
        f"Since {since} · {len(entries)} comments. Check linked work before filing.",
        "A link alone does not establish a fix.",
        "",
    ]
    if entries:
        lines += ["| UTC | Comment | Linked issues and PRs |", "| --- | --- | --- |"]
    for when, n, anchor, links in entries:
        kind = "inline" if anchor.startswith("discussion") else "discussion"
        url = f"{WEB}/pull/{n}#{anchor}"
        refs = ", ".join(f"[#{i}]({WEB}/issues/{i}) ({state})" for i, state in links)
        lines.append(
            f"| {when[:16].replace('T', ' ')} | [#{n} {kind}]({url}) | {refs or 'Check'} |"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    today = datetime.now(UTC).date()
    parser.add_argument(
        "--since",
        type=date.fromisoformat,
        default=today - timedelta(days=3),
        help="First UTC day, YYYY-MM-DD (default three days ago)",
    )
    args = parser.parse_args()
    if args.since > today:
        parser.error("--since must not be in the future")
    since = args.since.isoformat() + "T00:00:00Z"
    try:
        entries = collect(since)
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        sys.exit(
            f"Could not complete the GitHub scan ({type(error).__name__}). Retry the same window."
        )
    print(report(since, entries))


if __name__ == "__main__":
    main()
