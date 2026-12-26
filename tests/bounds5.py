"""Hold pivot and row order fixed when comparing bounds, including exact LP."""
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from time import process_time
import csv
import sys

from checker import DATA, read
from dual import dual, multiply, raised
from run_public import ROOT


def cases(first, stop):
    for j in range(first, stop):
        name = f'mix{j:02}'
        labels = (DATA / (name+'.makers')).read_text().split()
        answers = (DATA / (name+'.out')).read_text().split()
        for i, ((n, rows), label, a) in enumerate(zip(
                read(DATA / name / (name+'.in')), labels, answers, strict=True)):
            if int(a) > 0:
                yield name, i, n, sorted(rows, key=len, reverse=True), label, int(a)


def prepared(n, rows):
    score = [0]*n
    for row in rows:
        for x in row:
            score[x] += len(row)+2
    seq = sorted(range(n), key=score.__getitem__, reverse=True)
    pos = [0]*n
    for i, x in enumerate(seq):
        pos[x] = i
    full = (1 << n) - 1
    sets = [sum(1 << pos[x] for x in row) for row in rows]
    apart = [full]*(n+1)
    tables = [{} for _ in range(n+1)]
    for j, row in enumerate(rows):
        mask = sets[j]
        for x in row:
            i = pos[x]+1
            tables[i][((1 << i)-1) & ~mask] = j
            apart[i] &= ~mask
    lists = []
    for table in tables:
        keep = []
        for mask in sorted(sorted(table), key=int.bit_count):
            if all(mask & better != better for better, _ in keep):
                keep.append((mask, table[mask]))
        lists.append(keep)
    size = list(accumulate(map(len, rows), initial=0))
    start = next(k for k, c in enumerate(size) if c >= n)
    b = max(1, len(rows[start-1])-1)
    if len(rows[0])-len(rows[-1]) >= 3 and size[-1] >= 9*n:
        b = max(1, b-1)
    live = 0
    hits = [0]*n
    for row in rows:
        excess = len(row)-b
        if excess <= 0:
            break
        for j, x in enumerate(row):
            hits[x] |= (live+1) << (j % excess)
        live = ((live+1) << excess)-1
    allow = []
    for row in rows:
        v = live
        for x in row:
            v &= ~hits[x]
        allow.append(v)
    return seq, lists, apart, size, start, b, live, allow


def weight_sum(weights):
    blocks = []
    for start in range(0, len(weights), 8):
        t = [0]
        for value in weights[start:start+8]:
            t.extend([s+value for s in t])
        blocks.append(t)

    def evaluate(left):
        total = 0
        for t in blocks:
            total += t[left & 255]
            left >>= 8
            if not left:
                break
        return total
    return evaluate


def evaluate(n, rows, answer, data, kind, weights):
    seq, lists, apart, size, start, floor, live, allow = data
    full = (1 << n)-1
    if weights is not None:
        cost = weight_sum([weights[x] for x in seq])
        loads = sorted((sum(weights[x] for x in row) for row in rows), reverse=True)
        caps = list(accumulate(loads, initial=0))
        while caps[start] < sum(weights):
            start += 1
    groups = kind == 'groups'
    nodes = 0

    def walk(left, d, remaining):
        nonlocal nodes
        nodes += 1
        pivot = left.bit_length()
        probe = left & apart[pivot]
        occupied = 1
        while probe:
            occupied += 1
            if occupied > d:
                return False
            probe &= apart[probe.bit_length()]
        limit = d-1
        for mask, j in lists[pivot]:
            rest = left & mask
            length = rest.bit_count()
            if not length:
                return True
            if length > size[limit]:
                continue
            if groups:
                extra = remaining & allow[j]
                if length > floor*limit+extra.bit_count():
                    continue
            else:
                extra = 0
            if weights is not None and cost(rest) > caps[limit]:
                continue
            if d == 2:
                if any(not rest & other for other, _ in lists[rest.bit_length()]):
                    return True
            elif walk(rest, limit, extra):
                return True
        return False

    counts = Counter()
    assert start <= answer
    for d in range(start, answer+1):
        nodes = 0
        assert walk(full, d, live) == (d == answer)
        counts[d] = nodes
    return start, counts[answer-1], counts[answer], sum(counts.values())


def run(first, stop):
    summary = defaultdict(Counter)
    times = Counter()
    output = ROOT / '.work' / f'bounds{first}-{stop}.csv'
    with output.open('w') as stream:
        write = csv.writer(stream)
        write.writerow('mix case maker bound optimum initial proof feasible all objective'.split())
        for batch, i, n, rows, kind, answer in cases(first, stop):
            data = prepared(n, rows)
            rare = data[0][::-1]
            for mode, fn in (
                    ('size', lambda: None), ('groups', lambda: None),
                    ('raise', lambda: raised(n, rows, rare)),
                    ('multi60', lambda: multiply(n, rows, 6, 60)),
                    ('multi120', lambda: multiply(n, rows, 6, 120)),
                    ('multi240', lambda: multiply(n, rows, 6, 240)),
                    ('exact', lambda: dual(n, rows)[0])):
                t = process_time()
                weights = fn()
                times[mode] += process_time()-t
                result = evaluate(n, rows, answer, data, mode, weights)
                root, proof, feasible, total = result
                obj = (sum(weights)/max(sum(weights[x] for x in r) for r in rows)
                       if weights else n/len(rows[0]))
                write.writerow([batch, i, kind, mode, answer, *result, obj])
                for group in ('total', kind):
                    summary[group, mode].update(instances=1, proof=proof, feasible=feasible,
                        total=total, right=int(root==answer), objective=obj)
    print('maker bound cases proof feasible total right meanObjective')
    for (kind, mode), c in sorted(summary.items()):
        print(kind, mode, c['instances'], c['proof'], c['feasible'], c['total'],
              c['right'], round(c['objective']/c['instances'], 4))
    print('setup seconds', times)


if __name__ == '__main__':
    run(*map(int, sys.argv[1:]))
