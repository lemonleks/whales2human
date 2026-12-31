"""Recount the frozen plan-review pilot from local TSV files. No model calls."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFECTS = {"time", "split", "control", "support", "identity", "budget"}
LABELS = DEFECTS | {"clear", "unknown"}
IDS = {f"A{i:02d}" for i in range(1, 21)}


def parse(lines, source):
    rows = {}
    for n, line in enumerate(lines, 1):
        fields = line.split("\t")
        if len(fields) != 3:
            raise ValueError(f"{source} line {n} needs three tab-separated fields")
        case, label, evidence = fields
        if case not in IDS or case in rows or label not in LABELS or not evidence.strip():
            raise ValueError(f"{source} line {n} has an invalid or duplicate response")
        rows[case] = (label, len(evidence.split()))
    if rows.keys() != IDS:
        raise ValueError(f"{source} missing {sorted(IDS - rows.keys())}")
    return rows


def evaluate(key, answers):
    found = false = deferred = matched = 0
    for case, (truth, _) in key.items():
        choice = answers[case][0]
        matched += choice == truth
        found += truth in DEFECTS and choice == truth
        false += truth == "clear" and choice in DEFECTS
        deferred += truth == "unknown" and choice == truth
    return found, false, deferred, matched


def compare(standard, challenge):
    return (challenge[0] >= standard[0] + 2 and challenge[1] <= standard[1]
            and challenge[2] >= standard[2])


def read(name):
    return (HERE / (name + ".tsv")).read_text(encoding="utf-8").splitlines()


def main():
    key = parse(read("key")[1:], "key")
    sizes = [sum(v[0] == name for v in key.values()) for name in ("clear", "unknown")]
    if sizes != [8, 3]:
        raise ValueError("Expected 9 defects, 8 clear controls and 3 unknowns")
    arms = {name: parse(read(name), name) for name in ("standard", "challenge")}
    scores = []
    for name, answers in arms.items():
        score = evaluate(key, answers)
        scores.append(score)
        print(name, "defects %d/9, objections on clear %d/8, correct deferrals %d/3,"
              " exact %d/20" % score)
        print("  all deferrals", sum(v[0] == "unknown" for v in answers.values()),
              "evidence words", sum(v[1] for v in answers.values()),
              "over 35 words", [k for k, v in answers.items() if v[1] > 35])
        print("  different from key", [k for k in key if answers[k][0] != key[k][0]])
    print("Disagreements", [k for k in key if arms["standard"][k][0] != arms["challenge"][k][0]])
    print("Maximum possible gain over standard", 9 - scores[0][0])
    print("Planned threshold met" if compare(*scores) else "Added value unshown")


if __name__ == "__main__":
    main()
