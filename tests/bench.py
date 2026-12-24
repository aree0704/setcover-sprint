"""Paired, serial process measurements over a fixed workload."""
import os
import sys
import time
from math import sqrt
from pathlib import Path
from statistics import mean, stdev
from run_public import cases, ROOT


def measure(path, folder, dest, expected):
    dest.unlink(missing_ok=True)
    env = dict(os.environ, MAKEFUN_INPUT_DIR=str(folder), MAKEFUN_OUTPUT_DIR=str(dest.parent))
    start = time.monotonic()
    pid = os.posix_spawn(sys.executable, [sys.executable, '-P', '-s', str(path)], env)
    _, status, usage = os.wait4(pid, 0)
    elapsed = time.monotonic() - start
    if status or (expected is not None and dest.read_bytes() != expected):
        raise SystemExit(f'Failure on {folder.name} in {path}')
    return (usage.ru_utime + usage.ru_stime) * 1000, elapsed * 1000


def report(name, values):
    n = len(values)
    t = (12.71, 4.303, 3.183, 2.777, 2.571, 2.447, 2.365, 2.307, 2.263,
         2.229)[n-2] if n <= 11 else 2.21 if n < 20 else 2.10 if n < 31 else 2.05
    print(f'{name} {mean(values):.3f} +/- {t*stdev(values)/sqrt(n):.3f} ms')


def bench(a, b, repeats):
    programs = [Path(a).resolve(), Path(b).resolve(), Path(__file__).with_name('null.py')]
    out = ROOT / '.work' / 'timing'
    out.mkdir(parents=True, exist_ok=True)
    prefix = 'mix1' if '--holdout' in sys.argv else 'mix0'
    jobs = [(folder, ref, ref.read_bytes()) for folder, ref in cases(True)
            if folder.name.startswith((prefix, 'p1-'))]
    assert len(jobs) == 11 and (repeats is None or repeats >= 2)
    rounds = []
    worst = [0] * 3
    start = time.monotonic()
    print('CPU', os.sched_getaffinity(0), 'batches', len(jobs), prefix, a, b, flush=True)
    r = 0
    while repeats is None or r <= repeats:
        times = [[], [], []]
        for i, (folder, ref, expected) in enumerate(jobs):
            for j in ([0, 2, 1] if (i+r)%2 else [1, 2, 0]):
                cpu, wall = measure(programs[j], folder, out / ref.name,
                                    expected if j != 2 else None)
                times[j].append(cpu)
                worst[j] = max(worst[j], wall)
        if r:
            rounds.append(times)
        elif repeats is None:
            repeats = max(6, round(60 / (time.monotonic() - start)) - 1)
        r += 1
    print('95% CI by repeat, excluding one warmup. Peak wall ms', worst)
    for name, sl in [('all', slice(None)), ('mixed', slice(1, None)), ('practice', slice(1))]:
        print(name)
        for label, j, k in [('old', 0, 2), ('new', 1, 2), ('new-old', 1, 0)]:
            report(label, [mean(t[j][sl]) - mean(t[k][sl]) for t in rounds])
    report('null', [mean(t[2]) for t in rounds])
    print('rounds', repeats, 'elapsed s', round(time.monotonic() - start, 2))


if __name__ == '__main__':
    cpu = int(os.getenv('BENCH_CPU', min(os.sched_getaffinity(0))))
    if os.sched_getaffinity(0) != {cpu}:
        os.execvp('taskset', ['taskset', '-c', str(cpu), sys.executable, *sys.argv])
    args = [x for x in sys.argv[1:] if x != '--holdout']
    bench(*args[:2], int(args[2]) if len(args) > 2 else None)
