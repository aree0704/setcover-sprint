"""Paired CPU time inside solve, and fresh whole batches of a single maker."""
import argparse
from collections import defaultdict
import gc
import os
from pathlib import Path
import sys
from time import process_time_ns
from checker import DATA, read, exact, EXAMPLES
from compare import WORK, interval, run
from duplicates import load_solver
import generate


def generate_jobs(seed, kinds, batches):
    generate.rng.seed(seed)
    cutoff = sum(exact(*c)[1] for c in read(EXAMPLES / 'input/p1-practice.in')) // 9
    for kind in kinds:
        for i in range(batches):
            samples = [generate.sample(False, cutoff, kind) for _ in range(60)]
            folder = WORK / f'family-{seed}-{kind}-{i}'
            folder.mkdir(parents=True, exist_ok=True)
            with (folder / 'batch.in').open('w') as f:
                print(len(samples), file=f)
                for (n, rows), *_ in samples:
                    print(n, len(rows), file=f)
                    for row in rows:
                        print(len(row), *row, file=f)
            answers = ''.join(str(a) + '\n' for _, a, _, _ in samples).encode()
            yield kind, folder, 'batch.out', answers


def loops(groups, files, rounds):
    solvers = [load_solver(path) for path in files]
    for family, data in sorted(groups.items()):
        times = []
        for r in range(rounds + 1):
            row = [0, 0]
            for j in ((0, 1) if r % 2 else (1, 0)):
                solve = solvers[j]
                items = [(n, rows.copy()) for n, rows, _ in data]
                gc.collect()
                gc.disable()
                start = process_time_ns()
                answers = [solve(n, rows) for n, rows in items]
                row[j] = (process_time_ns() - start) / (1000 * len(items))
                gc.enable()
                assert answers == [a for _, _, a in data]
            if r:
                times.append((*row, row[1]-row[0]))
        print(family, len(data), 'us per instance', *map(interval, zip(*times)), flush=True)


if __name__ == '__main__':
    import compare
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    parser = argparse.ArgumentParser()
    parser.add_argument('files', type=Path, nargs=2)
    parser.add_argument('--fresh', type=int)
    parser.add_argument('--batches', type=int, default=4)
    parser.add_argument('--rounds', type=int, default=20)
    parser.add_argument('--kinds', nargs='+', choices=generate.kinds, default=generate.kinds)
    args = parser.parse_args()
    workload = defaultdict(list)
    if args.fresh:
        jobs = list(generate_jobs(args.fresh, args.kinds, args.batches))
        compare.jobs = lambda suite: jobs
        run(*args.files, 'fresh', args.rounds, None)
        for label, folder, _, expected in jobs:
            for (n, rows), a in zip(read(folder / 'batch.in'), expected.split(), strict=True):
                workload[label].append((n, rows, int(a)))
    else:
        for j in range(36, 56):
            name = f'mix{j:02}'
            labels = (DATA / (name + '.makers')).read_text().split()
            answers = (DATA / (name + '.out')).read_text().split()
            for (n, rows), k, a in zip(read(DATA / name / (name + '.in')), labels, answers, strict=True):
                if k in args.kinds:
                    workload[k].append((n, rows, int(a)))
    loops(workload, args.files, args.rounds)
