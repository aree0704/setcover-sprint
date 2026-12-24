"""Check every nonempty family of distinct subsets on up to four points."""
import os
from pathlib import Path
import sys
from run_public import ROOT, cases

folder, _ = next(cases())
os.environ['MAKEFUN_INPUT_DIR'] = str(folder)
os.environ['MAKEFUN_OUTPUT_DIR'] = str(ROOT / '.work')
os._exit = lambda code: None
entry = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'main.py'
scope = {}
exec(compile(entry.read_bytes(), str(entry), 'exec'), scope)
total = 0
for n in range(1, 5):
    full = (1 << n) - 1
    rows = [[i for i in range(n) if s >> i & 1] for s in range(full + 1)]
    for family in range(1, 1 << len(rows)):
        costs = {0: 0}
        instance = []
        for s, row in enumerate(rows):
            if family >> s & 1:
                instance.append(row)
                for mask, d in list(costs.items()):
                    costs[mask | s] = min(costs.get(mask | s, n + 1), d + 1)
        answer = scope['solve'](n, instance)
        if costs.get(full, -1) != answer:
            raise AssertionError((n, family, answer, costs))
        total += 1
print(total, 'families passed')
