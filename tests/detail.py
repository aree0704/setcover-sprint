"""Paired per-instance body timings, excluding I/O, compilation and GC."""
from collections import defaultdict
import csv
import gc
import os
from pathlib import Path
import sys
from time import perf_counter_ns
from statistics import median
from checker import DATA, read
from run_public import cases, ROOT
from grid import configure, POLICIES


def solver(path):
    folder, _ = next(cases())
    os.environ['MAKEFUN_INPUT_DIR'] = str(folder)
    os.environ['MAKEFUN_OUTPUT_DIR'] = str(ROOT / '.work')
    os._exit = lambda code: None
    scope = {}
    exec(compile(path.read_bytes(), str(path), 'exec'), scope)
    return scope['solve']


def inputs():
    for folder, ref in cases(True):
        if not folder.name.startswith(('mix0', 'p1-', 'p2-')):
            continue
        answers = list(map(int, ref.read_text().split()))
        names = DATA / (folder.name + '.makers')
        groups = names.read_text().split() if names.exists() else [folder.name]*len(answers)
        for i, (n, rows) in enumerate(read(next(folder.glob('*.in')))):
            yield folder.name, i, groups[i], n, rows, answers[i]


def profile(name, repeats):
    program = Path(name)
    if name in POLICIES:
        configure(POLICIES[name])
        program = ROOT / 'lab/frontier.py'
    old, new = solver(ROOT / 'lab/v2.py'), solver(program)
    stats = defaultdict(list)
    gc.disable()
    with (ROOT / '.work' / (program.stem + '-' + Path(name).stem + '.tsv')).open('w') as f:
        out = csv.writer(f, delimiter='\t')
        out.writerow('batch i family n m load width spread start optimum slack old_us new_us delta'.split())
        for batch, i, kind, n, rows, optimum in inputs():
            sizes = sorted(map(len, rows), reverse=True)
            start = 0
            while start < len(rows) and sum(sizes[:start]) < n:
                start += 1
            times = [[], []]
            for r in range(repeats + 1):
                for index in ((1, 0) if r % 2 else (0, 1)):
                    run = (old, new)[index]
                    copy = rows.copy()
                    begin = perf_counter_ns()
                    answer = run(n, copy)
                    elapsed = perf_counter_ns() - begin
                    if answer != optimum:
                        raise AssertionError((batch, i, answer, optimum))
                    if r:
                        times[index].append(elapsed / 1000)
            a, b = map(median, times)
            stats[kind].append((a, b))
            out.writerow([batch, i, kind, n, len(rows), round(sum(sizes)/n, 2), sizes[0],
                          sizes[0]-sizes[-1], start, optimum, sizes[0]*optimum-n,
                          round(a, 2), round(b, 2), round(b-a, 2)])
            if i % 20 == 0:
                gc.collect()
    print(name, 'median times summed over each family, ms')
    for label, pairs in sorted(stats.items()):
        a, b = [sum(x)*.001 for x in zip(*pairs)]
        print(label, len(pairs), round(a, 2), round(b, 2), round(b-a, 2), flush=True)


if __name__ == '__main__':
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    for name in sys.argv[2:]:
        profile(name, int(sys.argv[1]))
