import os


def solve(n, rows):
    rows.sort(key=len, reverse=True)
    width = len(rows[0])
    if width == n:
        return 1
    score = [0] * n
    capacity = [0]
    for row in rows:
        size = len(row)
        capacity.append(capacity[-1] + size)
        weight = size + 2
        for x in row:
            score[x] += weight
    if 0 in score:
        return -1
    limit = 2
    while capacity[limit] < n:
        limit += 1

    rank = [0] * n
    bits = [0] * n
    for i, x in enumerate(sorted(range(n), key=score.__getitem__, reverse=True)):
        rank[x] = i + 1
        bits[x] = 1 << i
    full = (1 << n) - 1
    apart = [full] * (n + 1)
    floor = max(1, len(rows[limit - 1]) - 1)
    if width > floor + 1 and capacity[-1] >= 6 * n:
        floor = max(1, floor - 1)
    hits = [0] * n
    fresh = 0
    owners = [0] * len(rows)
    for j, row in enumerate(rows):
        step = len(row) - floor
        if step <= 0:
            break
        base = fresh + 1
        if step == 1:
            for x in row:
                hits[x] |= base
        else:
            for a, x in enumerate(row):
                hits[x] |= base << (a % step)
        owners[j] = (base << step) - base
        fresh = (base << step) - 1

    masks = [{} for _ in range(n + 1)]
    prefixes = [(1 << i) - 1 for i in range(n + 1)]
    for j, row in enumerate(rows):
        exclude = full
        touch = 0
        for x in row:
            exclude ^= bits[x]
            touch |= hits[x]
        entry = fresh ^ touch, owners[j]
        for x in row:
            i = rank[x]
            mask = exclude & prefixes[i]
            table = masks[i]
            if mask in table:
                table[mask] = entry[0], table[mask][1] | owners[j]
            else:
                table[mask] = entry
            apart[i] &= exclude

    tagged = [None] * (n + 1)
    choices = [None] * (n + 1)

    def build(i):
        keep = []
        table = masks[i]
        for mask in sorted(sorted(table), key=int.bit_count):
            for better in keep:
                if mask & better == better:
                    allow, own = table[better]
                    table[better] = allow, own | table[mask][1]
                    break
            else:
                keep.append(mask)
        if width > floor + 1:
            keep.sort(key=lambda m: table[m][1].bit_count(), reverse=True)
        options = []
        allowed = fresh
        for mask in keep:
            allow, own = table[mask]
            options.append((mask, allow & allowed))
            allowed &= ~own
        choices[i] = keep
        tagged[i] = options
        return keep

    packing = width > floor + 1 or width < 4

    def walk(left, depth, live):
        pivot = left.bit_length()
        probe = left & apart[pivot]
        if depth == 2:
            if probe & apart[probe.bit_length()]:
                return False
            spare = width if live else floor
            for exclude in choices[pivot] or build(pivot):
                rest = left & exclude
                if rest.bit_count() <= spare:
                    i = rest.bit_length()
                    if not rest & apart[i]:
                        for other in masks[i]:
                            if not rest & other:
                                return True
            return False
        depth -= 1
        if packing or depth == 2:
            probe &= apart[probe.bit_length()]
            bound = depth
            while probe:
                bound -= 1
                if not bound:
                    return False
                probe &= apart[probe.bit_length()]
        cap = capacity[depth]
        reduced = floor * depth
        if not live:
            if reduced < cap:
                cap = reduced
            for exclude in choices[pivot] or build(pivot):
                rest = left & exclude
                if rest.bit_count() <= cap and walk(rest, depth, 0):
                    return True
        else:
            if not tagged[pivot]:
                build(pivot)
            for exclude, allow in tagged[pivot]:
                rest = left & exclude
                count = rest.bit_count()
                if count <= cap:
                    possible = live & allow
                    if count <= reduced + possible.bit_count() and walk(rest, depth, possible):
                        return True
        return False

    while not walk(full, limit, fresh):
        limit += 1
    return limit


def main():
    folder = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    output = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(folder)
    numbers = {str(i).encode(): i for i in range(65)}
    values = list(map(numbers.get, open(folder + '/' + name, 'rb').read().split()))
    answers = []
    pos = 1
    for _ in range(values[0]):
        n = values[pos]
        m = values[pos + 1]
        pos += 2
        rows = []
        for _ in range(m):
            end = pos + 1 + values[pos]
            rows.append(values[pos + 1:end])
            pos = end
        answers.append(str(solve(n, rows)))
    with open(output + '/' + name[:-2] + 'out', 'w') as f:
        f.write('\n'.join(answers) + '\n')


main()
os._exit(0)
