"""Rebuild the ten set-1 episode rows from the pinned public log and course labels."""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path


FILES = {
    'interventions.csv': '465e67c0173631e45ee38b70ac4d6973132baf757670c581184aef2e806d7570',
    'success.csv': '31ec69caf93082a01fa77f2628b642f0b7961ed7fe069b889bf2c3eb07a94e3e',
    'meta/info.json': 'd7d9281aefd70620323aa6756aa02c22e5f5a6eea3e88e5ca5fdf256016bce47',
}
LABEL_HASH = 'b5d2538278ac4edaf04bf1da01f0bc7f95bd663e650dd880d7317748a546a0f4'


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected input version: {path.name}')


def rebuild(root, labels, output):
    for name, digest in FILES.items():
        verify(root / name, digest)
    verify(labels, LABEL_HASH)
    metadata = json.loads((root / 'meta/info.json').read_text())
    judgments = json.loads(labels.read_text())
    person_driven = defaultdict(list)
    with (root / 'interventions.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            person_driven[int(r['episode'])].append((int(r['start_frame']), int(r['end_frame'])))
    with (root / 'success.csv').open(newline='') as stream:
        flags = {int(row['episode']): int(row['success']) for row in csv.DictReader(stream)}
    episodes = sorted(judgments['episodes'], key=lambda row: row['episode'])
    ids = [r['episode'] for r in episodes]
    assert judgments['recording_set'] == 'set1' and ids == list(range(10))
    assert set(flags) == set(ids) and set(person_driven) <= set(ids)
    assert metadata['total_episodes'] == len(ids) and metadata['fps'] == 30
    rows = []
    for row in episodes:
        ep = row['episode']
        intervals = sorted(person_driven[ep])
        assert flags[ep] == int(not intervals)
        assert all(0 <= start < end for start, end in intervals)
        assert all(left[1] <= right[0] for left, right in zip(intervals, intervals[1:]))
        frames = sum(end - start for start, end in intervals)
        rows.append(dict(
            recording_set='set1', episode=ep, delivery_judgment=row['delivery_sequence'],
            source_autonomous_completion=flags[ep], takeover_spans=len(intervals),
            takeover_frames=frames, fps=metadata['fps'], logged_takeover_seconds=frames/metadata['fps'],
            paid_rework_minutes=None, paid_rework_status='Unknown',
        ))
    with output.open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dataset', type=Path, help='Pinned upstream set1/dataset directory')
    p.add_argument('labels', type=Path, help='Course file tape_set1_labels.json')
    p.add_argument('output', type=Path)
    a = p.parse_args()
    rebuild(a.dataset, a.labels, a.output)
