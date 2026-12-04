"""Rebuild figure data from the publisher's SO-101 JSONL, the HARMONIC audit
output and the project's saved video labels. Uses only the standard library."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path

def pairs(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'db1f5ef96f0bd52ccf5938efad6acdae1880a8ee24083bb5fd912c83db2defdf'
    tasks = defaultdict(lambda: [0, 0, 0])
    wins = defaultdict(lambda: [Counter(), Counter()])
    additional = agreement = full_attempts = timeouts = 0
    for line in raw.splitlines():
        row = json.loads(line)
        arms = [row[k] for k in ('A','B')]
        scores = [a['score'] for a in arms]
        band = [0 if s == 0 else 2 if s == 100 else 1 for s in scores]
        direction = lambda xy: (xy[1] > xy[0]) - (xy[1] < xy[0])
        full = [s == 100 for s in scores]
        full_attempts += sum(full)
        timeouts += sum(a['stopped_by']=='time limit' for a in arms)
        f, s = map(direction, (full, scores)); agreement += s == direction(band)
        counts = tasks[row['task']]
        counts[0]+=1; counts[1]+= f != 0; counts[2]+= s != 0
        models = tuple(sorted(a['model'] for a in arms))
        for idx, d in enumerate((f,s)):
            if d: wins[models][idx][arms[int(d>0)]['model']] += 1
        if s and not f:
            assert min(scores)==0 and 0<max(scores)<100
            additional+=1
        if row['comparison_id']=='20261021-230721_cluttered___green_mat___very_bright_02':
            example=[(a['model'],a['score'],a['seconds'],a['stopped_by']) for a in arms]
    assert sum(r[0] for r in tasks.values())==90 and agreement==90 and additional==34
    assert all(v[0].most_common(1)[0][0]==v[1].most_common(1)[0][0] for v in wins.values())
    return dict(tasks=dict(sorted(tasks.items())),example=example,additional=additional,agree=agreement,
                full_attempts=full_attempts,timeouts=timeouts,matchups=len(wins))

def operator(path):
    h=json.loads(path.read_text())
    assert h['archive_sha256']=='6565540819ad1dd6af1ad16eae16da4622060657c9632d8f4dc20598e1c933e5'
    cases=[r for r in h['trials'] if not r['issues']]
    assert len(cases)==447
    people=sorted({r['person'] for r in cases})
    points=[]
    for t in ['5','10','15']:
        tallies=Counter(); complete=Counter()
        for p in people:
            values=[]
            for m in (0,1):
                g=[r for r in cases if r['person']==p and r['mode']==m]
                successes=sum(r['correct'] for r in g)
                assert successes>0
                secs=Fraction(sum(r['active_ns'][t] for r in g),10**9)
                values.append((secs/len(g),secs/successes,len(g),successes))
            a,b=values
            direction=tuple('lower' if y<x else 'higher' if y>x else 'equal' for x,y in zip(a[:2],b[:2]))
            tallies[direction]+=1
            if a[2]==5 and b[2]==5: complete[direction]+=1
            if t=='10':
                points.append(dict(id=p,direct=list(map(float,a[:2])),assist=list(map(float,b[:2])),
                                   correct=[a[3],b[3]],attempts=[a[2],b[2]]))
        assert sorted(tallies.values())==[2,5,17] and complete[('lower','higher')]==2
        assert [r['person'] for r in h['thresholds_in_hundredths'][t]['people'] if r['per_attempt']!=r['per_correct']]==['p100','p113']
    pooled=[]
    for m in (0,1):
        g=[r for r in cases if r['mode']==m]; n=len(g); c=sum(r['correct'] for r in g)
        total=sum(r['active_ns']['10'] for r in g)/1e9
        pooled.append([n,c,total/n,total/c])
    return dict(people=points,pooled=pooled,planned=480,observed=len(cases))

def video(path):
    r=json.loads(path.read_text())
    cells=Counter((x['last_frame_on_table'],x['delivery_sequence']) for x in r['episodes'])
    assert sorted(cells.values())==[2,2,3,3]
    return [dict(id=x['episode'],end=x['last_frame_on_table'],sequence=x['delivery_sequence']) for x in r['episodes']]

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('so101','harmonic','labels','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(dict(so=pairs(a.so101),harmonic=operator(a.harmonic),tape=video(a.labels)),indent=2)+'\n')
