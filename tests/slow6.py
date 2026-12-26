"""Work distribution, dense cut and actual recursive calls on the chosen batches."""
from collections import Counter
from pathlib import Path
from statistics import median
import gc
import os
import sys
from time import process_time_ns

from duplicates import load_solver
from fit6 import group
from quick5 import jobs


def nodes(frame, event, arg):
    if event == 'call' and frame.f_code.co_name in ('cover','walk','visit'):
        totals[frame.f_code.co_name] += 1


def analyze(batches, paths, rounds):
    runs = [load_solver(Path(p)) for p in paths]
    values = []
    kinds = Counter()
    for name, cases in batches:
        for i, ((n,rows),label,a) in enumerate(cases):
            sizes = sorted(map(len, rows), reverse=True)
            mode = group(n,rows)
            dense = n>16 and (n>24 or len(rows)>24) and mode=='dense' and sum(sizes[:2])<n
            times = [[] for _ in runs]
            gc.collect()
            gc.disable()
            for r in range(rounds+1):
                for j in (range(len(runs)) if (i+r)%2 else reversed(range(len(runs)))):
                    arg = rows.copy()
                    t = process_time_ns()
                    result = runs[j](n,arg)
                    elapsed = process_time_ns()-t
                    if r:
                        times[j].append(elapsed)
                    assert result==a
            gc.enable()
            result = [median(t)*1e-6 for t in times]
            calls = []
            for solve in runs:
                totals.clear()
                sys.setprofile(nodes)
                assert solve(n,rows.copy())==a
                sys.setprofile(None)
                calls.append(totals.total())
            values.append((name,i,label,n,len(rows),sum(sizes)/n,sizes[0],sizes[-1],a,mode,dense,result,calls))
    for subset in ('p1-practice','p2-large','mix','dense'):
        selected = [v for v in values if (v[10] and v[0].startswith('mix') if subset=='dense'
                    else v[0].startswith(subset))]
        if not selected:
            continue
        order = sorted(selected,key=lambda v:v[-2][0], reverse=True)
        print(subset,len(order),'totals ms',*[round(sum(v),2) for v in zip(*(q[-2] for q in order))],
              'calls',*[sum(v) for v in zip(*(q[-1] for q in order))])
        print('top tenth', Counter(q[9] for q in order[:len(order)//10]),
              'share', round(sum(q[-2][0] for q in order[:len(order)//10])/sum(q[-2][0] for q in order),3))
        for q in order[:6]:
            print(*q[:5],round(q[5],1),*q[6:10],*[round(t,3) for t in q[-2]],q[-1])
    for kind in sorted(set(q[2] for q in values if q[0].startswith('mix'))):
        print(kind,*[sum(v) for v in zip(*(q[-1] for q in values if q[2]==kind))])


if __name__ == '__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    totals = Counter()
    analyze(list(jobs(int(sys.argv[1]))),sys.argv[3:],int(sys.argv[2]))
