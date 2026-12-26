"""Independently compare the three weight-ordering hypotheses."""
import os
import sys
from compare import run, ROOT, WORK

os.sched_setaffinity(0, {int(os.getenv('BENCH_CPU', min(os.sched_getaffinity(0))))})
for p, b, r in [(0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,1,1)]:
    os.environ.update(PIVOT=str(p), BREAK=str(b), ROOT=str(r))
    name = f'weighted-{p}{b}{r}'
    print(name, flush=True)
    with (WORK / (name+'.log')).open('w') as log:
        run(ROOT/'lab/v4.py', ROOT/'lab/weighted.py', 'tune', int(sys.argv[1]), log)
