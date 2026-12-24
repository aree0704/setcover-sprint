"""Sample Python phases on the 11 timing batches. Run only on local entries."""
from collections import Counter
from pathlib import Path
from run_public import cases, ROOT
import os
import signal
import sys
import time

path = Path(sys.argv[1]).resolve()
source = path.read_bytes()
filename = str(path)
jobs = [d for d, _ in cases(True) if d.name.startswith(('mix0', 'p1-'))]
out = ROOT / '.work' / 'profile'
out.mkdir(exist_ok=True, parents=True)
os.environ['MAKEFUN_OUTPUT_DIR'] = str(out)
samples = Counter()


def record(sig, frame):
    if frame.f_code.co_filename == filename:
        samples[frame.f_code.co_name, frame.f_lineno] += 1
    else:
        samples['driver', 0] += 1


def per_call_us(func, count):
    start = time.process_time()
    for _ in range(count):
        func()
    return (time.process_time() - start) * 1e6 / count


def import_os():
    import os


print('compile us', per_call_us(lambda: compile(source, filename, 'exec'), 1000))
print('cached import us', per_call_us(import_os, 1000000))
# Let the in-process profiler continue after main closes its output.
program = compile(source, filename, 'exec')
os._exit = lambda code: None
signal.signal(signal.SIGPROF, record)
signal.setitimer(signal.ITIMER_PROF, .001, .001)
elapsed = 0
rounds = int(sys.argv[2])
for _ in range(rounds):
    for folder in jobs:
        os.environ['MAKEFUN_INPUT_DIR'] = str(folder)
        start = time.process_time()
        exec(program, {})
        elapsed += time.process_time() - start
signal.setitimer(signal.ITIMER_PROF, 0)
print('body ms', elapsed*1000/(rounds*len(jobs)), 'samples', samples.total())
phases = Counter()
for (name, line), count in sorted(samples.items()):
    phases[name] += count
    if '-v' in sys.argv:
        print(name, line, count, source.splitlines()[line-1].strip() if line else '')
print(phases)
