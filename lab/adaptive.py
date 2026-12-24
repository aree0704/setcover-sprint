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
    for i, x in enumerate(sorted(range(n), key=score.__getitem__, reverse=True)):
        rank[x] = i + 1
    choices = [[] for _ in range(n + 1)]
    apart = [(1 << n) - 1] * (n + 1)
    capacity = [0]
    for row in sorted(rows, key=len, reverse=True):
        mask = 0
        for x in row:
            mask |= 1 << (rank[x] - 1)
        exclude = ~mask & apart[0]
        for x in row:
            i = rank[x]
            choices[i].append(exclude)
            apart[i] &= exclude
        capacity.append(capacity[-1] + len(row))

    use_bound = capacity[1] * len(choices[n]) < n

    def visit(left, depth):
        pivot = left.bit_length()
        if depth == 1:
            if not left & apart[pivot]:
                for exclude in choices[pivot]:
                    if not left & exclude:
                        return True
            return False
        if use_bound or depth < 4:
            probe = left & apart[pivot]
            bound = depth
            while probe:
                bound -= 1
                if not bound:
                    return False
                probe &= apart[probe.bit_length()]
        depth -= 1
        cap = capacity[depth]
        for exclude in choices[pivot]:
            rest = left & exclude
            if not rest or (rest.bit_count() <= cap and visit(rest, depth)):
                return True
        return False

    limit = 1
    while capacity[limit] < n or not visit(apart[0], limit):
        limit += 1
    return limit


def main():
    folder = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    output = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(folder)
    lines = iter(open(folder + '/' + name, 'rb').read().splitlines())
    answers = []
    for _ in range(int(next(lines))):
        n, m = map(int, next(lines).split())
        rows = [list(map(int, next(lines).split()[1:])) for _ in range(m)]
        answers.append(str(solve(n, rows)))
    with open(output + '/' + name[:-2] + 'out', 'w') as f:
        f.write('\n'.join(answers) + '\n')


main()
