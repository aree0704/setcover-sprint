"""An independent mixed confirmation set with the same sampling rules."""
from pathlib import Path
import os
import sys
import generate
import compare
from checker import read
from duplicates import load_solver
from run_public import ROOT

DATA = ROOT / '.work' / 'confirm'


class Done(Exception):
    pass


def prepare():
    generate.DATA = DATA
    generate.rng.seed(2585047)
    original = generate.write

    def save(name, batch):
        original(name, batch)
        if name == 'mix19':
            raise Done

    generate.write = save
    try:
        generate.generate()
    except Done:
        pass


def jobs(_):
    for i in range(20):
        name = f'mix{i:02}'
        yield 'confirmation', DATA / name, name + '.out', (DATA / (name + '.out')).read_bytes()


if __name__ == '__main__':
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if sys.argv[1] == 'prepare':
        prepare()
    elif sys.argv[1] == 'verify':
        solvers = [(p, load_solver(Path(p))) for p in sys.argv[2:]]
        count = 0
        for _, folder, _, expected in jobs(None):
            for (n, rows), a in zip(read(next(folder.glob('*.in'))), expected.split(), strict=True):
                for path, solve in solvers:
                    assert solve(n, rows.copy()) == int(a), (path, folder, count)
                count += 1
        print('Confirmation', count, 'cases per solver', len(solvers), 'solvers')
    else:
        compare.jobs = jobs
        compare.run(Path(sys.argv[1]), Path(sys.argv[2]), 'confirmation', int(sys.argv[3]), None)
