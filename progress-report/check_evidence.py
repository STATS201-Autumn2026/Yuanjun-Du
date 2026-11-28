"""Reproduce the STATS 201 pilot checks from two byte-pinned public releases."""
import argparse
import csv
import hashlib
import io
import json
import re
import tarfile
from urllib.request import Request
from collections import Counter
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

COURSE = "https://huggingface.co/datasets/DKU-STATS201-Autumn2026/yuanjun-du-robot-metrics-pilot/resolve/7603a5b8bc6e99d2eca3438f7ed47c0eedda01c0/category_audit.csv"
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
        "policies": sorted({e["model"] for e in episodes}),
        "full_credit_episodes": sum(e["score"] == 100 for e in episodes),
        "full_credit_by_stop_reason": dict(Counter(e["stopped_by"] for e in episodes if e["score"] == 100)),
        "stop_reasons": dict(Counter(e["stopped_by"] for e in episodes)),
        "all_pairs": dict(sorted(outcomes.items())),
        "unequal_scores_and_time_difference_over_one_second": dict(sorted(over_one.items())),
        "first_pair": {side:{k:example[side][k] for k in ("model","seconds","score","stopped_by")} for side in ("A","B")},
    }


PAPER = "https://arxiv.org/html/2410.23701v1"
UMD = "https://obj.umiacs.umd.edu/part-affordance/part-affordance-dataset-tools.tar.gz"
PREFIX_SIZE = 720896
CASE = "scissors_02_00000203"
HASHES = {
    "rgb.jpg": "b6b36bc3d413928841686744a8c30e2913f052e796462dcbf40cab5be9d6e72a",
    "label.mat": "5a0f399971f20d49ed4d144531b28b8cd2cb910e896c91edb7a759c9f05990ab",
}


def hardware_results(page):
    from lxml import html

    root = html.fromstring(page)
    table, = root.xpath('//*[@id="A5.T4"]')
    rows = [
        [" ".join(cell.text_content().split()) for cell in row.xpath("./td|./th")]
        for row in table.xpath(".//tr")
    ]
    assert rows[2][3:5] == ["Diffusion", "Diffusion"]
    assert rows[3][3:5] == ["No Evaluator", "BPS"]
    matched = {}
    for cells in rows:
        if len(cells) != 7 or not all(re.fullmatch(r"[0-5]/5", value) for value in cells[2:]):
            continue
        name = cells[1]
        if name in matched:
            raise ValueError(f"Duplicate object: {name}")
        matched[name] = [int(cells[i].split("/")[0]) for i in (3, 4)]
    assert len(matched) == 20
    control, evaluated = zip(*matched.values())
    return {
        "objects": len(matched),
        "trials_per_pipeline": len(matched) * 5,
        "successes_without_evaluator": sum(control),
        "successes_with_BPS": sum(evaluated),
        "objects_higher_same_lower": [
            sum(b > a for a, b in matched.values()),
            sum(b == a for a, b in matched.values()),
            sum(b < a for a, b in matched.values()),
        ],
        "per_object_success_counts_without_then_with": matched,
    }


def get_prefix():
    request = Request(UMD, headers={"Range": f"bytes=0-{PREFIX_SIZE-1}"})
    with urlopen(request, timeout=90) as response:
        if response.status != 206:
            raise RuntimeError("Partial downloads unavailable. Supply a local archive prefix.")
        data = response.read(PREFIX_SIZE)
    if len(data) != PREFIX_SIZE:
        raise ValueError("Incomplete UMD archive prefix")
    return data


def two_locations(prefix):
    from PIL import Image
    from scipy.io import loadmat

    files = {}
    expected = {f"part-affordance-dataset/tools/scissors_02/{CASE}_{k}": k for k in HASHES}
    # Stop before the intentionally truncated archive reaches its next incomplete entry.
    with tarfile.open(fileobj=io.BytesIO(prefix), mode="r|gz") as archive:
        for member in archive:
            if member.name not in expected:
                continue
            key = expected[member.name]
            data = archive.extractfile(member).read()
            if hashlib.sha256(data).hexdigest() != HASHES[key]:
                raise ValueError(f"Source changed: {member.name}")
            files[key] = data
            if len(files) == len(expected):
                break
    mask = loadmat(io.BytesIO(files["label.mat"]))["gt_label"]
    with Image.open(io.BytesIO(files["rgb.jpg"])) as image:
        assert image.size == mask.shape[::-1] == (640, 480)
    # RGB-only calls, made before opening the reference mask. x is column, y is row.
    observations = [("handle", 261, 182, 1), ("blade", 320, 238, 2)]
    return {"frame": CASE, "coordinates": [
        {"part": part, "x": x, "y": y, "rgb_call": expected_id,
         "mask_id": int(mask[y, x]), "agrees": int(mask[y, x]) == expected_id}
        for part, x, y, expected_id in observations
    ]}



PAC_REVISION = "4b254a4c0e696e3c8476df0c7009f7905a43e265"
PAC_ROWS = f"https://huggingface.co/datasets/lens-lab/pacbench/resolve/{PAC_REVISION}/ground_truth/robo_affordances.psv"
PAC_IMAGES = f"https://huggingface.co/api/datasets/lens-lab/pacbench/tree/{PAC_REVISION}/humanoid/captured_images?limit=1000"

def image_review(rows_path, tree_path):
    text = read_pinned(rows_path, PAC_ROWS, "f0e3a327beb039fc1f10b4227c07934affa84a3e14df8a95a0d221a9b7ad044e")
    if tree_path:
        tree = json.loads(Path(tree_path).read_text())
    else:
        with urlopen(PAC_IMAGES, timeout=60) as response:
            tree = json.load(response)
            if 'rel="next"' in response.headers.get("Link", ""):
                raise ValueError("Image listing spans more than one page. Supply the complete listing with --tree.")
    files = {entry["path"] for entry in tree if entry["type"] == "file"}
    rows = list(csv.DictReader(io.StringIO(text), delimiter="|"))
    eligible = [(i, r) for i, r in enumerate(rows, start=1)
                if r["affordance1"].strip() and all("humanoid/captured_images/" + r[k] in files
                for k in ("cam0_file", "cam1_file"))]
    assert len({r["cam0_file"] for _, r in eligible}) == len(eligible)
    ordered = sorted(eligible, key=lambda item: hashlib.sha256(
        ("STATS201-W6|" + item[1]["cam0_file"]).encode("utf-8")).hexdigest())
    return {"source_rows": len(rows), "matched_two_views_with_reference": len(eligible),
            "selected_for_human_review": [{"source_row": i, "cam0_file": r["cam0_file"],
                                          "cam1_file": r["cam1_file"]} for i, r in ordered[:10]]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--categories", help="local copy of the course category_audit.csv")
    parser.add_argument("--pairs", help="local copy of the publisher's results.jsonl")
    parser.add_argument("--check", choices=("pilot", "image-sample", "external"), default="pilot")
    parser.add_argument("--psv", help="local PAC Bench two-camera reference table")
    parser.add_argument("--tree", help="JSON file listing pinned PAC Bench image paths")
    parser.add_argument("--paper", type=Path, help="local Get a Grip v1 HTML")
    parser.add_argument("--archive-prefix", type=Path, help="first 720896 bytes of the UMD tools archive")
    args = parser.parse_args()
    if args.check == "image-sample":
        print(json.dumps(image_review(args.psv, args.tree), indent=2))
        raise SystemExit
    if args.check == "external":
        if args.paper:
            page = args.paper.read_bytes()
        else:
            with urlopen(PAPER, timeout=60) as response:
                page = response.read()
        prefix = args.archive_prefix.read_bytes() if args.archive_prefix else get_prefix()
        print(json.dumps({"get_a_grip": hardware_results(page), "umd": two_locations(prefix)}, indent=2))
        raise SystemExit
    categories = read_pinned(args.categories, COURSE, "311a3bbbc069731ba131a0a39ea0b0fe9e3cc86ebc27e66e9473bc2428f9fb58")
    pairs = read_pinned(args.pairs, ROBOT, "db1f5ef96f0bd52ccf5938efad6acdae1880a8ee24083bb5fd912c83db2defdf")
    print(json.dumps(audit(categories, pairs), indent=2, default=float))
