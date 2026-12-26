import os


def solve(n, rows):
    full = (1 << n) - 1
    rows.sort(key=len, reverse=True)
    width = len(rows[0])
    if width == n:
        return 1
    if n <= 16 or n <= 24 and len(rows) <= 24:
        options = [[] for _ in range(n + 1)]
        for row in rows:
            mask = full
            for x in row:
                mask ^= 1 << x
            for x in row:
                options[x + 1].append(mask)
        if not all(options[1:]):
            return -1
        failed = {}

        def cover(left, slots):
            cap = width * (slots - 1)
            for mask in options[left.bit_length()]:
                rest = left & mask
                if not rest or (rest.bit_count() <= cap and failed.get(rest, 0) < slots - 1
                                and cover(rest, slots - 1)):
                    return True
            failed[left] = slots
            return False

        size = (n + width - 1) // width
        while not cover(full, size):
            size += 1
        return size

    score = [0] * n
    capacity = [0]
    for row in rows:
        weight = len(row) + 2
        capacity.append(capacity[-1] + len(row))
        for x in row:
            score[x] += weight
    if 0 in score:
        return -1
    limit = 2
    while capacity[limit] < n:
        limit += 1
    rank = [0] * n
    bits = [0] * n
    points = sorted(range(n), key=score.__getitem__, reverse=True)
    weighted = False
    hits = [0] * n
    if (capacity[-1] <= 6*n and 2*len(rows) <= 3*n
            and width - len(rows[-1]) >= 3 and limit*width >= n+3):
        cap = width + 1
        room = []
        through = [[] for _ in range(n)]
        for j, row in enumerate(rows):
            room.append(cap - len(row))
            for x in row:
                through[x].append(j)
        weights = [1] * n
        total = n
        for _ in range(2):
            for x in reversed(points):
                if total == 90:
                    break
                for j in through[x]:
                    if not room[j]:
                        break
                else:
                    weights[x] += 1
                    total += 1
                    for j in through[x]:
                        room[j] -= 1
        weighted = total >= (limit - 1) * cap
    if weighted:
        used = 0
        for x in points:
            size = weights[x]
            bits[x] = ((1 << size) - 1) << used
            used += size
            rank[x] = used
        n = total
        full = (1 << n) - 1
        floor = width = cap
        fresh = 0
        capacity = [0]
        for r in sorted(room):
            capacity.append(capacity[-1] + cap - r)
        while capacity[limit] < n:
            limit += 1
    else:
        for i, x in enumerate(points):
            rank[x] = i + 1
            bits[x] = 1 << i
        floor = max(1, len(rows[limit - 1]) - 1)
        if width - len(rows[-1]) >= 3 and capacity[-1] >= 9 * n:
            floor = max(1, floor - 1)
        bit = 1
        for row in rows:
            step = len(row) - floor
            if step <= 0:
                break
            if step == 1:
                for x in row:
                    hits[x] |= bit
            else:
                for j, x in enumerate(row):
                    hits[x] |= bit << (j % step)
            bit <<= step
        fresh = bit - 1
    apart = [full] * (n + 1)

    masks = [{} for _ in range(n + 1)]
    prefixes = [(1 << i) - 1 for i in range(n + 1)]
    for row in rows:
        exclude = full
        touch = 0
        for x in row:
            exclude ^= bits[x]
            touch |= hits[x]
        allow = fresh ^ touch
        for x in row:
            i = rank[x]
            masks[i][exclude & prefixes[i]] = allow
            apart[i] &= exclude

    tagged = [None] * (n + 1)
    choices = [None] * (n + 1)

    def build(i):
        ordered = sorted(masks[i])
        ordered.sort(key=int.bit_count)
        if i >= 24 and width >= 13:
            choices[i] = ordered
            return ordered
        keep = []
        for mask in ordered:
            for better in keep:
                if mask & better == better:
                    break
            else:
                keep.append(mask)
        choices[i] = keep
        return keep

    packing = width > floor + 1 or width < 4

    def walk(left, depth, live):
        nonlocal low, proposed
        pivot = left.bit_length()
        probe = left & apart[pivot]
        if depth == 2:
            if probe & apart[probe.bit_length()]:
                return False
            spare = width if live else floor
            for exclude in choices[pivot] or build(pivot):
                rest = left & exclude
                count = rest.bit_count()
                if count < low:
                    low = count
                    proposed = prefix
                if count <= spare:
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
            options = tagged[pivot]
            if not options:
                table = masks[pivot]
                options = [(mask, table[mask]) for mask in choices[pivot] or build(pivot)]
                tagged[pivot] = options
            for exclude, allow in options:
                rest = left & exclude
                count = rest.bit_count()
                if count <= cap:
                    possible = live & allow
                    if count <= reduced + possible.bit_count() and walk(rest, depth, possible):
                        return True
        return False

    order = width - len(rows[-1]) >= 2 and capacity[-1] >= 9 * n
    low = 0
    hint = None
    while (limit < 5 or capacity[-1] < 6 * n or n < 30
           or (order and limit * width < n + 5)):
        if walk(full, limit, fresh):
            return limit
        limit += 1
    while True:
        depth = limit - 2
        low = 0 if order else n + 1
        proposed = None
        prefix = hint
        if hint and walk(hint[0], depth, hint[1]):
            return limit
        pending = []
        for a in choices[n] or build(n):
            i = a.bit_length()
            live = masks[n][a]
            table = masks[i]
            for b in choices[i] or build(i):
                rest = a & b
                count = rest.bit_count()
                if count <= capacity[depth]:
                    extra = live & table[b]
                    bonus = extra.bit_count()
                    if count <= depth * floor + bonus:
                        if order:
                            pending.append((count, -bonus, rest, extra))
                        else:
                            prefix = (rest, extra)
                            if count < low:
                                low, proposed = count, prefix
                            if prefix != hint and walk(rest, depth, extra):
                                return limit
        for _, _, rest, extra in sorted(pending):
            if walk(rest, depth, extra):
                return limit
        hint = proposed
        limit += 1


def main():
    import gc
    gc.disable()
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
