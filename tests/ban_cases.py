"""Inspect the explicit experiment at two deliberately chosen sibling states."""
from duplicates import load_solver, oracle
from run_public import ROOT
import sys

solve = load_solver(ROOT / 'lab' / 'explicit.py')


def capture(frame, event, result):
    if event == 'return' and frame.f_code is solve.__code__:
        saved.update(frame.f_locals)


for alternative in ([0, 1], [0, 1, 2]):
    # Pivot 7 has A and B. After B, the banned A projects to {0,1,2}.
    # C either lies strictly inside that projection or coincides with it.
    a = [7, 0, 1, 2]
    b = [7, 6]
    d = [2, 3, 4, 5]
    rows = [a, b, alternative, alternative, d, d, d, [6], [6], [6]]
    dp = oracle(255, [sum(1 << x for x in r) for r in rows])
    saved = {}
    sys.setprofile(capture)
    answer = solve(8, rows)
    sys.setprofile(None)
    assert answer == dp == 3
    assert saved['rank'][7] == 8
    first, second = saved['tagged'][8] or saved['build'](8)
    left, live, _, free = second
    assert first[2] == 1 << rows.index(a)
    assert not first[2] & free
    i = left.bit_length()
    assert i in saved['rank'][:2]
    selected, = saved['tagged'][i] or saved['build'](i)
    mask, _, family, _ = selected
    exact = saved['masks'][i][mask][2]
    assert family & free and exact & first[2]
    assert bool(exact & free) == (len(alternative) == 3)
    # Earlier success can bypass this sibling, so call the real walk directly.
    assert saved['walk'](left, 2, live, free)
    assert not saved['walk'](left, 2, live, free & ~family)
    print('passed', alternative, 'available family members', (family & free).bit_count())
