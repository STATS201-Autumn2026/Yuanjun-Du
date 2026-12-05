"""Count project labels in recording set 1 of the tape-handover audit.

Run with Python 3: python3 check_tape_labels.py tape_set1_labels.json
Each episode counts once. This reproduces label counts, not a second video review.
"""
import argparse
import json
from collections import Counter
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("labels", type=Path)
    args = parser.parse_args()
    data = json.loads(args.labels.read_text(encoding="utf-8"))
    rows = data["episodes"]
    if data["recording_set"] != "set1" or sorted(r["episode"] for r in rows) != list(range(10)):
        raise ValueError("Expected one row for each episode, 0 through 9, in set 1.")
    outcomes = ("Observed delivery", "Visible miss", "Unresolved")
    counts = Counter()
    for row in rows:
        last, sequence = row["last_frame_on_table"], row["delivery_sequence"]
        if last not in ("Yes", "No", "Unresolved") or sequence not in outcomes:
            raise ValueError(f"Unknown label for episode {row['episode']}")
        counts[last, sequence] += 1

    opening_on_table = sum(row["opening_frame_on_table"] == "Yes" for row in rows)
    print(f"Roll visible on the table in the opening frame: {opening_on_table}/{len(rows)}")
    print("Ending on the table | Confirmed delivery | Visible miss | Unresolved")
    for last in ("Yes", "No", "Unresolved"):
        print(last, *(counts[last, outcome] for outcome in outcomes), sep=" | ")
    print("All episodes", *(sum(n for (_, label), n in counts.items() if label == outcome)
                            for outcome in outcomes), sep=" | ")


if __name__ == "__main__":
    main()
