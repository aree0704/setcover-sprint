"""Exercise every opening policy on the public and generated oracle batches."""
from pathlib import Path
from checker import read
from run_public import cases, ROOT
from duplicates import load_solver
from grid import configure, POLICIES


def check(path):
    solve = load_solver(path)
    count = 0
    for folder, ref in cases(True):
        inputs = read(next(folder.glob('*.in')))
        for case, expected in zip(inputs, ref.read_bytes().split(), strict=True):
            actual = solve(*case)
            if actual != int(expected):
                raise AssertionError((path, folder, count, actual, expected))
            count += 1
    return count


if __name__ == '__main__':
    import sys
    for name, setting in POLICIES.items():
        configure(setting)
        print(name, check(ROOT / 'lab/frontier.py'), flush=True)
    for filename in sys.argv[1:]:
        print(filename, check(Path(filename)), flush=True)
