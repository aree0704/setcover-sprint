"""Alternate each opening policy against v2, using the whole-process timer."""
import argparse
import os
from pathlib import Path
import sys
from compare import run, WORK, ROOT

POLICIES = {
    'off': (0, 0, 0, 2, 0),
    'full2': (2, 0, 0, 2, 0),
    'full3': (3, 0, 0, 2, 0),
    'broad': (2, 5, 2, 4, 0),
    'medium': (2, 7, 4, 5, 0),
    'dense': (2, 9, 5, 5, 0),
    'tight': (2, 11, 8, 6, 0),
    'unique': (2, 9, 5, 5, 1),
    'third': (3, 9, 5, 5, 0),
    'third_unique': (3, 9, 5, 5, 1),
    'room': (2, 0, 5, 5, 0),
    'degree': (2, 9, 0, 4, 0),
}


def configure(values):
    for name, value in zip(('LEVELS', 'DENSITY', 'SLACK', 'MIN', 'UNIQUE'), values, strict=True):
        os.environ['OPEN_' + name] = str(value)


if __name__ == '__main__':
    cpu = int(os.getenv('BENCH_CPU', min(os.sched_getaffinity(0))))
    if os.sched_getaffinity(0) != {cpu}:
        os.execvp('taskset', ['taskset', '-c', str(cpu), sys.executable, *sys.argv])
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='*')
    parser.add_argument('--rounds', type=int, default=48)
    parser.add_argument('--suite', default='tune')
    args = parser.parse_args()
    for name in args.names or POLICIES:
        config = POLICIES[name] if name in POLICIES else tuple(map(int, name.split(',')))
        print('Opening policy', name, config, flush=True)
        configure(config)
        with (WORK / (name + '-' + args.suite + '.log')).open('w') as log:
            run(ROOT / 'lab/v2.py', ROOT / 'lab/frontier.py', args.suite, args.rounds, log)
