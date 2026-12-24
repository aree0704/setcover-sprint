import os


def solve(n, rows):
    # Put the most constrained points at the high end of the integer.
    score = [0] * n
    for row in rows:
        weight = len(row) + 2
        for x in row:
            score[x] += weight
    if 0 in score:
        return -1
    rank = [0] * n
    bits = [0] * n
    for i, x in enumerate(sorted(range(n), key=score.__getitem__, reverse=True)):
        rank[x] = i + 1
        bits[x] = 1 << i

    choices = [[] for _ in range(n + 1)]
    full = (1 << n) - 1
    apart = [full] * (n + 1)
    capacity = [0]
    rows.sort(key=len, reverse=True)
    width = len(rows[0])
    if width == n:
        return 1
    for row in rows:
        capacity.append(capacity[-1] + len(row))
    limit = 2
    while capacity[limit] < n:
        limit += 1

    # Each row of size s > floor gets s - floor groups, one bit each.
    # A covered point can kill only one group of any given row.
    # Thus that row's gain is at most floor plus its still live groups.
    floor = max(1, len(rows[limit - 1]) - 1)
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

    # At pivot i, all higher points have already been covered. Project
    # choices onto this prefix, keeping their full group transitions.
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

    # Smaller complements come first. Drop choices leaving a superset
    # of the points left by another choice at the same pivot.
    tagged = [None]
    for i in range(1, n + 1):
        keep = choices[i]
        table = masks[i]
        for mask in sorted(sorted(table), key=int.bit_count):
            for better in keep:
                if mask & better == better:
                    break
            else:
                keep.append(mask)
        tagged.append([(mask, table[mask]) for mask in keep])

    packing = width > floor + 1 or width < 4

    def walk(left, depth, live):
        pivot = left.bit_length()
        probe = left & apart[pivot]
        if depth == 2:
            # Three mutually incompatible points rule out a pair.
            if probe & apart[probe.bit_length()]:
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
        if packing or depth == 2:
            # Greedily collect points that need distinct rows.
            probe &= apart[probe.bit_length()]
            bound = depth
            while probe:
                bound -= 1
                if not bound:
                    return False
                probe &= apart[probe.bit_length()]
        cap = capacity[depth]
        reduced = floor * depth
        for exclude, allow in tagged[pivot]:
            rest = left & exclude
            count = rest.bit_count()
            if count <= cap:
                possible = live & allow
                if count <= reduced + possible.bit_count() and walk(rest, depth, possible):
                    return True
        return False

    # A shorter cover has already been ruled out, so a nonfinal
    # branch never finishes early, even when projected masks coincide.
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
