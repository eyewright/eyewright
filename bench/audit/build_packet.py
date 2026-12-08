"""Build a blind 100-decision audit packet from the eyewright bench cases.

One decision per case, 25 cases per workflow, questions cycled so each
workflow's five question types are represented evenly. The gold labels go to
key.jsonl and never enter packet.html.
"""
import argparse
import json
import random
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(here.parent / "cases.jsonl"))
    ap.add_argument("--out", default=str(here))
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--per-workflow", type=int, default=25)
    args = ap.parse_args()

    cases = [json.loads(line) for line in open(args.cases, encoding="utf-8")]
    rng = random.Random(args.seed)

    by_workflow: dict[str, list[dict]] = {}
    for case in cases:
        by_workflow.setdefault(case["workflow"], []).append(case)

    items: list[dict] = []
    key: list[dict] = []
    for workflow in sorted(by_workflow):
        pool = sorted(by_workflow[workflow], key=lambda c: c["id"])
        rng.shuffle(pool)
        chosen = pool[: args.per_workflow]
        questions = list(chosen[0]["questions"].keys())
        for i, case in enumerate(chosen):
            question = questions[i % len(questions)]
            spec = case["questions"][question]
            criteria = spec.get("criteria")
            if criteria is None:
                if spec["type"] == "noul":
                    criteria = {"false": "No", "true": "Yes"}
                elif spec["type"] == "score":
                    criteria = ["0", "1", "2", "3"]
                else:
                    criteria = {}
            gold = case["gold"][question]["label"]
            items.append(
                {
                    "idx": len(items),
                    "case_id": case["id"],
                    "workflow": workflow,
                    "question": question,
                    "type": spec["type"],
                    "instructions": spec["instructions"],
                    "criteria": criteria,
                    "state": case["state"],
                }
            )
            key.append(
                {
                    "case_id": case["id"],
                    "question": question,
                    "type": spec["type"],
                    "gold": str(gold),
                }
            )

    out = Path(args.out)
    packet = {"seed": args.seed, "items": items}
    (out / "packet.json").write_text(json.dumps(packet, indent=2), encoding="utf-8")
    with open(out / "key.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for row in key:
            fh.write(json.dumps(row) + "\n")

    template = (out / "template.html").read_text(encoding="utf-8")
    html = template.replace("/*__PACKET__*/", json.dumps(packet))
    (out / "packet.html").write_text(html, encoding="utf-8")

    print(f"items={len(items)} workflows={len(by_workflow)} per_workflow={args.per_workflow}")
    for workflow in sorted(by_workflow):
        print(f"  {workflow}: {sum(1 for i in items if i['workflow'] == workflow)}")


if __name__ == "__main__":
    main()
