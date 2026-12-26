"""Verify learning draws and count recursive calls on validation only."""
from collections import Counter
from pathlib import Path
from duplicates import load_solver
from run_public import ROOT
import sys


def samples(seed):
    with (ROOT/'.work'/f'training-{seed}.txt').open() as f:
        for line in f:
            n, m, a, label = line.split()
            yield int(n), [list(map(int,next(f).split())) for _ in range(int(m))], int(a), label


def count(frame, event, arg):
    global budget
    if event != 'call' or frame.f_code.co_name not in ('walk','cover'):
        return
    parent = frame.f_back
    if parent.f_code.co_name != frame.f_code.co_name:
        while parent.f_code.co_name != 'solve':
            parent = parent.f_back
        state = parent.f_locals
        budget = state['limit'] if 'limit' in state else state['size']
    nodes[budget] += 1


if __name__ == '__main__':
    seed = int(sys.argv[1])
    for name in sys.argv[2:]:
        solve = load_solver(Path(name))
        total = Counter()
        for n,rows,a,label in samples(seed):
            nodes = Counter()
            if seed == 690019 and '--verify' not in sys.argv:
                sys.setprofile(count)
            result = solve(n,rows)
            sys.setprofile(None)
            assert result == a, (n,rows,result,a)
            total.update(cases=1, feasible=nodes[a], proof=nodes[a-1], all=nodes.total())
        print(name, total, flush=True)
