"""T-3652. Enumerate assignments on the movement graph, cost before outcome."""
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "slow-depth-controls"))
import audit
import score


def inputs(clicks, archive):
    data, depths = audit.read(archive)
    graphs = {}
    for group in audit.GROUPS:
        age = audit.graph(data, depths, group)
        both = dict(audit.panels(group, age))["both"]
        g = {k: v for k, v in both.items() if v}
        print("age, movement, matched", group, len(age), len(g), audit.solve(g, 1)[0])
        if g:
            graphs[group.split()[0]] = g
    tags = {k[1] for g in graphs.values() for k in g}
    names = {k for k in score.SONAR if k[5:] in tags}
    assert len(names) == len(tags) and "sw19_243a" not in names
    clocks = {k[5:]: sorted(set(round(x*1e6) for x in rows[:, 0]))
              for k, rows in score.clicks(clicks, names)}
    return data, depths, graphs, clocks


def history(times, start, cutoff):
    i = bisect_left(times, cutoff)
    if i < 6 or times[i-6] < start:
        return "short"
    gaps = [times[j]-times[j-1] for j in range(i-5, i)]
    if min(gaps) < 300000 or max(gaps) > 2000000:
        return "irregular"
    lag = cutoff-times[i-1]
    if lag > sorted(gaps)[2]:
        return "overdue"
    return gaps+[lag]


def edges(data, depths, clocks, graph, mode, read=history):
    shift = {"early": -500, "late": 500}.get(mode, 0)
    back = 5000 if mode == "prior" else 0
    losses, result = Counter(), []
    for (a, b, rank, j, _), row in graph.items():
        runs, zero = data[b][3], depths[b][2]
        age = data[a][2][rank-1]+shift-runs[j-1][0]

        def state(index):
            start, end = runs[index-1]
            issue = start+age
            if not start <= issue < end:
                return "outside", None
            h = read(clocks[b], (start-zero)*1000, (issue-zero-back)*1000)
            return h, int(end-issue <= 15000)

        x, y = state(j)
        for (tag, k), *_ in row:
            assert tag == b
            w, z = state(k)
            if isinstance(x, str):
                losses["case-"+x] += 1
            elif isinstance(w, str):
                losses["control-"+w] += 1
            else:
                d = [abs(u-v) for u, v in zip(x, w)]
                cost = {"gaps": sum(d[:5]), "elapsed": d[5]}.get(mode, sum(d))
                result.append(((a, b, rank, j), (b, k), cost, y, z))
    return result, dict(losses)


def frontier(rows):
    # Keep one witness for each attainable excess at its least cost.
    choices = defaultdict(list)
    for row in rows:
        choices[row[0]].append(row)
    best, saved = -1, {}
    for selected in product(*[v+[None] for v in choices.values()]):
        chosen = [r for r in selected if r]
        n = len(chosen)
        if n < best or len({r[1] for r in chosen}) != n:
            continue
        if n > best:
            best, saved = n, {}
        gain = sum(y-z for _, _, _, y, z in chosen)
        cost = sum(r[2] for r in chosen)
        if gain not in saved or cost < saved[gain][0]:
            saved[gain] = cost, chosen
    return best, {k: v[0] for k, v in saved.items()}, saved


def pool(parts):
    size, costs = 0, {0: 0}
    for n, curve in parts:
        size += n
        prior, costs = costs, {}
        for k, x in prior.items():
            for j, y in curve.items():
                costs[k+j] = min(costs.get(k+j, x+y), x+y)
    return size, costs


def show(label, n, costs):
    base = min(costs.values())
    opt = sorted(k for k, v in costs.items() if v == base)
    loss = min((v-base for k, v in costs.items() if k <= 0), default=None)
    print(label, n, "best", opt, "cost", base, "extra", loss,
          "all", sorted(costs.items()))


def main(clicks, archive):
    data, depths, graphs, clocks = inputs(clicks, archive)
    for mode in ["full", "gaps", "elapsed", "prior", "early", "late"]:
        parts, reduced = {}, []
        for group, graph in graphs.items():
            rows, losses = edges(data, depths, clocks, graph, mode)
            print(mode, group, "links", len(rows), "excluded", losses)
            n, costs, witnesses = frontier(rows)
            parts[group] = n, costs
            show(group, n, costs)
            if mode == "full":
                for case, control, c, y, z in rows:
                    print("edge", *case, control[1], c, y, z)
                for k in sorted(witnesses):
                    chosen = witnesses[k][1]
                    print("witness", group, k, "ends", sum(r[3] for r in chosen),
                          sum(r[4] for r in chosen), "edge numbers",
                          *[rows.index(r)+1 for r in chosen])
                reduced.append(frontier([r for r in rows if r[0][1:] != ("199c", 7, 153)])[:2])
        show("pooled", *pool(parts.values()))
        if mode == "full":
            show("no pivot", *pool(reduced))
            for g in parts:
                show("omit "+g, *pool(v for k, v in parts.items() if k != g))


if __name__ == "__main__":
    main(*sys.argv[1:])
