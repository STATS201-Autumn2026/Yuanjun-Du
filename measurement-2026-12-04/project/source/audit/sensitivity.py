"""Count participant-level direction changes from the HARMONIC trial audit."""
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path


def counts(trials, threshold, complete):
    result = Counter()
    for person in sorted({trial['person'] for trial in trials}):
        rates = []
        for mode in (0, 1):
            runs = [r for r in trials if r['person'] == person and r['mode'] == mode]
            if complete and len(runs) != 5:
                break
            time = sum(r['active_ns'][threshold] for r in runs)
            successes = sum(r['correct'] for r in runs)
            if not successes:
                raise ValueError(f'Undefined time per correct pickup for {person}, mode {mode}')
            rates.append((Fraction(time, len(runs)), Fraction(time, successes)))
        if len(rates) == 2:
            direct, assisted = rates
            signs = tuple('lower' if a < d else 'higher' if d < a else 'tie'
                          for d, a in zip(direct, assisted))
            result['/'.join(signs)] += 1
    return dict(sorted(result.items()))


if __name__ == '__main__':
    audit = json.loads(Path(sys.argv[1]).read_text())
    trials = [row for row in audit['trials'] if not row['issues']]
    assert audit['archive_sha256'] == '6565540819ad1dd6af1ad16eae16da4622060657c9632d8f4dc20598e1c933e5'
    output = {t: {name: counts(trials, t, complete) for name, complete in
                  [('all', False), ('complete', True)]} for t in ['5', '10', '15']}
    Path(sys.argv[2]).write_text(json.dumps(output, indent=2) + '\n')
