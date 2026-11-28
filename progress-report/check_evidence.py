"""Reproduce the STATS 201 pilot checks from two byte-pinned public releases."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

COURSE = "https://huggingface.co/datasets/DKU-STATS201-Autumn2026/yuanjun-du-robot-metrics-pilot/resolve/c7d816d87accfdb4c412a35a8a45faeb00a9e51e/category_audit.csv"
ROBOT = "https://huggingface.co/datasets/ishneet/so101-pairwise-eval/resolve/e4fceebd42a9c5fc6ae78f5a79745f732acea5bb/results.jsonl"


def read_pinned(path, url, digest):
    if path:
        data = Path(path).read_bytes()
    else:
        with urlopen(url, timeout=45) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Input differs from the cited release: {url}")
    return data.decode("utf-8-sig")


def audit(categories, pairs):
    rows = list(csv.DictReader(io.StringIO(categories)))
    slots = Counter(int(r["recorded_affordance_slots"]) for r in rows)
    assert set(slots) <= {0, 1, 2, 3}
    assert len({r["row_id"] for r in rows}) == len(rows)
    trials = [json.loads(line, parse_float=Decimal) for line in pairs.splitlines() if line]
    assert len({r["comparison_id"] for r in trials}) == len(trials)
    episodes = [r[side] for r in trials for side in ("A", "B")]
    assert len({e["merged_episode_index"] for e in episodes}) == len(episodes)
    outcomes = Counter()
    over_one = Counter()
    for pair in trials:
        a, b = pair["A"], pair["B"]
        dt = a["seconds"] - b["seconds"]
        ds = a["score"] - b["score"]
        if dt == 0 and ds == 0:
            outcomes["both_tied"] += 1
        elif dt == 0:
            outcomes["time_only_tied"] += 1
        elif ds == 0:
            outcomes["score_only_tied"] += 1
        else:
            direction = "shorter_scored_higher" if dt * ds < 0 else "shorter_scored_lower"
            outcomes[direction] += 1
            if abs(dt) > 1:
                over_one[direction] += 1
    example = next(r for r in trials if r["comparison_id"] == "20261021-212653_normal_table_01")
    return {
        "category_rows": len(rows), "rows_by_populated_slots": dict(sorted(slots.items())),
        "label_bearing_rows": len(rows) - slots[0], "populated_slots": sum(k*v for k,v in slots.items()),
        "comparisons": len(trials), "episodes": len(episodes), "scenes": len({r["scene"] for r in trials}),
        "tasks": len({r["task_id"] for r in trials}),
        "stop_reasons": dict(Counter(e["stopped_by"] for e in episodes)),
        "all_pairs": dict(sorted(outcomes.items())),
        "unequal_scores_and_time_difference_over_one_second": dict(sorted(over_one.items())),
        "first_pair": {side:{k:example[side][k] for k in ("model","seconds","score","stopped_by")} for side in ("A","B")},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--categories", help="local copy of the course category_audit.csv")
    parser.add_argument("--pairs", help="local copy of the publisher's results.jsonl")
    args = parser.parse_args()
    categories = read_pinned(args.categories, COURSE, "311a3bbbc069731ba131a0a39ea0b0fe9e3cc86ebc27e66e9473bc2428f9fb58")
    pairs = read_pinned(args.pairs, ROBOT, "db1f5ef96f0bd52ccf5938efad6acdae1880a8ee24083bb5fd912c83db2defdf")
    print(json.dumps(audit(categories, pairs), indent=2, default=float))
