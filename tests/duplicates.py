"""Union DP against small systems with equal and nearly equal rows."""
from collections import Counter
import gc
from pathlib import Path
import os
from random import Random
import sys
from run_public import ROOT, cases


def load_solver(path):
    folder, _ = next(cases())
    os.environ['MAKEFUN_INPUT_DIR'] = str(folder)
    os.environ['MAKEFUN_OUTPUT_DIR'] = str(ROOT / '.work')
    os._exit = lambda status: None
    scope = {}
    exec(compile(path.read_bytes(), str(path), 'exec'), scope)
    # A validation process survives hundreds of thousands of instances.
    gc.enable()
    return scope['solve']


def oracle(full, masks):
    costs = {0: 0}
    for mask in masks:
        for old, d in list(costs.items()):
            new = old | mask
            if d + 1 < costs.get(new, 100):
                costs[new] = d + 1
    return costs.get(full, -1)


def samples():
    rng = Random(372913)
    rand = rng.randrange
    for n in range(5, 10):
        full = (1 << n) - 1
        for trial in range(40000):
            masks = []
            for _ in range(rand(5, 13)):
                mode = rand(10)
                if not masks or mode < 4:
                    mask = rand(full + 1)
                    if trial % 2:
                        mask &= rand(full + 1)
                else:
                    mask = rng.choice(masks)
                    if mode < 9:
                        mask ^= 1 << rand(n)
                masks.append(mask)
            if trial % 4:
                covered = 0
                for mask in masks:
                    covered |= mask
                for i in range(n):
                    if not covered >> i & 1:
                        masks[rand(len(masks))] |= 1 << i
            rng.shuffle(masks)
            yield n, masks


def main():
    files = [Path(p) for p in sys.argv[1:]] or [ROOT / 'main.py']
    solvers = [(path, load_solver(path)) for path in files]
    answers = Counter()
    repeated = near = 0
    for n, masks in samples():
        expected = oracle((1 << n) - 1, masks)
        answers[expected] += 1
        repeated += len(set(masks)) < len(masks)
        near += any((a ^ b).bit_count() == 1 for i, a in enumerate(masks) for b in masks[:i])
        rows = [[i for i in range(n) if s >> i & 1] for s in masks]
        for path, solve in solvers:
            actual = solve(n, rows.copy())
            if actual != expected:
                raise AssertionError((path, n, masks, expected, actual))
    print('Passed', answers.total(), 'per solver', len(files), 'solvers')
    print('Repeated', repeated, 'distance one', near, 'answers', answers)


if __name__ == '__main__':
    main()
