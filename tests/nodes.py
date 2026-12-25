"""Record trial depths, recursive calls and leaves without editing the entry."""
from checker import DATA, read
from collections import Counter, defaultdict
from pathlib import Path
import os
import sys
import csv
from run_public import cases, ROOT

path = Path(sys.argv[1])
folder, _ = next(cases())
os.environ['MAKEFUN_INPUT_DIR'] = str(folder)
os.environ['MAKEFUN_OUTPUT_DIR'] = str(ROOT / '.work')
os._exit = lambda code: None
scope = {}
exec(compile(path.read_bytes(), str(path), 'exec'), scope)
solve = scope['solve']


def observe(frame, event, arg):
    global trial, bits
    name = frame.f_code.co_name
    if event == 'call' and name in ('walk', 'cover'):
        state = frame.f_locals
        depth = state['depth'] if name == 'walk' else state['slots']
        if frame.f_back.f_code.co_name != name:
            parent = frame.f_back
            while parent.f_code.co_name != 'solve':
                parent = parent.f_back
            root = parent.f_locals
            trial = root.get('limit', depth)
            bits = root.get('full', state['left']).bit_length()
        calls[trial][depth] += 1


summary = defaultdict(Counter)
columns = 'instances roots bits nodes proof found earlier pairs'.split()
output = ROOT / '.work' / (sys.argv[2] + '.csv')
with output.open('w') as f:
    writer = csv.writer(f)
    writer.writerow(['batch', 'index', 'maker', 'answer', 'initial', 'bits',
                     'trial', 'remaining', 'nodes'])
    for j in range(int(sys.argv[3]) if len(sys.argv) > 3 else 10):
        name = f'mix{j:02}'
        labels = (DATA / (name + '.makers')).read_text().split()
        answers = list(map(int, (DATA / (name + '.out')).read_text().split()))
        for i, (n, rows) in enumerate(read(DATA / name / (name + '.in'))):
            calls = defaultdict(Counter)
            bits = n
            sys.setprofile(observe)
            a = solve(n, rows)
            sys.setprofile(None)
            assert a == answers[i]
            maker = labels[i]
            if n <= 16 or (n <= 24 and len(rows) <= 24):
                root = min(calls, default=a)
            else:
                root = 0
                total = 0
                for width in sorted(map(len, rows), reverse=True):
                    root += 1
                    total += width
                    if total >= n:
                        break
                if a < 0:
                    root = a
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
