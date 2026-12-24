"""Reproducible local proxy. Maker proportions and cutoffs are estimates."""
from random import Random
from itertools import product
from collections import Counter
from checker import read, exact, DATA, EXAMPLES

rng = Random(27182818)
pick = rng.choice
draw = rng.randint
kinds = ('sizes', 'chance', 'partition', 'graph', 'count', 'figure', 'small')


def words(base, length):
    points = list(product(range(base), repeat=length))
    return [{i for i, y in enumerate(points) if sum(a != b for a, b in zip(x, y)) <= 1}
            for x in points]


def figure():
    kind = draw(0, 3)
    if kind == 0:
        q = pick([3, 5])
        # Affine lines completed with their points at infinity.
        rows = [{x*q + (a*x+b) % q for x in range(q)} | {q*q+a}
                for a in range(q) for b in range(q)]
        rows += [{x*q+y for y in range(q)} | {q*q+q} for x in range(q)]
        rows.append(set(range(q*q, q*q+q+1)))
    elif kind == 1:
        rows = words(*pick([(2, 5), (3, 3), (2, 4)]))
    elif kind == 2:
        rows = [{x-1, y-1, (x^y)-1} for x in range(1, 16)
                for y in range(x+1, 16) if y < x^y]
    else:
        side = pick([5, 6])
        moves = pick([{1}, {5}, {1, 2}])
        board = list(product(range(side), repeat=2))
        rows = [{i for i, (a, b) in enumerate(board)
                 if (a-x)**2 + (b-y)**2 in moves | {0}} for x, y in board]
    n = max(set.union(*rows)) + 1 - draw(0, 3)
    rng.shuffle(rows)
    return n, [s & set(range(n)) for s in rows[draw(0, 2):]]


def graph(n, degree):
    edges = {tuple(sorted((i, (i+j) % n))) for i in range(n)
             for j in range(1, degree//2+1)}
    if degree % 2:
        edges.update((i, i+n//2) for i in range(n//2))
    pairs = sorted(edges)
    for _ in range(5*len(edges)):
        i, j = rng.sample(range(len(pairs)), 2)
        a, b = pairs[i]
        c, d = pairs[j]
        if draw(0, 1):
            c, d = d, c
        p, q = tuple(sorted((a, c))), tuple(sorted((b, d)))
        if len({a, b, c, d}) == 4 and p not in edges and q not in edges:
            edges.remove(pairs[i])
            edges.remove(pairs[j])
            edges.update([p, q])
            pairs[i], pairs[j] = p, q
    rows = [{i} for i in range(n)]
    for a, b in edges:
        rows[a].add(b)
        rows[b].add(a)
    return rows


def shuffle(n, rows):
    perm = rng.sample(range(n), n)
    rows = [[perm[i] for i in sorted(s)] for s in rows]
    rng.shuffle(rows)
    for row in rows:
        rng.shuffle(row)
    return n, rows


def make(kind, large=False, impossible=False):
    n = 40 if large else draw(pick([30, 38, 38, 38]), 40)
    m = 64 if large else draw(pick([42, 60, 60, 60]), 64)
    rows = []
    if kind == 'small':
        n, m = draw(2, 24), draw(2, 24)
        sizes = range(1, n//2+1)
    elif kind == 'sizes':
        lo, hi = pick([(k, k) for k in (3, 4, 5, 6, 8)] +
                      [(2, 6), (3, 7), (4, 8), (3, 9), (5, 10)])
        sizes = range(lo, hi+1)
    elif kind == 'chance':
        p = draw(8, 24)
        rows = [{i for i in range(n) if draw(1, 100) <= p} for _ in range(m)]
    elif kind == 'partition':
        k = draw(5, 11)
        rows = [set(range(i, n, k)) for i in range(k)]
        if draw(0, 1):
            rows[0].remove(0)
            rows[0].add(1)
        sizes = list(map(len, rows))
    elif kind == 'count':
        m = 54 if large else draw(42, 54)
        c = draw(3, 6)
        rows = [set() for _ in range(m)]
        for i in range(n):
            for j in rng.sample(range(m), c):
                rows[j].add(i)
    elif kind == 'graph':
        d = draw(3, 7)
        rows = graph(n, d)
        sizes = [d+1]
    else:
        n, rows = figure()
        sizes = list(map(len, rows))
    while len(rows) < m:
        rows.append(set(rng.sample(range(n), pick(sizes))))
    counts = Counter(x for row in rows for x in row)
    for i in range(n):
        if not counts[i]:
            options = [(s, x) for s in rows for x in sorted(s) if counts[x] > 1]
            if options:
                s, x = pick(options)
                s.remove(x)
                counts[x] -= 1
            else:
                s = pick(rows)
            s.add(i)
            counts[i] += 1
    if impossible:
        x = rng.randrange(n)
        for s in rows:
            if x in s:
                spare = sorted(set(range(n)) - s)
                s.remove(x)
                if spare:
                    s.add(pick(spare))
    return shuffle(n, rows)


def edges():
    singles = [{i % 40} for i in range(64)]
    chain = [{i, i+1} for i in range(38)]
    halves = [set(range(15)), set(range(15, 30))]
    distract = [set(range(8)) | set(range(15, 23)), set(range(8, 14)) | set(range(23, 29))]
    yield 30, halves + distract + [{i} for i in range(11)]
    yield 40, singles
    yield 40, [set(range(39))] + [set(rng.sample(range(39), 8)) for _ in range(63)]
    yield 39, chain + chain[:16]
    yield 14, [{0, i} for i in range(1, 14)]
    yield 1, [{0}]*26 + [set()]*22
    yield 40, [set(range(40))] + [set(rng.sample(range(40), 8)) for _ in range(63)]
    yield 40, [set(range(38))]
    yield 8, [set(range(8))]
    for b, d, extras in [(3, 3, 6), (2, 5, 18)]:
        rows = words(b, d)
        yield b**d, rows + [set(sorted(s)[1:]) for s in rows[:extras]]
    yield 31, [set()]*32


def misses(case, answer):
    n, rows = case
    masks = [sum(1 << i for i in r) for r in rows]
    full = (1 << n)-1
    for trial in range(21):
        if trial:
            rng.shuffle(masks)
        r = full
        for _ in range(answer):
            r &= ~max(masks, key=lambda s: (r & s).bit_count())
            if not r:
                return False
    states = {full: 0}
    for row in rows:
        mask = sum(1 << i for i in row)
        for r, d in list(states.items()):
            left = r & ~mask
            states[left] = min(d+1, states.get(left, n+1))
        states = {x: states[x] for x in sorted(states, key=int.bit_count)[:24]}
    return states.get(0, n+1) > answer


def write(name, batch):
    folder = DATA / name
    folder.mkdir(parents=True, exist_ok=True)
    rng.shuffle(batch)
    with (folder / (name+'.in')).open('w') as f:
        print(len(batch), file=f)
        for (n, rows), a, w, kind in batch:
            print(n, len(rows), file=f)
            for row in rows:
                print(len(row), *row, file=f)
    (DATA / (name+'.out')).write_text(''.join(f'{a}\n' for _, a, _, _ in batch))
    print(name, len(batch), sum(t[2] for t in batch), Counter(t[3] for t in batch), flush=True)


def sample(large, cutoff, kind=None, bad=False, tricky=False):
    while True:
        label = kind or rng.choices(kinds, [26, 17, 15, 16, 20, 4, 2])[0]
        case = make(label, large, bad)
        try:
            a, w = exact(*case, cutoff)
        except OverflowError:
            continue
        if not tricky or (a > 0 and misses(case, a)):
            return case, a, w, label


def generate():
    goal = sum(exact(*c)[1] for c in read(EXAMPLES / 'input/p1-practice.in'))
    print('practice calls', goal)
    for i in range(56):
        batch = [sample(False, goal//9, k) for k in kinds]
        batch += [sample(False, goal//9, bad=True) for _ in range(draw(3, 6))]
        batch += [sample(False, goal//9, tricky=True) for _ in range(2)]
        size = draw(50, 63)
        while len(batch) < size:
            batch.append(sample(False, goal//9))
        weight = sum(t[2] for t in batch)
        while abs(weight-goal) > goal//14:
            t = sample(False, goal//9)
            j = (min if weight < goal else max)(range(15, size), key=lambda j: batch[j][2])
            if abs(weight+t[2]-batch[j][2]-goal) < abs(weight-goal):
                weight += t[2]-batch[j][2]
                batch[j] = t
        write(f'mix{i:02}', batch)
    special = [shuffle(*c) for c in edges()]
    write('edges', [(c, *exact(*c), 'edge') for c in special] +
          [sample(False, goal//10, kinds[i%7], i < 4) for i in range(52)])
    write('one', [sample(False, goal//90)])
    for i in range(3):
        heavy = []
        while len(heavy) < 60:
            t = sample(True, goal//6)
            if t[2] > goal//45:
                heavy.append(t)
        write(f'hard{i}', heavy)


if __name__ == '__main__':
    generate()
