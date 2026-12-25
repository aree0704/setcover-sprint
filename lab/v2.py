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

    # Constrained points occupy the high bits, so bit_length gives the pivot.
    rank = [0] * n
    bits = [0] * n
    for i, x in enumerate(sorted(range(n), key=score.__getitem__, reverse=True)):
        rank[x] = i + 1
        bits[x] = 1 << i

    full = (1 << n) - 1
    apart = [full] * (n + 1)

    # A row of size s above the threshold gets s - floor private groups.
    # Losing t points kills at most t groups of that row, so its gain is
    # at most floor plus its live groups. A lower threshold helps dense
    # instances with a spread of sizes. Both choices give valid bounds.
    floor = max(1, len(rows[limit - 1]) - 1)
    if width > floor + 1 and capacity[-1] >= 6 * n:
        floor = max(1, floor - 1)
    hits = [0] * n
    fresh = 0
    for row in rows:
        step = len(row) - floor
        if step <= 0:
            break
        if step == 1:
            bit = fresh + 1
            for x in row:
                hits[x] |= bit
        else:
            for j, x in enumerate(row):
                hits[x] |= (fresh + 1) << (j % step)
        fresh = ((fresh + 1) << step) - 1

    # No point above the pivot can still be uncovered. Store the projected
    # complement and which groups survive selection of the original row.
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
        # Only reduce pivots reached by the search. A smaller complement
        # covers more points. Within ties prefer covering the high bits.
        keep = []
        table = masks[i]
        for mask in sorted(sorted(table), key=int.bit_count):
            for better in keep:
                if mask & better == better:
                    break
            else:
                keep.append(mask)
        choices[i] = keep
        return keep

    packing = width > floor + 1 or width < 4

    def walk(left, depth, live):
        pivot = left.bit_length()
        probe = left & apart[pivot]
        if depth == 2:
            # Three pairwise incompatible points rule out a pair.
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
            # Every point in this greedy packing needs a different row.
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
            # Groups never return. No more group transitions are needed.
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

    # All smaller depths have been excluded. No nonfinal choice can
    # already have covered every point in a trial that reaches it.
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
