"""Per-system training costs and validation of a simple lookup policy."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from time import process_time_ns
import gc
import os
import sys

from duplicates import load_solver
from fit6 import group
from run_public import ROOT
from validate5 import samples


def compare(seed, repeats, baseline, candidates):
    tasks = list(samples(seed))
    solve = load_solver(Path(baseline))
    for candidate in candidates:
        test = load_solver(Path(candidate))
        times = [[] for _ in tasks]
        for r in range(repeats+1):
            gc.collect()
            gc.disable()
            for i, (n, rows, answer, _) in enumerate(tasks):
                if not (i % 100):
                    gc.collect()
                pair = (test,solve) if (r+i)%2 else (solve,test)
                result = []
                for run in pair:
                    data = rows.copy()
                    start = process_time_ns()
                    actual = run(n,data)
                    result.append(process_time_ns()-start)
                    assert actual == answer, (candidate, seed, i, actual, answer)
                if r:
                    times[i].append(result[::-1] if (r+i)%2 else result)
            gc.enable()
        out = ROOT/'.work'/f'cost{seed}-{Path(candidate).stem}.tsv'
        changes = defaultdict(list)
        with out.open('w') as stream:
            for i, (n,rows,answer,label) in enumerate(tasks):
                sizes = list(map(len,rows))
                kind = group(n,rows)
                a,b = (int(median(v)) for v in zip(*times[i]))
                print(i,kind,label,n,len(rows),sum(sizes),max(sizes),min(sizes),answer,a,b,file=stream)
                changes[kind].append(b-a)
        print(out.name, 'ms change', {k:round(sum(v)*1e-6,1)
              for k,v in sorted(changes.items())},flush=True)


def data(seed, name):
    parts = defaultdict(Counter)
    path = ROOT/'.work'/f'cost{seed}-{Path(name).stem}.tsv'
    with path.open() as stream:
        for line in stream:
            i,kind,label,n,m,total,width,least,d,a,b = line.split()
            parts[kind].update(n=1,old=int(a),new=int(b))
    return parts


def fit(train, valid, methods):
    times = {m:data(train,m) for m in methods}
    unseen = {m:data(valid,m) for m in methods}
    for kind in sorted(times[methods[0]]):
        def relative(m):
            sample = times[m][kind]
            return sample['new']/sample['old']
        method = min(methods, key=relative)
        held = unseen[method][kind]
        print(kind,times[method][kind]['n'],method if relative(method)<1 else 'baseline',
              round(relative(method),4),held['n'],round(held['new']/held['old'],4))


if __name__ == '__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    args = int(sys.argv[2]),int(sys.argv[3])
    if sys.argv[1]=='fit':
        fit(*args,sys.argv[4:])
    else:
        compare(*args,sys.argv[4],sys.argv[5:])
