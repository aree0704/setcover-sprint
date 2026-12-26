"""Independent final seeds and a separate check of the short program path."""
from pathlib import Path
import os
import sys
import compare
import never5
from checker import read
from run_public import ROOT

DATA = ROOT / '.work' / 'never6'
SEED = 827034119
COUNT = 40


def small():
    result = []
    for source in sorted((ROOT / '.work').glob('family-*-small-*/batch.in')):
        for n, rows in read(source):
            if n <= 13:
                result.append((n, rows))
    assert result
    return result


def tiny(_):
    from checker import exact
    data = small()
    for i in range(0, len(data), 60):
        group = data[i:i+60]
        folder = ROOT / '.work' / 'tiny6' / str(i)
        folder.mkdir(parents=True, exist_ok=True)
        with (folder/'tiny.in').open('w') as f:
            print(len(group),file=f)
            for n,rows in group:
                print(n,len(rows),file=f)
                for row in rows:
                    print(len(row),*row,file=f)
        answers = ''.join(f'{exact(n,rows)[0]}\n' for n,rows in group).encode()
        yield 'up to 13', folder, 'tiny.out', answers


def public(_):
    for folder, expected in compare.cases():
        yield folder.name, folder, expected.name, expected.read_bytes()


if __name__ == '__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    never5.DATA, never5.SEED, never5.COUNT = DATA, SEED, COUNT
    if sys.argv[1] == 'prepare':
        never5.prepare()
    elif sys.argv[1] == 'verify':
        never5.verify(sys.argv[2:])
    else:
        mode, baseline, new, rounds = sys.argv[1:]
        compare.jobs = {'never': never5.jobs, 'tiny': tiny, 'public':public}[mode]
        compare.run(Path(baseline),Path(new),mode,int(rounds),None)
