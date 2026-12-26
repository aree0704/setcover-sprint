import os

BIT = [1 << i for i in range(40)]


def solve(n, rows):
    rows.sort(key=len, reverse=True)
    width = len(rows[0])
    if width == n:
        return 1

    # Short inputs use only a width bound and a cache of failed budgets.
    if n <= 16 or n <= 24 and len(rows) <= 24:
        options = [[] for _ in range(n)]
        full = (1 << n) - 1
        for row in rows:
            mask = full
            for x in row:
                mask ^= BIT[x]
            for x in row:
                options[x].append(mask)
        if not all(options):
            return -1
        failed = {}

        def cover(left, depth):
            depth -= 1
            cap = width * depth
            for a in options[left.bit_length() - 1]:
                rest = left & a
                if not rest or (rest.bit_count() <= cap and failed.get(rest, 0) < depth
                                and cover(rest, depth)):
                    return True
            failed[left] = depth + 1
            return False

        size = (n + width - 1) // width
        while not cover(full, size):
            size += 1
        return size

    sizes = list(map(len, rows))
    score = [0] * n
    for row in rows:
        value = len(row) + 2
        for x in row:
            score[x] += value
    if 0 in score:
        return -1
    points = sorted(range(n), key=score.__getitem__, reverse=True)
    spread = width - sizes[-1]
    costs = [1] * n
    if width >= 6 and spread >= 3:
        # Paired timings on training seed 690017 favored a higher ceiling
        # from six incidences per point, including the densest bin.
        ceiling = width + 1 + (sum(sizes) >= 6*n)
        through = [[] for _ in points]
        for j, row in enumerate(rows):
            for x in row:
                through[x].append(j)
        for _ in range(2):
            for x in reversed(points):
                for j in through[x]:
                    if sizes[j] >= ceiling:
                        break
                else:
                    costs[x] += 1
                    for j in through[x]:
                        sizes[j] += 1

    # Whole weight blocks at low positions, group marks above.
    rank = [0] * n
    codes = [0] * n
    n = 0
    for x in points:
        end = n + costs[x]
        codes[x] = (1 << end) - (1 << n)
        rank[x] = n = end
    full = (1 << n) - 1
    capacity = [0]
    for s in sorted(sizes, reverse=True):
        capacity.append(capacity[-1] + s)
    width = capacity[1]
    limit = 2
    while capacity[limit] < n:
        limit += 1
    lower = width >= 6 and width - len(rows[-1]) >= 3
    floor = max(1, capacity[limit] - capacity[limit-1] - 1 - lower)

    bit = 1 << n
    for size, row in zip(sizes, rows):
        step = size - floor
        if step <= 0:
            continue
        if step == 1:
            for x in row:
                codes[x] |= bit
        elif step == 2:
            shift = 0
            for x in row:
                if costs[x] > 1:
                    codes[x] |= 3 * bit
                else:
                    codes[x] |= bit << shift
                    shift ^= 1
        else:
            offset = 0
            for x in row:
                for j in range(costs[x]):
                    codes[x] |= bit << (offset % step)
                    offset += 1
        bit <<= step
    fresh = (bit >> n) - 1

    raw = [[] for _ in range(n+1)]
    apart = [full] * (n+1)
    owner = [None]
    for size, row in zip(sizes, rows):
        combined = 0
        for x in row:
            combined |= codes[x]
        exclude = full ^ (combined & full)
        transition = exclude, fresh ^ (combined >> n)
        if size > floor:
            owner.extend([transition] * (size - floor))
        for x in row:
            i = rank[x]
            raw[i].append(transition)
            apart[i] &= exclude

    def finish(rest, depth, live):
        nonlocal best, saved
        # Every remaining owner is needed when the group bound is tight.
        while live:
            remove, allow = owner[live.bit_length()]
            rest &= remove
            live &= allow
            depth -= 1
            count = rest.bit_count()
            if depth == 2 and count < best:
                best = count
                saved = (count, rest, live)
            if count > depth * floor + live.bit_count():
                return False
            if depth == 1:
                for other, _ in raw[rest.bit_length()]:
                    if not rest & other:
                        return True
                return False
        return walk(rest, depth, 0)

    choices = [None] * (n+1)

    def build(i):
        # Reduce only on first use. A later superset may stay in the list.
        keep = raw[i]
        if i < 16 or spread >= 3 and width < 13:
            prefix = (1 << i) - 1
            keep = []
            for a, allow in raw[i]:
                mask = a & prefix
                for b, _ in keep:
                    if mask & b == b:
                        break
                else:
                    keep.append((mask, allow))
        choices[i] = keep
        return keep

    def walk(left, depth, live):
        nonlocal best, saved
        pivot = left.bit_length()
        if depth == 2:
            count = left.bit_count()
            if count < best:
                best = count
                saved = (count, left, live)
            probe = left & apart[pivot]
            if probe & apart[probe.bit_length()]:
                return False
            spare = width if live else floor
            for exclude, _ in raw[pivot]:
                rest = left & exclude
                if rest.bit_count() <= spare:
                    i = rest.bit_length()
                    if not rest & apart[i]:
                        for other, _ in raw[i]:
                            if not rest & other:
                                return True
            return False

        depth -= 1
        cap = capacity[depth]
        reduced = depth * floor
        if not live:
            if reduced < cap:
                cap = reduced
            for exclude, _ in choices[pivot] or build(pivot):
                rest = left & exclude
                if rest.bit_count() <= cap and walk(rest, depth, 0):
                    return True
        else:
            for exclude, allow in choices[pivot] or build(pivot):
                rest = left & exclude
                count = rest.bit_count()
                if count <= cap:
                    possible = live & allow
                    bound = reduced + possible.bit_count()
                    if count < bound:
                        if walk(rest, depth, possible):
                            return True
                    elif count == bound and finish(rest, depth, possible):
                        return True
        return False

    saved = None
    best = 0
    while limit < 5 or n < 30 or (width <= 7 and n < 36):
        if walk(full, limit, fresh):
            return limit
        limit += 1
    deferred = []
    while True:
        depth = limit - 2
        best = 0
        # Each saved state already paid for limit - 3 rows.
        for _, rest, extra in sorted(deferred)[:16]:
            if walk(rest, 3, extra):
                return limit
        deferred = []
        pending = []
        cap = capacity[depth]
        base = depth * floor
        for a, live in choices[n] or build(n):
            i = a.bit_length()
            for b, allow in choices[i] or build(i):
                rest = a & b
                count = rest.bit_count()
                if count <= cap:
                    extra = live & allow
                    bonus = extra.bit_count()
                    if count <= base + bonus:
                        # Rounded ranking from the v5 success-label fit.
                        pending.append((4*count - bonus, -bonus, rest, extra))
        for _, _, rest, extra in sorted(pending):
            best = n + 1
            if walk(rest, depth, extra):
                return limit
            if best <= n:
                deferred.append(saved)
        limit += 1


def main():
    import gc
    gc.disable()
    folder = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    name, = os.listdir(folder)
    numbers = {str(i).encode(): i for i in range(65)}
    data = list(map(numbers.get, open(folder + '/' + name, 'rb').read().split()))
    answers = []
    i = 1
    for _ in range(data[0]):
        n, m = data[i:i+2]
        i += 2
        rows = []
        for _ in range(m):
            end = i + 1 + data[i]
            rows.append(data[i+1:end])
            i = end
        answers.append(str(solve(n, rows)))
    output = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    with open(output + '/' + name[:-2] + 'out', 'w') as stream:
        stream.write('\n'.join(answers) + '\n')


main()
os._exit(0)
