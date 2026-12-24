"""Time individual searches to locate costly input families."""
import os
import sys
import time
from pathlib import Path
from checker import read
from run_public import cases, ROOT

source = Path(sys.argv[1])
scope = {}
jobs = [d for d, _ in cases(True) if d.name.startswith(('mix0', 'p1-'))]
os.environ['MAKEFUN_INPUT_DIR'] = str(jobs[0])
os.environ['MAKEFUN_OUTPUT_DIR'] = str(ROOT / '.work')
os._exit = lambda code: None
exec(compile(source.read_bytes(), str(source), 'exec'), scope)
solve = scope['solve']
results = []
for folder in jobs:
    for idx, (n, rows) in enumerate(read(next(folder.glob('*.in')))):
        counts = [sum(i in r for r in rows) for i in range(n)]
        sizes = list(map(len, rows))
        start = time.perf_counter()
        for _ in range(3):
            a = solve(n, rows.copy())
        ms = (time.perf_counter() - start)*1000/3
        group = ('small' if n <= 24 else 'fixed' if min(counts) == max(counts)
                 else 'uniform' if min(sizes) == max(sizes) else 'near' if max(sizes)-min(sizes) <= 1
                 else 'other')
        results.append((ms, group, folder.name, idx, n, len(rows), min(counts),
                        max(counts), min(sizes), max(sizes), a))
for group in sorted({r[1] for r in results}):
    times = [r[0] for r in results if r[1] == group]
    print(group, len(times), round(sum(times)/len(jobs), 2))
for t, *info in sorted(results, reverse=True)[:15]:
    print(round(t, 3), *info)
