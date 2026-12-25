"""Revision 4 paired comparisons, including both large public inputs."""
import argparse
from collections import defaultdict
from math import sqrt
import os
from pathlib import Path
from statistics import mean, stdev
import sys
import time

from bench import measure
from checker import DATA, read
from run_public import ROOT, cases

WORK = ROOT / '.work'


def family_jobs(start, stop):
    grouped = defaultdict(list)
    for i in range(start, stop):
        name = f'mix{i:02}'
        groups = (DATA / (name + '.makers')).read_text().split()
        answers = (DATA / (name + '.out')).read_text().split()
        inputs = read(DATA / name / (name + '.in'))
        for case, family, answer in zip(inputs, groups, answers, strict=True):
            grouped[family].append((case, answer))
    for family, items in sorted(grouped.items()):
        chunks = (len(items) + 63) // 64
        for i in range(chunks):
            batch = items[i::chunks]
            folder = WORK / 'families' / f'{family}{start}-{i}'
            folder.mkdir(parents=True, exist_ok=True)
            with (folder / 'batch.in').open('w') as f:
                print(len(batch), file=f)
                for (n, rows), _ in batch:
                    print(n, len(rows), file=f)
                    for row in rows:
                        print(len(row), *row, file=f)
            expected = ''.join(a + '\n' for _, a in batch).encode()
            yield family, folder, 'batch.out', expected


def jobs(suite):
    if suite in ('kinds', 'reserved-kinds'):
        yield from family_jobs(*( (0, 36) if suite == 'kinds' else (36, 56) ))
        return
    for folder, ref in cases(True):
        name = folder.name
        if name.startswith('mix'):
            index = int(name[3:])
            if suite in ('tune', 'full') and index < 10:
                group = 'mixed'
            elif suite in ('unused', 'full') and index >= 36:
                group = 'unused'
            elif suite == 'middle' and 10 <= index < 36:
                group = 'middle'
            else:
                continue
        elif suite in ('tune', 'full', 'public') and name in ('p1-practice', 'p2-large'):
            group = name.split('-')[1]
        elif suite == 'stress' and name.startswith('hard'):
            group = 'stress'
        else:
            continue
        yield group, folder, ref.name, ref.read_bytes()


def interval(values):
    n = len(values)
    factor = (12.71, 4.303, 3.183, 2.777, 2.571, 2.447, 2.365, 2.307,
              2.263, 2.229)[n-2] if n <= 11 else 2.21 if n < 20 else 2.10 if n < 31 else 2.05 if n < 60 else 2.01
    return f'{mean(values):.4f}±{factor * stdev(values) / sqrt(n):.4f}'


def run(old, new, suite, repeats, log):
    work = list(jobs(suite))
    assert repeats >= 2 and work
    out = WORK / 'timing'
    out.mkdir(parents=True, exist_ok=True)
    programs = [old.resolve(), new.resolve(), Path(__file__).with_name('null.py')]
    records = defaultdict(list)
    peaks = [0, 0, 0]
    start = time.monotonic()
    print(old, new, suite, len(work), 'batches', repeats, 'rounds', flush=True)
    for r in range(repeats + 1):
        totals = defaultdict(list)
        for i, (label, folder, filename, expected) in enumerate(work):
            order = (0, 2, 1) if (i+r) % 2 else (1, 2, 0)
            cpu = [0] * 3
            for j in order:
                cpu[j], wall = measure(programs[j], folder, out / filename,
                                       expected if j != 2 else None)
                peaks[j] = max(peaks[j], wall)
            if r:
                totals[label].append(cpu)
                if log:
                    print(new, r, label, folder.name, *cpu, file=log)
        for label, samples in totals.items():
            a, b, null = map(mean, zip(*samples))
            records[label].append((a-null, b-null, b-a, null))
    print('group old new change null (ms, 95% CI)')
    for label, values in records.items():
        print(label, *map(interval, zip(*values)))
    print('peak wall ms', *map(lambda x: round(x, 2), peaks),
          'elapsed', round(time.monotonic()-start, 2), flush=True)


if __name__ == '__main__':
    cpu = int(os.getenv('BENCH_CPU', min(os.sched_getaffinity(0))))
    if os.sched_getaffinity(0) != {cpu}:
        os.execvp('taskset', ['taskset', '-c', str(cpu), sys.executable, *sys.argv])
    parser = argparse.ArgumentParser()
    parser.add_argument('old', type=Path)
    parser.add_argument('new', type=Path, nargs='+')
    parser.add_argument('--rounds', type=int, default=48)
    parser.add_argument('--suite', default='tune', choices=('tune', 'middle', 'full', 'unused',
                        'public', 'stress', 'kinds', 'reserved-kinds'))
    parser.add_argument('--log')
    args = parser.parse_args()
    log = (WORK / args.log).open('w') if args.log else None
    for path in args.new:
        run(args.old, path, args.suite, args.rounds, log)
    if log:
        log.close()
