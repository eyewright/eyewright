"""Score the blind eyewright label audit against the teacher gold.

Fails closed: every key must have a human label. An unlabeled decision is not a
pass.
"""
import argparse
import collections
import json
import math


def cohen_kappa(pairs: list[tuple[str, str]]) -> dict:
    n = len(pairs)
    if n == 0:
        return {"n": 0, "observed": float("nan"), "expected": float("nan"), "kappa": float("nan")}
    observed = sum(a == b for a, b in pairs) / n
    cats = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    expected = sum(
        (sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n)
        for c in cats
    )
    kappa = (observed - expected) / (1 - expected) if expected < 1 else float("nan")
    return {"n": n, "observed": observed, "expected": expected, "kappa": kappa}


def fmt(x: float) -> str:
    return "n/a" if math.isnan(x) else f"{x:.3f}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", default="key.jsonl")
    ap.add_argument("--labels", default="labels.json")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()

    key: dict[tuple[str, str], dict] = {}
    with open(args.key, encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            key[(row["case_id"], row["question"])] = row

    with open(args.labels, encoding="utf-8") as fh:
        rows = json.load(fh)
    labels = {
        (row["case_id"], row["question"]): str(row["label"])
        for row in rows
        if row.get("label") is not None
    }

    missing = [k for k in key if k not in labels]
    if missing:
        print(f"MISSING {len(missing)} of {len(key)} labels. An unlabeled decision is not a pass.")
        for case_id, question in missing[:10]:
            print(f"  {case_id} :: {question}")
        raise SystemExit(1)

    pairs = [(key[k]["gold"], labels[k]) for k in key]
    overall = cohen_kappa(pairs)

    by_type: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    for k in key:
        by_type[key[k]["type"]].append((key[k]["gold"], labels[k]))

    print(f"n={overall['n']} observed={fmt(overall['observed'])} "
          f"expected={fmt(overall['expected'])} kappa={fmt(overall['kappa'])}")
    print("by question type:")
    for qtype in sorted(by_type):
        stats = cohen_kappa(by_type[qtype])
        print(f"  {qtype:<7} n={stats['n']:<3} observed={fmt(stats['observed'])} "
              f"kappa={fmt(stats['kappa'])}")

    cats = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    matrix = collections.Counter(pairs)
    width = max(8, max(len(c) for c in cats) + 2)
    print("\nconfusion, gold rows by human columns:")
    print(" " * width + "".join(f"{c:>{width}}" for c in cats))
    for gold in cats:
        row = [matrix[(gold, human)] for human in cats]
        print(f"{gold:<{width}}" + "".join(f"{v:>{width}}" for v in row))

    if args.markdown:
        print("\n| scope | n | observed | kappa |")
        print("|---|---|---|---|")
        print(f"| overall | {overall['n']} | {fmt(overall['observed'])} | {fmt(overall['kappa'])} |")
        for qtype in sorted(by_type):
            stats = cohen_kappa(by_type[qtype])
            print(f"| {qtype} | {stats['n']} | {fmt(stats['observed'])} | {fmt(stats['kappa'])} |")


if __name__ == "__main__":
    main()
