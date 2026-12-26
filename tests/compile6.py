"""Paired compilation of plain source, for diagnosis of small-batch changes."""
from pathlib import Path
from time import process_time_ns
from compare import interval
import sys
import os
import gc

os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
gc.disable()
for name in sys.argv[2:]:
    sources = [Path(p).read_bytes() for p in [sys.argv[1],name]]
    samples = []
    for i in range(401):
        cpu = [0,0]
        for j in ((1,0) if i%2 else (0,1)):
            t = process_time_ns()
            compile(sources[j], 'main.py','exec')
            cpu[j] = (process_time_ns()-t)*1e-6
        if i:
            samples.append((*cpu,cpu[1]-cpu[0]))
    print(name, *map(interval,zip(*samples)),flush=True)
