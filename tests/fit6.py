"""Fit two-row priority to measured full subtree times on generated examples."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import median
import gc
import os
import sys

from duplicates import load_solver
from run_public import ROOT
from validate5 import samples


def group(n, rows):
    widths = list(map(len, rows))
    spread = max(widths) - min(widths)
    if not spread:
        return 'regular'
    if spread < 3:
        return 'near'
    mass = sum(widths)
    return 'sparse' if mass < 6*n else 'medium' if mass < 9*n else 'dense'


def collect(seed, repeats):
    solve = load_solver(ROOT / 'lab' / 'subtrees.py')
    out = ROOT / '.work' / f'times{seed}.tsv'
    counts = Counter()

    def record(n, width, limit, floor, trials, masks, apart):
        for j, (left, live, win, elapsed) in enumerate(trials):
            index = limit, j
            if index not in attrs:
                pivot = left.bit_length()
                rare = (left >> (n//2)).bit_count()
                conflict = (left & apart[pivot]).bit_count()
                attrs[index] = (left.bit_count(), live.bit_count(), rare,
                                pivot, conflict, len(masks[pivot]), win, left, live)
            costs[index].append(elapsed)
    solve.__globals__['record'] = record
    gc.disable()
    with out.open('w') as stream:
        for i, (n, rows, answer, label) in enumerate(samples(seed)):
            if i % 100 == 0:
                gc.collect()
            attrs = {}
            costs = defaultdict(list)
            for _ in range(repeats):
                assert solve(n, rows.copy()) == answer
            category = group(n, rows)
            counts[category] += 1
            for (limit, j), fields in attrs.items():
                values = costs[limit, j]
                assert len(values) == repeats
                print(i, category, limit, answer, j, *fields, int(median(values)), file=stream)
    gc.enable()
    print(out, counts, flush=True)


def read_data(seed):
    trials = defaultdict(list)
    failed = Counter()
    with (ROOT / '.work' / f'times{seed}.tsv').open() as stream:
        for line in stream:
            i, kind, d, a, j, *data = line.split()
            row = tuple(map(int, data))
            if d != a:
                failed[kind] += row[-1]
            else:
                trials[kind, i].append(row)
    groups = defaultdict(list)
    for (kind, i), states in trials.items():
        assert any(r[6] for r in states)
        groups[kind].append(states)
    return groups, failed


def objective(rows, coef):
    # A successful call also costs its measured time. All earlier failures
    # contribute their full costs. An all-failed budget has constant cost.
    if coef is None:
        results = rows
    else:
        w, g, r, p, c, m = coef
        results = sorted(rows, key=lambda a: (
            w*a[0] + g*a[1] + r*a[2] + p*a[3] + c*a[4] + m*a[5],
            -a[1], a[7], a[8]))
    total = 0
    for state in results:
        total += state[-1]
        if state[6]:
            break
    return total


BASE = (4, -1, 0, 0, 0, 0)


def fit(train, valid):
    data, failures = read_data(train)
    test, omitted = read_data(valid)
    for k in sorted(data):
        candidates = [(4,g,r,0,0,0) for g,r in product(range(-5,2),range(-2,6))]
        candidates += [(0,-1,0,0,0,0),(1,0,0,0,0,0),None]

        def cost(coef):
            return sum(objective(rows,coef) for rows in data[k])

        ranked = sorted(candidates, key=cost)
        best = ranked[0]
        candidates = [best]
        for v in [p for p in ranked if p][:5]:
            for j in range(3,6):
                for a in (-3,-1,1,3):
                    candidates.append((*v[:j],a,*v[j+1:]))
        refined = min(candidates, key=cost)
        print(k, len(data[k]), len(test[k]), 'fixed ms', round(failures[k]*1e-6,2),
              round(omitted[k]*1e-6,2))
        for option in dict.fromkeys([BASE,None,best,refined,ranked[1]]):
            print(' ', option, round(cost(option)*1e-6,3),
                  round(sum(objective(r,option) for r in test[k])*1e-6,3), flush=True)


if __name__ == '__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    if sys.argv[1]=='collect':
        collect(int(sys.argv[2]),int(sys.argv[3]))
    else:
        fit(int(sys.argv[2]),int(sys.argv[3]))
