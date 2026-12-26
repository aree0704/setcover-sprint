import os

BIT = [1 << i for i in range(40)]


def solve(n, rows):
    full = (1 << n) - 1
    rows.sort(key=len, reverse=True)
    width = len(rows[0])
    if width == n:
        return 1

    # Small systems need only a width bound and a cache of failed budgets.
    if n <= 16 or (n <= 24 and len(rows) <= 24):
        options = [[] for _ in range(n)]
        for row in rows:
            mask = full
            for x in row:
                mask ^= BIT[x]
            for x in row:
                options[x].append(mask)
        if not all(options):
            return -1
        failed = {}

        def cover(left, slots):
            slots -= 1
            cap = width * slots
            for mask in options[left.bit_length() - 1]:
                rest = left & mask
                if not rest or (rest.bit_count() <= cap and failed.get(rest, 0) < slots
                                and cover(rest, slots)):
                    return True
            failed[left] = slots + 1
            return False

        size = (n + width - 1) // width
        while not cover(full, size):
            size += 1
        return size

    sizes = list(map(len, rows))
    if sum(sizes) >= 9*n and width - sizes[-1] >= 3 and width + sizes[1] < n:
        return packed(n, rows, sizes)
    score = [0] * n
    for row in rows:
        weight = len(row) + 2
        for x in row:
            score[x] += weight
    if 0 in score:
        return -1
    points = sorted(range(n), key=score.__getitem__, reverse=True)

    # Raise rare points while every incident row has room under width + 1.
    costs = [1] * n
    if width >= 6 and (width - sizes[-1] >= 5 or width - sizes[-1] >= 3 and sum(sizes) <= 9*n):
        through = [[] for _ in points]
        for j, row in enumerate(rows):
            for x in row:
                through[x].append(j)
        for _ in range(2):
            for x in reversed(points):
                for j in through[x]:
                    if sizes[j] > width:
                        break
                else:
                    costs[x] += 1
                    for j in through[x]:
                        sizes[j] += 1

    # A point occupies one block. From here n counts units of weight.
    rank = [0] * n
    codes = [0] * n
    n = 0
    for x in points:
        c = costs[x]
        codes[x] = ((1 << c) - 1) << n
        n += c
        rank[x] = n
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

    # Append group marks above the point blocks. Losing c units can
    # destroy at most c private groups of any one row.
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

    apart = [full] * (n + 1)
    masks = [{} for _ in range(n + 1)]
    prefixes = [(1 << i) - 1 for i in range(n + 1)]
    owner = [None]
    for size, row in zip(sizes, rows):
        combined = 0
        for x in row:
            combined |= codes[x]
        exclude = full ^ (combined & full)
        allow = fresh ^ (combined >> n)
        if size > floor:
            owner.extend([(exclude, allow)] * (size - floor))
        for x in row:
            i = rank[x]
            part = exclude & prefixes[i]
            masks[i][part] = allow
            apart[i] &= part

    def finish(rest, depth, live):
        # Equality in the group bound forces every live owner.
        while live:
            remove, allow = owner[live.bit_length()]
            rest &= remove
            live &= allow
            depth -= 1
            if rest.bit_count() > depth * floor + live.bit_count():
                return False
            if depth == 1:
                for other in masks[rest.bit_length()]:
                    if not rest & other:
                        return True
                return False
        return walk(rest, depth, 0)

    choices = [None] * (n + 1)

    def build(i):
        ordered = sorted(masks[i], key=int.bit_count)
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

    def walk(left, depth, live):
        nonlocal best, saved
        pivot = left.bit_length()
        probe = left & apart[pivot]
        if depth == 2:
            size = left.bit_count()
            if size < best:
                best = size
                saved = (size, left, live)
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
        if depth == 2:
            probe &= apart[probe.bit_length()]
            if probe & apart[probe.bit_length()]:
                return False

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
            table = masks[pivot]
            for exclude in choices[pivot] or build(pivot):
                rest = left & exclude
                count = rest.bit_count()
                if count <= cap:
                    possible = live & table[exclude]
                    bound = reduced + possible.bit_count()
                    if count < bound:
                        if walk(rest, depth, possible):
                            return True
                    elif count == bound:
                        if finish(rest, depth, possible):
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
        # Last trial spent limit - 3 rows reaching each saved state.
        for _, rest, extra in sorted(deferred)[:16]:
            if walk(rest, 3, extra):
                return limit
        deferred = []
        pending = []
        cap = capacity[depth]
        base = depth * floor
        for a in choices[n] or build(n):
            i = a.bit_length()
            live = masks[n][a]
            table = masks[i]
            for b in choices[i] or build(i):
                rest = a & b
                count = rest.bit_count()
                if count <= cap:
                    extra = live & table[b]
                    bonus = extra.bit_count()
                    if count <= base + bonus:
                        # Rounded two-feature ranking from training seed 690017.
                        pending.append((4*count - bonus, -bonus, rest, extra))
        for _, _, rest, extra in sorted(pending):
            best = n + 1
            if walk(rest, depth, extra):
                return limit
            if best <= n:
                deferred.append(saved)
        limit += 1


def packed(n, rows, sizes):
    # Seven bits per row, with a guard at the top. Highest gains go first.
    m = len(rows)
    unit = (1 << (7*m)) // 127
    carry = unit << 6
    need = [(64-k)*unit for k in range(42)]
    incident = [0] * n
    weights = 0
    for j, row in enumerate(rows):
        b = 1 << (7*j)
        weights += len(row)*b
        for x in row:
            incident[x] |= b
    if 0 in incident:
        return -1
    order = sorted(range(n), key=lambda x: incident[x].bit_count(), reverse=True)
    codes = [0] * n
    column = [0]
    options = [0]
    for i, x in enumerate(order):
        codes[x] = BIT[i]
        column.append(incident[x])
        options.append(incident[x] << 6)
    masks = [0] * (7*m+1)
    full = (1 << n) - 1
    apart = [full] * (n+1)
    pairs = [[] for _ in options]
    for j, row in enumerate(rows):
        mask = 0
        for x in row:
            mask |= codes[x]
        masks[7*j+7] = mask
        exclude = full ^ mask
        for x in row:
            i = codes[x].bit_length()
            apart[i] &= exclude
            pairs[i].append(exclude)
    losses = {}
    width = sizes[0]

    def visit(left, depth, gains, available):
        point = left.bit_length()
        if depth == 2:
            probe = left & apart[point]
            if probe & apart[probe.bit_length()]:
                return False
            for a in pairs[point]:
                rest = left & a
                if rest.bit_count() <= width:
                    q = rest.bit_length()
                    if not rest or not rest & apart[q]:
                        for b in pairs[q]:
                            if not rest & b:
                                return True
                        if not rest:
                            return True
            return False
        total = left.bit_count()
        level = (total + depth - 1) // depth
        if level > width:
            return False
        high = (gains + need[level]) & available
        if not high:
            return False
        hits = high.bit_count()
        deficit = total - (level-1)*depth - hits
        while deficit > 0:
            level += 1
            more = (gains + need[level]) & available
            if not more:
                return False
            deficit -= more.bit_count()
        choices = options[point] & available
        if hits < choices.bit_count():
            choices = high
        while choices:
            bit = choices & -choices
            choices ^= bit
            available ^= bit
            removed = left & masks[bit.bit_length()]
            rest = left ^ removed
            if not rest:
                return True
            loss = losses.get(removed)
            if loss is None:
                part = removed
                loss = 0
                while part:
                    i = part.bit_length()
                    loss += column[i]
                    part ^= BIT[i-1]
                losses[removed] = loss
            if visit(rest, depth-1, gains-loss, available):
                return True
        return False

    depth = 1
    total = sizes[0]
    while total < n:
        total += sizes[depth]
        depth += 1
    while not visit(full, depth, weights, carry):
        depth += 1
    return depth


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
