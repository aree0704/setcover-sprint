import os


def solve(n, rows):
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
    for row in sorted(rows, key=len, reverse=True):
        exclude = full
        for x in row:
            exclude ^= bits[x]
        for x in row:
            i = rank[x]
            choices[i].append(exclude)
            apart[i] &= exclude
        capacity.append(capacity[-1] + len(row))

    # When i is the pivot all higher points are already covered.
    for i in range(1, n + 1):
        prefix = (1 << i) - 1
        keep = []
        masks = {mask & prefix for mask in choices[i]}
        for mask in sorted(masks, key=int.bit_count):
            for better in keep:
                if mask & better == better:
                    break
            else:
                keep.append(mask)
        choices[i] = keep

    width = capacity[1]
    if capacity[-1] >= (width - 1) * len(rows) and n >= 25:
        hits = [0] * (n + 1)
        fresh = 0
        for row in rows:
            if len(row) == width:
                bit = fresh + 1
                fresh += bit
                for x in row:
                    hits[rank[x]] |= bit
        tagged = [[] for _ in range(n + 1)]
        for i in range(1, n + 1):
            for exclude in choices[i]:
                covered = ((1 << i) - 1) ^ exclude
                touch = 0
                while covered:
                    p = covered.bit_length()
                    touch |= hits[p]
                    covered ^= 1 << (p - 1)
                tagged[i].append((exclude, fresh ^ touch))

        def walk(left, depth, live):
            if depth == 2:
                return visit(left, depth)
            pivot = left.bit_length()
            probe = left & apart[pivot]
            bound = depth
            while probe:
                bound -= 1
                if not bound:
                    return False
                probe &= apart[probe.bit_length()]
            depth -= 1
            cap = capacity[depth]
            reduced = (width - 1) * depth
            for exclude, allow in tagged[pivot]:
                rest = left & exclude
                count = rest.bit_count()
                if count <= cap:
                    possible = live & allow
                    if count <= reduced + possible.bit_count() and walk(rest, depth, possible):
                        return True
            return False
    else:
        walk = None

    if capacity[1] == n:
        return 1

    def visit(left, depth):
        pivot = left.bit_length()
        probe = left & apart[pivot]
        bound = depth
        while probe:
            bound -= 1
            if not bound:
                return False
            probe &= apart[probe.bit_length()]
        depth -= 1
        cap = capacity[depth]
        if depth == 1:
            for exclude in choices[pivot]:
                rest = left & exclude
                if rest.bit_count() <= cap:
                    i = rest.bit_length()
                    if not rest & apart[i]:
                        for other in choices[i]:
                            if not rest & other:
                                return True
            return False
        for exclude in choices[pivot]:
            rest = left & exclude
            if rest.bit_count() <= cap and visit(rest, depth):
                return True
        return False

    limit = 2
    while capacity[limit] < n:
        limit += 1
    if walk:
        while not walk(full, limit, fresh):
            limit += 1
    else:
        while not visit(full, limit):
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
