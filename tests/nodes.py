"""Observe budget trials, proof and feasible calls without editing solvers."""
from checker import DATA, read
from collections import Counter, defaultdict
from pathlib import Path
import sys
import csv
from duplicates import load_solver
from run_public import ROOT


def observe(frame, event, arg):
    global trial, bits, root
    name = frame.f_code.co_name
    if event == 'return' and name == 'solve':
        state = frame.f_locals
        if arg < 2:
            root = arg
        elif state.get('capacity'):
            bits = state['full'].bit_length()
            root = next(i for i, value in enumerate(state['capacity']) if value >= bits)
        else:
            root = min(calls, default=arg)
    if event == 'call' and name in ('walk', 'cover', 'visit'):
        state = frame.f_locals
        depth = state['depth'] if 'depth' in state else state['slots']
        if frame.f_back.f_code.co_name != name:
            parent = frame.f_back
            while parent.f_code.co_name not in ('solve', 'packed'):
                parent = parent.f_back
            trial = parent.f_locals.get('limit', depth)
        calls[trial][depth] += 1


path = Path(sys.argv[1])
solve = load_solver(path)
summary = defaultdict(Counter)
columns = 'instances roots bits nodes proof found earlier pairs'.split()
output = ROOT / '.work' / (sys.argv[2] + '.csv')
with output.open('w') as stream:
    writer = csv.writer(stream)
    writer.writerow(['batch', 'index', 'maker', 'answer', 'initial', 'bits',
                     'trial', 'remaining', 'nodes'])
    for j in range(int(sys.argv[3]) if len(sys.argv) > 3 else 10):
        name = f'mix{j:02}'
        labels = (DATA / (name + '.makers')).read_text().split()
        answers = list(map(int, (DATA / (name + '.out')).read_text().split()))
        for i, (n, rows) in enumerate(read(DATA / name / (name + '.in'))):
            calls = defaultdict(Counter)
            bits = n
            root = None
            sys.setprofile(observe)
            a = solve(n, rows)
            sys.setprofile(None)
            assert a == answers[i] and root is not None
            maker = labels[i]
            if not calls:
                writer.writerow([name, i, maker, a, root, bits, a, 0, 0])
            for trial, depths in calls.items():
                for depth, count in depths.items():
                    writer.writerow([name, i, maker, a, root, bits, trial, depth, count])
            if a < 0:
                continue
            counts = {d: c.total() for d, c in calls.items()}
            proof = counts.get(a-1, 0)
            found = counts.get(a, 0)
            nodes = sum(counts.values())
            data = [1, int(a == root), bits, nodes, proof, found, nodes-proof-found,
                    sum(c[2] for c in calls.values())]
            for group in (maker, 'total'):
                summary[group].update(dict(zip(columns, data)))
print(path, output.name, *columns)
for label in sorted(summary):
    print(label, *(summary[label][k] for k in columns))
