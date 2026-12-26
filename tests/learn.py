"""Fit within-instance linear rankings using separate generated training draws."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from random import Random
from time import process_time
import csv
import sys
import generate
from bounds5 import prepared
from checker import EXAMPLES, read, exact
from dual import raised
from run_public import ROOT

WORK = ROOT / '.work'
FEATURES = ['left', 'weight', 'live', 'rare', 'size']
SEED = 690017


def features(n, rows, answer):
    seq, choices, apart, capacity, start, floor, live, allow = prepared(n, rows)
    pos = [0]*n
    for i, x in enumerate(seq):
        pos[x] = i
    weights = raised(n, rows, seq[::-1])
    sizes = list(map(len, rows))
    top = (1 << n)-(1 << (n//2))
    full = (1 << n)-1
    values = [weights[x] for x in seq]

    @lru_cache(None)
    def fits(left, d, groups):
        if not left:
            return True
        count = left.bit_count()
        if not d or count > capacity[d] or count > d*floor + groups.bit_count():
            return False
        pivot = left.bit_length()
        probe = left & apart[pivot]
        budget = d
        while probe:
            budget -= 1
            if not budget:
                return False
            probe &= apart[probe.bit_length()]
        if d == 1:
            return any(not left & m for m, _ in choices[pivot])
        return any(fits(left & m, d-1, groups & allow[j]) for m, j in choices[pivot])

    def record(level, rest, extra, used, success):
        weight = sum(v for i, v in enumerate(values) if rest >> i & 1)
        return [level, rest.bit_count(), weight, extra.bit_count(),
                (rest & top).bit_count(), used, int(success)]

    first = []
    second = []
    for a, j in choices[n]:
        still = live & allow[j]
        win = False
        for b, k in choices[a.bit_length()]:
            rest = a & b
            extra = still & allow[k]
            count = rest.bit_count()
            if count > capacity[answer-2] or count > (answer-2)*floor+extra.bit_count():
                continue
            yes = fits(rest, answer-2, extra)
            win |= yes
            second.append(record(2, rest, extra, sizes[j]+sizes[k], yes))
        first.append(record(1, a, still, sizes[j], win))
    assert any(r[-1] for r in first)
    fits.cache_clear()
    return start, first+second


def collect(seed, count):
    generate.rng.seed(seed)
    goal = sum(exact(*instance)[1] for instance in read(EXAMPLES/'input/p1-practice.in'))
    out = WORK / f'train-{seed}.csv'
    batch = WORK / f'training-{seed}.txt'
    stats = Counter()
    begin = process_time()
    with out.open('w') as stream, batch.open('w') as f:
        writer = csv.writer(stream)
        writer.writerow(['id','kind','n','m','density','spread','width','initial',
                         'answer','level',*FEATURES,'success'])
        for i in range(count):
            while True:
                (n, rows), a, calls, kind = generate.sample(False, goal//9)
                if n >= 30 and a >= 4:
                    break
            print(n, len(rows), a, kind, file=f)
            for row in rows:
                print(*row, file=f)
            rows.sort(key=len, reverse=True)
            initial, records = features(n, rows, a)
            stats[kind] += 1
            header = [i, kind, n, len(rows), sum(map(len,rows))//n,
                      len(rows[0])-len(rows[-1]), len(rows[0]), initial, a]
            for r in records:
                writer.writerow(header+r)
            if i % 500 == 499:
                print(i+1, stats, round(process_time()-begin,2), flush=True)
    print('training data', out, stats)


def read_groups(seed):
    groups = defaultdict(list)
    with (WORK / f'train-{seed}.csv').open() as stream:
        for r in csv.DictReader(stream):
            row = tuple(int(r[k]) for k in FEATURES)
            groups[int(r['id']), int(r['level'])].append((row, int(r['success']), r))
    return groups


def estimate(groups, cols):
    # Least squares of differences between positive and negative choices.
    p = len(cols)
    matrix = [[0.0]*(p+1) for _ in cols]
    for items in groups:
        yes = [x for x,y,_ in items if y]
        no = [x for x,y,_ in items if not y]
        if not (yes and no):
            continue
        scale = 1/(len(yes)*len(no))
        for a in yes:
            for b in no:
                dx = [a[c]-b[c] for c in cols] + [-1]
                for i in range(p):
                    coefficient = dx[i]*scale
                    for j in range(p+1):
                        matrix[i][j] += coefficient*dx[j]
    for i in range(p):
        matrix[i][i] += 0.25
    for i in range(p):
        pivot = matrix[i][i]
        matrix[i] = [x/pivot for x in matrix[i]]
        for j in range(p):
            if i != j:
                factor = matrix[j][i]
                matrix[j] = [x-factor*y for x,y in zip(matrix[j],matrix[i])]
    w = [row[-1] for row in matrix]
    peak = max(map(abs,w)) or 1
    return [round(48*x/peak) for x in w]


def report(samples, cols, coeff):
    hits = cost = 0
    for items in samples:
        def rank(item):
            return sum(item[0][j]*c for j,c in zip(cols,coeff))
        best = min(i for i, (_,y,_) in enumerate(sorted(items, key=rank)) if y)
        hits += best==0
        cost += best
    return hits, cost


def fit(train, test):
    groups = [read_groups(s) for s in (train, test)]
    for level in (1,2):
        for family in ('all','dense','uniform','sparse'):
            def accept(k, v):
                r = v[0][-1]
                density = int(r['density'])
                spread = int(r['spread'])
                band = 'uniform' if spread < 2 else 'dense' if density>=9 else 'sparse'
                return k[1]==level and (family=='all' or family==band)
            trainset, valid = [[v for k,v in data.items() if accept(k,v)] for data in groups]
            print('level', level, family, len(trainset), len(valid), 'baseline',
                  report(valid, [0,2], [1000,-1]))
            for cols in ([0,1,2,3,4],[0,2,3,4],[0,2,3],[0,2]):
                coef = estimate(trainset, cols)
                print(cols, coef, report(valid, cols, coef), flush=True)
    for label, data in zip(('fit','validation'),groups):
        bands = defaultdict(Counter)
        for (serial, level), items in data.items():
            if level != 1:
                continue
            r = items[0][-1]
            spread = int(r['spread'])
            density = int(r['density'])
            b = 'equal' if not spread else 'near' if spread < 3 else 'uneven'
            gap = int(r['answer']) - int(r['initial'])
            bands[b, min(2,density//6)][gap] += 1
        for band, hist in sorted(bands.items()):
            print(label, band, hist.total(), round(hist[0]/hist.total(),3), sorted(hist.items()))


if __name__ == '__main__':
    if sys.argv[1]=='collect':
        collect(int(sys.argv[2]), int(sys.argv[3]))
    else:
        fit(int(sys.argv[2]), int(sys.argv[3]))
