"""Independent minimum cover oracle. Count recursive calls for sampling."""
from pathlib import Path
import sys

EXAMPLES = Path(__file__).resolve().parent / 'examples'
DATA = EXAMPLES.parents[1] / '.work' / 'cases'


def read(path):
    with path.open() as f:
        for _ in range(int(next(f))):
            n, m = map(int, next(f).split())
            assert 1 <= n <= 40 and 1 <= m <= 64
            rows = []
            for _ in range(m):
                count, *row = map(int, next(f).split())
                assert len(set(row)) == len(row) == count and set(row) <= set(range(n))
                rows.append(row)
            yield n, rows
        assert not f.read()


def exact(n, rows, limit=None):
    sets = sorted({sum(2**x for x in row) for row in rows},
                  reverse=True, key=int.bit_count)
    by_point = [[s for s in sets if s >> i & 1] for i in range(n)]
    if not all(by_point):
        return -1, 1
    order = sorted(range(n), key=lambda i: len(by_point[i]))
    together = [0] * n
    for i in order:
        for s in by_point[i]:
            together[i] |= s
    calls = 0
    failed = {}

    def fits(rest, slots):
        nonlocal calls
        calls += 1
        if limit and calls > limit:
            raise OverflowError
        if not rest:
            return True
        if rest.bit_count() > capacity[slots] or failed.get(rest, 0) >= slots:
            return False
        free = rest
        bound = 0
        for i in order:
            if free >> i & 1:
                if not bound:
                    pivot = i
                bound += 1
                if bound > slots:
                    return False
                free &= ~together[i]
                if not free:
                    break
        for s in by_point[pivot]:
            if fits(rest & ~s, slots - 1):
                return True
        failed[rest] = slots
        return False

    capacity = [0]
    for s in sets:
        capacity.append(capacity[-1] + s.bit_count())
    for d in range(1, len(sets) + 1):
        if fits((1 << n) - 1, d):
            return d, calls
    raise AssertionError


if __name__ == '__main__':
    for path in sorted((EXAMPLES / 'input').glob('*.in')):
        ref = EXAMPLES / 'reference' / path.with_suffix('.out').name
        answers = list(map(int, ref.read_text().split()))
        work = []
        for i, (n, rows) in enumerate(read(path)):
            a, steps = exact(n, rows)
            if '-v' in sys.argv:
                print(i, n, len(rows), a, steps)
            assert answers[i] == a
            work.append(steps)
        assert len(work) == len(answers)
        print(path.name, len(work), sum(work), sorted(work)[-8:])
