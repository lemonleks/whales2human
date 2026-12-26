"""Which open pull requests are finished on both sides, and nobody moves them? Reads only, posts nothing. Two minutes, with git and the GitHub CLI.

  python3 waiting.py [FOLDER]     FOLDER is a clone of DenisSergeevitch/whales2human, by default this one

Finished: the maintainer approved it, or his last word asks for nothing but to mark the draft ready, and it is no draft now. His words are read by a pattern, so every line shows the end
of what he wrote. Then: did the author add or remove a line since the revision he looked at (what came in from main does not count), and does it merge with main?"""

import collections
import json
import re
import subprocess
import sys

CLONE, OWNER, REPO = (sys.argv[1:] or ["."])[0], "DenisSergeevitch", "whales2human"
RECORDS = {"LOG.md", "SOURCES.md", "DISCOVERY_REVIEWS.md", "README.md", "experiments/README.md", "theories/README.md", "theories/current/README.md"}
RECORDS |= {"theories/failed/README.md", "discoveries/README.md", "tools/README.md"}
PAGE = """query($owner:String!,$repo:String!,$after:String){repository(owner:$owner,name:$repo){
pullRequests(states:OPEN,first:30,after:$after,orderBy:{field:CREATED_AT,direction:ASC}){pageInfo{hasNextPage endCursor}
nodes{number isDraft headRefOid author{login} reviews(last:15){nodes{author{login} state submittedAt body commit{oid}}}
comments(last:15){nodes{author{login} createdAt body}} timelineItems(last:3,itemTypes:[READY_FOR_REVIEW_EVENT]){nodes{... on ReadyForReviewEvent{createdAt}}}}}}}"""
ONLY_READY = r"mark (this|it|the PR)( as)? ready|only (step|thing) left"
MORE = r"\bhold(ing)?\b (this|it|the merge) (only )?(until|because)|please (point|commit|correct|give|state|add|report|copy|change)|have not yet|still open|not (yet )?checked"


def git(*a):
    return subprocess.run(["git", "-C", CLONE, *a], capture_output=True, text=True, check=False)


def pulls():
    after = None
    while True:
        ask = ["gh", "api", "graphql", "-f", f"query={PAGE}", "-f", f"owner={OWNER}", "-f", f"repo={REPO}", *(["-f", f"after={after}"] if after else [])]
        r = subprocess.run(ask, capture_output=True, text=True, check=True)
        page = json.loads(r.stdout)["data"]["repository"]["pullRequests"]
        yield from page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return
        after = page["pageInfo"]["endCursor"]


def lines(commit):
    """What a branch adds to main and removes from it, without the shared records"""
    base, out, path = git("merge-base", "origin/main", commit).stdout.strip(), collections.Counter(), ""
    for x in git("diff", "-U0", "--no-renames", base, commit).stdout.split("\n"):
        if x.startswith("diff --git"):
            path = x.split(" b/", 1)[-1]
        elif re.match(r"[+-](?![+-])|Binary", x) and path not in RECORDS:
            out[path, x] += 1
    return out


def main():
    who, found = lambda x: (x["author"] or {}).get("login"), []
    for p in pulls():
        words = [
            (r["submittedAt"], r["state"], r["body"], (r["commit"] or {}).get("oid")) for r in p["reviews"]["nodes"] if who(r) == OWNER and r["submittedAt"]
        ]
        words += [(c["createdAt"], "", c["body"], None) for c in p["comments"]["nodes"] if who(c) == OWNER]
        if not words or p["isDraft"] or who(p) == OWNER:
            continue
        when, state, text, seen = max(words, key=lambda w: w[0])
        if (
            state == "APPROVED"
            or state == "COMMENTED"
            and re.search(ONLY_READY, text, re.IGNORECASE)
            and not re.search(MORE, text.split("points below still stand")[-1], re.IGNORECASE)
        ):
            found.append(
                (p["number"], who(p), when, state, text, seen, p["headRefOid"], max([x["createdAt"] for x in p["timelineItems"]["nodes"]], default=""))
            )
    git("fetch", "-q", "origin", "main", *(f"refs/pull/{f[0]}/head" for f in found))
    groups = collections.defaultdict(list)
    for number, author, when, state, text, seen, head, ready in found:
        if git("cat-file", "-e", seen).returncode:
            git("fetch", "-q", "origin", seen)
        now, then = lines(head), lines(seen)
        merge = git("merge-tree", "--write-tree", "--name-only", "origin/main", head)
        clash = [] if merge.returncode == 0 else merge.stdout.split("\n\n")[0].split("\n")[1:]
        kind = (
            "approved, nothing left that main does not have"
            if state == "APPROVED" and not now
            else "approved"
            if state == "APPROVED"
            else "asked only to mark it ready"
        )
        kind += ", but the author changed something since" if now != then and now else ""
        groups[kind].append((number, clash))
        end = re.sub(r"\s+", " ", re.sub(r"(?s)Docker gate:.*", "", text))[-150:]
        print(f"#{number} {author}: last word {when[:16]}, ready since {ready[:16]}, conflicts {', '.join(clash) or 'none'}\n      ...{end}")
    for kind, v in sorted(groups.items()):
        print(f"\n{kind} ({len(v)}, * conflicts in the shared records only, ! in other files too):")
        print(" ".join(f"{n}{'' if not c else '*' if set(c) <= RECORDS else '!'}" for n, c in v))


if __name__ == "__main__":
    main()
