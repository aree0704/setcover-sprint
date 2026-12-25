"""Recheck saved homogeneous batches and optionally time the whole corpus."""
from pathlib import Path
from checker import read, exact
from duplicates import load_solver
from run_public import ROOT
import compare
import os
import sys


def jobs():
    for source in sorted((ROOT / '.work').glob('family-*/batch.in')):
        label = source.parent.name.split('-')[2]
        samples = list(read(source))
        expected = [exact(n, rows)[0] for n, rows in samples]
        yield source, label, samples, expected


def verify(files):
    solvers = [(p, load_solver(p)) for p in files]
    count = batches = 0
    for source, _, samples, expected in jobs():
        for (n, rows), answer in zip(samples, expected, strict=True):
            for path, solve in solvers:
                actual = solve(n, rows.copy())
                if actual != answer:
                    raise AssertionError((source, count, path, actual, answer))
            count += 1
        batches += 1
    assert batches
    print('Fresh inputs', batches, 'batches', count, 'cases per solver', len(files), 'solvers')


def timed(_):
    for source, label, _, expected in jobs():
        answers = ''.join(str(a) + '\n' for a in expected).encode()
        yield label, source.parent, 'batch.out', answers


if __name__ == '__main__':
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if sys.argv[1] == 'verify':
        verify(list(map(Path, sys.argv[2:])))
    else:
        compare.jobs = timed
        compare.run(Path(sys.argv[1]), Path(sys.argv[2]), 'saved', int(sys.argv[3]), None)
