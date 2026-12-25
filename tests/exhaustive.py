"""Check every nonempty family of distinct subsets on up to four points."""
from pathlib import Path
import sys
from run_public import ROOT
from duplicates import load_solver

files = [Path(p) for p in sys.argv[1:]] or [ROOT / 'main.py']
solvers = [(path, load_solver(path)) for path in files]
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
        for path, solve in solvers:
            answer = solve(n, instance.copy())
            if costs.get(full, -1) != answer:
                raise AssertionError((path, n, family, answer, costs))
        total += 1
print(total, 'families passed for each of', len(files), 'solvers')
