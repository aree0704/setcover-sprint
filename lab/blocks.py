import os

TARGET = int(os.getenv('BITS', 120))
GROUPS = int(os.getenv('GROUPS_ON', 0))
PACK = int(os.getenv('PACK_ON', 1))


def solve(n, rows):
    score = [0] * n
    incident = [[] for _ in range(n)]
    rows.sort(key=len, reverse=True)
    if len(rows[0]) == n:
        return 1
    for j, row in enumerate(rows):
        for x in row:
            score[x] += len(row) + 2
            incident[x].append(j)
    if 0 in score:
        return -1
    order = sorted(range(n), key=score.__getitem__)
    start = 0
    size = 0
    while size < n:
        size += len(rows[start])
        start += 1
    ceiling = max(len(rows[0]), TARGET // start)
    room = [ceiling - len(row) for row in rows]
    weights = [1] * n
    for scale in (max(1, TARGET // n - 1), ceiling):
        for x in order:
            inc = min(map(room.__getitem__, incident[x]))
            if inc:
                if inc > scale:
                    inc = scale
                weights[x] += inc
                for j in incident[x]:
                    room[j] -= inc

    total = sum(weights)
    rank = [0] * n
    bits = [0] * n
    end = 0
    for x in reversed(order):
        bits[x] = ((1 << weights[x]) - 1) << end
        end += weights[x]
        rank[x] = end
    sizes = [ceiling - v for v in room]
    capacity = [0]
    for v in sorted(sizes, reverse=True):
        capacity.append(capacity[-1] + v)
    limit = start
    while capacity[limit] < total:
        limit += 1
    width = capacity[1]
    full = (1 << total) - 1
    hits = [0] * n
    fresh = 0
    floor = capacity[limit] - capacity[limit-1] - 1
    if GROUPS:
        for row, size in zip(rows, sizes):
            count = size - floor
            if count > 0:
                base = fresh + 1
                j = 0
                for x in row:
                    for _ in range(weights[x]):
                        hits[x] |= base << (j % count)
                        j += 1
                fresh = (base << count) - 1

    choices = [None] * (total + 1)
    tagged = [None] * (total + 1)
    apart = [full] * (total + 1)
    masks = [{} for _ in range(n)]
    for row in rows:
        exclude = full
        touch = 0
        for x in row:
            exclude ^= bits[x]
            touch |= hits[x]
        for x in row:
            i = rank[x]
            masks[x][exclude & ((1 << i) - 1)] = fresh ^ touch
            apart[i] &= exclude
    for x in order:
        i = rank[x]
        table = masks[x]
        keep = []
        for mask in sorted(sorted(table), key=int.bit_count):
            for better in keep:
                if mask & better == better:
                    break
            else:
                keep.append(mask)
        choices[i] = keep
        if GROUPS:
            tagged[i] = [(mask, table[mask]) for mask in keep]

    def walk(left, depth, live):
        pivot = left.bit_length()
        probe = left & apart[pivot]
        if depth == 2:
            if PACK and probe & apart[probe.bit_length()]:
                return False
            for exclude in choices[pivot]:
                rest = left & exclude
                if rest.bit_count() <= width:
                    i = rest.bit_length()
                    if not rest & apart[i]:
                        for other in choices[i]:
                            if not rest & other:
                                return True
            return False
        depth -= 1
        if PACK:
            probe &= apart[probe.bit_length()]
            bound = depth
            while probe:
                bound -= 1
                if not bound:
                    return False
                probe &= apart[probe.bit_length()]
        cap = capacity[depth]
        if GROUPS:
            reduced = floor * depth
            for exclude, allow in tagged[pivot]:
                rest = left & exclude
                count = rest.bit_count()
                if count <= cap:
                    possible = live & allow
                    if count <= reduced + possible.bit_count() and walk(rest, depth, possible):
                        return True
        else:
            for exclude in choices[pivot]:
                rest = left & exclude
                if rest.bit_count() <= cap and walk(rest, depth, live):
                    return True
        return False

    while not walk(full, limit, fresh):
        limit += 1
    return limit


def main():
    folder = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    output = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(folder)
    lines = iter(open(folder + '/' + name, 'rb').read().splitlines())
    answers = []
    numbers = {str(i).encode(): i for i in range(41)}
    for _ in range(int(next(lines))):
        n, m = map(int, next(lines).split())
        rows = [[numbers[x] for x in next(lines).split()[1:]] for _ in range(m)]
        answers.append(str(solve(n, rows)))
    with open(output + '/' + name[:-2] + 'out', 'w') as f:
        f.write('\n'.join(answers) + '\n')


main()
os._exit(0)
