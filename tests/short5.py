"""Small single-maker processes with setup costs included."""
from check_fresh import timed
import compare
import os
from pathlib import Path
import sys

os.sched_setaffinity(0,{int(os.getenv('BENCH_CPU',min(os.sched_getaffinity(0))))})
batches = [x for x in timed(None) if x[0] in ('small','figure')]
compare.jobs = lambda _: batches
for name in sys.argv[3:]:
    compare.run(Path(sys.argv[2]),Path(name),'small and figures',int(sys.argv[1]),None)
