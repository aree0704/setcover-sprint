"""Serial paired solver-only diagnostics. Control for input order and GC."""
from collections import defaultdict
from duplicates import load_solver
from checker import DATA, read
from run_public import ROOT, cases
from compare import interval
from pathlib import Path
from time import process_time_ns
from statistics import median
import gc
import os
import sys


def jobs(stop):
    for folder, ref in cases(True):
        name = folder.name
        if name.startswith('mix') and int(name[3:]) < stop:
            labels = (DATA / (name+'.makers')).read_text().split()
        elif name.startswith(('p1-', 'p2-')):
            labels = [name]*len(ref.read_bytes().split())
        else:
            continue
        samples = list(read(next(folder.glob('*.in'))))
        answers = list(map(int, ref.read_bytes().split()))
        yield name, list(zip(samples,labels,answers,strict=True))


def timeit(reference, candidate, batches, repeats):
    runs = [load_solver(p) for p in (reference,candidate)]
    changes = defaultdict(list)
    for r in range(repeats+1):
        totals = defaultdict(float)
        for b,(name, cases) in enumerate(batches):
            for j in ((1,0) if (r+b)%2 else (0,1)):
                solve = runs[j]
                gc.collect()
                gc.disable()
                for (n,rows),label,a in cases:
                    copy = rows.copy()
                    t = process_time_ns()
                    result = solve(n,copy)
                    elapsed = (process_time_ns()-t)*1e-6
                    assert result == a, (candidate,n,rows,result,a)
                    dt = elapsed if j else -elapsed
                    if name.startswith('mix'):
                        totals['mixed'] += dt/(len(batches)-2)
                        totals[label] += dt/(len(batches)-2)
                    else:
                        totals[label] += dt
                gc.enable()
        if r:
            for k,v in totals.items():
                changes[k].append(v)
    print(candidate, 'change ms per batch', *(interval(changes[t]) for t in (
        'p1-practice','p2-large','mixed')), 'family contributions', 
        {k:round(median(changes[k]),3) for k in sorted(changes)},flush=True)


if __name__ == '__main__':
    os.sched_setaffinity(0,{int(os.getenv('BENCH_CPU',min(os.sched_getaffinity(0))))})
    corpus = list(jobs(int(sys.argv[1])))
    for path in sys.argv[4:]:
        timeit(Path(sys.argv[3]), Path(path), corpus, int(sys.argv[2]))
