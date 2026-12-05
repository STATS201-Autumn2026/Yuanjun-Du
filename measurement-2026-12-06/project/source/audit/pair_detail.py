"""Reduce the pinned SO-101 records to figure counts, retaining each paired contrast."""
from collections import Counter, defaultdict
import argparse
import hashlib
import json
from pathlib import Path

def summarize(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'db1f5ef96f0bd52ccf5938efad6acdae1880a8ee24083bb5fd912c83db2defdf'
    rows = [json.loads(line) for line in raw.splitlines()]
    stops = defaultdict(Counter)
    cells = defaultdict(lambda: defaultdict(list))
    for row in sorted(rows, key=lambda r: (r['time'], r['comparison_id'])):
        a, b = row['A'], row['B']
        for arm in (a, b):
            credit = 'zero' if arm['score'] == 0 else 'full' if arm['score'] == 100 else 'partial'
            stops[arm['stopped_by']][credit] += 1
        s, t = a['score'], b['score']
        if (s == 100) != (t == 100):
            mark = 'full'
        elif s != t:
            assert min(s,t)==0 and max(s,t)<100
            mark = 'partial'
        else:
            mark = 'tie'
        pair = '/'.join(sorted((a['model'], b['model'])))
        cells[row['task']][pair].append(mark)
    assert len(rows)==len({r['comparison_id'] for r in rows})==90
    assert all(len(v)==3 for t in cells.values() for v in t.values())
    return {'stops':stops, 'contrasts':cells}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('jsonl', type=Path)
    p.add_argument('output', type=Path)
    args=p.parse_args()
    args.output.write_text(json.dumps(summarize(args.jsonl),sort_keys=True,indent=2)+'\n')
