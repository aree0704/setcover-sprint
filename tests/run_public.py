"""Run one process per example. Also usable from outside the repository."""
from pathlib import Path
import os
import sys
import subprocess
import time
from checker import EXAMPLES, DATA

ROOT = EXAMPLES.parents[1]


def cases(generated=False):
    sources = sorted((EXAMPLES / 'input').glob('*.in'))
    if not sources:
        raise SystemExit('Copy the contest kit folder examples to tests/examples first')
    for source in sources:
        folder = ROOT / '.work' / 'public' / source.stem
        folder.mkdir(parents=True, exist_ok=True)
        (folder / source.name).write_bytes(source.read_bytes())
        yield folder, EXAMPLES / 'reference' / source.with_suffix('.out').name
    if generated:
        paths = sorted(DATA.glob('*.out'))
        if not paths:
            raise SystemExit('Run tests/generate.py first')
        for ref in paths:
            yield DATA / ref.stem, ref


def verify(program, generated):
    output = Path(os.getenv('MAKEFUN_OUTPUT_DIR', ROOT / 'out')).resolve()
    output.mkdir(exist_ok=True, parents=True)
    totals = {}
    failures = 0
    for folder, ref in cases(generated):
        dest = output / ref.name
        dest.unlink(missing_ok=True)
        start = time.perf_counter()
        result = subprocess.run([sys.executable, '-P', '-s', str(program.resolve())],
                                env=dict(os.environ, MAKEFUN_INPUT_DIR=str(folder),
                                         MAKEFUN_OUTPUT_DIR=str(output)))
        elapsed = time.perf_counter() - start
        expected = ref.read_bytes()
        if result.returncode or not dest.exists() or dest.read_bytes() != expected:
            failures += 1
            print('FAIL', ref.name)
        group = 'public' if ref.parent != DATA else ref.stem.rstrip('0123456789')
        count, worst = totals.get(group, (0, 0))
        totals[group] = count + len(expected.splitlines()), max(worst, elapsed)
        if group != 'mix':
            print(ref.name, round(1000 * elapsed, 2), 'ms')
    print(program, 'instances and max wall s', totals, 'failures', failures)
    return failures


if __name__ == '__main__':
    args = [Path(x) for x in sys.argv[1:] if x != '--all']
    errors = sum(verify(p, '--all' in sys.argv) for p in args or [ROOT / 'main.py'])
    sys.exit(int(bool(errors)))
