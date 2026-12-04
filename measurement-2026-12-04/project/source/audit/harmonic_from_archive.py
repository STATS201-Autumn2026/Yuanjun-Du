"""Reproduce the HARMONIC joystick audit from the official text archive.

python3 analyze.py harmonic_1.0.0_text.tar.gz results.json
No third-party packages required. An active second is one second of recorded
axis deflection above threshold. All eligible attempts contribute their time.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import re
import tarfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


DEADBANDS = (5, 10, 15)  # hundredths of one joystick-axis unit
PLANNED_RUNS = {f"{i:03d}" for i in range(20)}
INPUTS = {"morsel.yaml", "control_mode.txt", "ada_joy.csv"}
PAPER = "https://doi.org/10.1177/02783649211050677"
ARCHIVE_URL = "https://drive.google.com/file/d/1G4_fGdH0fB_8JCHj4vCEfcaej-oXs7M4/view"


def joystick_trace(payload):
    times = {band: 0 for band in DEADBANDS}
    previous = None
    count = 0
    for row in csv.DictReader(io.StringIO(payload.decode())):
        stamp = Decimal(row["timestamp"]) * 1_000_000_000
        if not stamp.is_finite() or stamp != stamp.to_integral_value():
            raise ValueError("timestamp is not an exact integer number of nanoseconds")
        now = int(stamp)
        axes = [float(row["axes_" + axis]) for axis in "xyz"]
        if not all(math.isfinite(value) for value in axes):
            raise ValueError("nonfinite axis value")
        if previous is not None:
            then, level = previous
            if now < then:
                raise ValueError("out-of-order timestamp")
            for band in DEADBANDS:
                if level > band / 100:
                    times[band] += now - then
        previous = now, max(map(abs, axes))
        count += 1
    if count < 2:
        raise ValueError("fewer than two joystick samples")
    return times, count


def read_trials(path):
    trials = defaultdict(dict)
    hashes = {}
    errors = defaultdict(list)
    duplicates = 0
    with gzip.open(path, "rb") as stream:
        with tarfile.open(fileobj=stream, mode="r|", bufsize=1024 * 1024) as archive:
            for entry in archive:
                parts = entry.name.strip("/").split("/")
                if len(parts) < 4 or parts[2] != "run" or not re.fullmatch(r"p\d+", parts[1]):
                    continue
                if not re.fullmatch(r"\d{3}", parts[3]):
                    continue
                key = (parts[1], parts[3])
                row = trials[key]  # Count a run even if all measurement files are absent.
                if len(parts) != 6 or parts[4] != "text_data" or parts[-1] not in INPUTS or not entry.isfile():
                    continue
                payload = archive.extractfile(entry).read()
                digest = hashlib.sha256(payload).digest()
                if entry.name in hashes:
                    if hashes[entry.name] != digest:
                        raise ValueError("conflicting duplicate " + entry.name)
                    duplicates += 1
                    continue
                hashes[entry.name] = digest
                filename = parts[-1]
                try:
                    if filename == "morsel.yaml":
                        match = re.search(rb"^goal_success:\s*(true|false)[ \t\r]*$", payload, re.M | re.I)
                        if match is None:
                            raise ValueError("no boolean goal_success")
                        row["correct"] = match[1].lower() == b"true"
                    elif filename == "control_mode.txt":
                        mode = int(payload)
                        if mode not in range(4):
                            raise ValueError("unknown control mode")
                        row["mode"] = mode
                    else:
                        row["active_ns"], row["samples"] = joystick_trace(payload)
                except (ValueError, KeyError, ArithmeticError) as exc:
                    errors[key].append(f"{filename}: {exc}")
        # Read through the gzip trailer to validate the CRC.
        while stream.read(1024 * 1024):
            pass
    rows = []
    for (person, run), raw in sorted(trials.items()):
        if run not in PLANNED_RUNS:
            raise ValueError(f"unexpected run number: {person}/{run}")
        faults = list(errors[(person, run)])
        for field in ("mode", "correct", "active_ns"):
            if field not in raw:
                faults.append("unavailable " + field)
        rows.append({"person": person, "run": run, **raw, "issues": faults})
    return rows, duplicates


def direction(change):
    return "less" if change < 0 else "more" if change > 0 else "equal"


def compare(rows, people, band):
    totals = defaultdict(lambda: [0, 0, 0])
    for row in rows:
        if not row["issues"]:
            group = totals[row["person"], row["mode"]]
            group[0] += 1
            group[1] += int(row["correct"])
            group[2] += row["active_ns"][band]
    pairs = []
    for person in sorted(people):
        direct, assisted = totals[person, 0], totals[person, 1]
        n0, s0, t0 = direct
        n1, s1, t1 = assisted
        # Cross-multiplication compares unrounded rates without floating-point ties.
        by_attempt = direction(t1*n0 - t0*n1) if n0 and n1 else None
        by_correct = direction(t1*s0 - t0*s1) if s0 and s1 else None
        pairs.append(dict(person=person, direct=direct, assisted=assisted,
                          per_attempt=by_attempt, per_correct=by_correct))
    return pairs


def count_directions(pairs):
    return dict(sorted(Counter(
        f'{p["per_attempt"]}/{p["per_correct"]}' for p in pairs
        if p["per_attempt"] is not None and p["per_correct"] is not None
    ).items()))


def summarize(rows, duplicate_count):
    people = {r["person"] for r in rows}
    missing = {}
    for person in sorted(people):
        gaps = sorted(PLANNED_RUNS - {r["run"] for r in rows if r["person"] == person})
        if gaps:
            missing[person] = gaps
    usable = [r for r in rows if not r["issues"]]
    by_mode = {}
    for mode in range(4):
        group = [r for r in usable if r["mode"] == mode]
        by_mode[mode] = dict(trials=len(group), correct=sum(r["correct"] for r in group))
    sensitivity = {}
    for band in DEADBANDS:
        pairs = compare(rows, people, band)
        full = [p for p in pairs if p["direct"][0] == p["assisted"][0] == 5]
        sensitivity[band] = dict(
            all_directions=count_directions(pairs),
            five_attempts_each_directions=count_directions(full),
            paired_five_attempts_each=len(full), people=pairs)
    return dict(
        paper=PAPER, source_archive=ARCHIVE_URL, primary_threshold=0.10,
        pair_vector_fields=["eligible attempts", "correct targets", "active nanoseconds"],
        direction_key="mode 1 minus mode 0: per attempt / per correct target",
        participants=len(people), planned_per_person=20, logged=len(rows), eligible=len(usable),
        duplicate_measurement_files=duplicate_count, missing_run_ids=missing,
        by_mode=by_mode, thresholds_in_hundredths=sensitivity, trials=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows, duplicates = read_trials(args.archive)
    result = summarize(rows, duplicates)
    with args.archive.open("rb") as f:
        result["archive_sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
    result["archive_bytes"] = args.archive.stat().st_size
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Participants, logged, eligible:", result["participants"], result["logged"], result["eligible"])
    print("Direction counts at 0.10:", result["thresholds_in_hundredths"][10]["all_directions"])


if __name__ == "__main__":
    main()
