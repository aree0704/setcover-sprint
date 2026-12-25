"""Cross-check both large-instance orderings by expanding tiny union-DP cases."""
from collections import Counter
from pathlib import Path
from random import Random
import sys
from duplicates import load_solver, oracle

rng = Random(585749)
paths = list(map(Path, sys.argv[1:])) or [Path('main.py')]
solvers = [(p, load_solver(p)) for p in paths]
counts = Counter()


def expand(masks, blocks):
    rows = []
    for mask in masks:
        row = [x for i, block in enumerate(blocks) if (mask >> i) & 1 for x in block]
        rng.shuffle(row)
        rows.append(row)
    return rows


for trial in range(12000):
    k = rng.randint(7, 10)
    full = (1 << k) - 1
    base = [1 << x for x in range(k)]
    # Uniform two-block rows exercise retries. Other cases have unequal sizes.
    style = trial % 4
    if style == 0:
        base = [(1 << x) | (1 << ((x + 1) % k)) for x in range(k)]
    for _ in range(rng.randint(4, 11)):
        size = 2 if style == 0 else rng.randint(1, 3)
        base.append(sum(1 << x for x in rng.sample(range(k), size)))
    if style == 3 and trial % 7 == 0:
        base = [mask & ~1 for mask in base]
    expected = oracle(full, base)
    # Duplicate points and rows preserve the original optimum.
    copies = (30 + k - 1) // k
    n = copies * k if style == 0 else rng.randint(30, 40)
    points = list(range(n))
    rng.shuffle(points)
    blocks = [points[i::k] for i in range(k)]
    count = rng.randint(48, 64) if style != 2 else rng.randint(28, 40)
    masks = base + rng.choices(base, k=count - len(base))
    rng.shuffle(masks)
    rows = expand(masks, blocks)
    lengths = list(map(len, rows))
    if expected < 0:
        label = 'absent'
    elif expected < 5 or sum(lengths) < 6 * n:
        label = 'regular'
    elif max(lengths) - min(lengths) >= 2 and sum(lengths) >= 9 * n:
        label = 'ordered' if expected * max(lengths) >= n + 5 else 'tight'
    else:
        label = 'retry enabled'
    counts[label] += 1
    for path, solve in solvers:
        actual = solve(n, rows.copy())
        if actual != expected:
            raise AssertionError((path, trial, rows, actual, expected))
print('Expanded cases per solver', counts.total(), len(solvers), 'solvers', counts)
