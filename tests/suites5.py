"""Run each saved solver against each additional seeded corpus."""
from pathlib import Path
import sys
import check_fresh
import confirm
from checker import read
from duplicates import load_solver
from validate5 import samples
from run_public import cases


def suites():
    for folder, ref in cases(True):
        for (n, rows), a in zip(read(next(folder.glob('*.in'))), ref.read_bytes().split(), strict=True):
            yield 'main', n, rows, int(a)
    for _,folder,_,expected in confirm.jobs(None):
        for (n, rows), a in zip(read(next(folder.glob('*.in'))), expected.split(), strict=True):
            yield 'previous confirmation', n, rows, int(a)
    for _, _, inputs, expected in check_fresh.jobs():
        for (n, rows), a in zip(inputs, expected, strict=True):
            yield 'families', n, rows, int(a)
    for seed in (690017,690019):
        for n, rows, a, kind in samples(seed):
            yield str(seed), n, rows, a


if __name__ == '__main__':
    from collections import Counter
    solvers = [(path, load_solver(Path(path))) for path in sys.argv[1:]]
    assert solvers
    totals = Counter()
    for label, n, rows, expected in suites():
        for path, solve in solvers:
            actual = solve(n, rows.copy())
            if actual != expected:
                raise AssertionError((path, label, totals[label], n, rows, actual, expected))
        totals[label] += 1
        if totals[label] % 2000 == 0:
            print(totals,flush=True)
    print('All passed', len(solvers), 'solvers', totals.total(), totals)
