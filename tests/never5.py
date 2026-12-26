"""Final mixed data drawn after tuning. Distinct from revision 4 and ranking data."""
import os
from pathlib import Path
import sys
import generate
import compare
import confirm
from checker import read
from duplicates import load_solver
from run_public import ROOT

DATA = ROOT / '.work' / 'never5'
SEED = 412759853
COUNT = 32


def prepare():
    generate.DATA = DATA
    generate.rng.seed(SEED)
    original = generate.write

    def save(name, batch):
        original(name, batch)
        if name == f'mix{COUNT-1:02}':
            raise confirm.Done

    generate.write = save
    try:
        generate.generate()
    except confirm.Done:
        pass


def jobs(_):
    for i in range(COUNT):
        name = f'mix{i:02}'
        yield 'never', DATA / name, name + '.out', (DATA / (name + '.out')).read_bytes()


def verify(files):
    solvers = [(name,load_solver(Path(name))) for name in files]
    total = 0
    for _, folder, _, expected in jobs(None):
        for (n,rows), a in zip(read(next(folder.glob('*.in'))), expected.split(), strict=True):
            for name, solve in solvers:
                assert solve(n, rows.copy()) == int(a), (name, total)
            total += 1
    print('Unseen', total, 'instances per solver',len(solvers),'solvers')


if __name__ == '__main__':
    os.sched_setaffinity(0,{int(os.getenv('BENCH_CPU',min(os.sched_getaffinity(0))))})
    if sys.argv[1]=='prepare':
        prepare()
    elif sys.argv[1]=='verify':
        verify(sys.argv[2:])
    else:
        compare.jobs = jobs
        compare.run(Path(sys.argv[1]), Path(sys.argv[2]), 'never', int(sys.argv[3]), None)
