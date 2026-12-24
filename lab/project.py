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

    # Order by contribution among points still possible at this pivot.
    for i in range(1, n + 1):
        prefix = (1 << i) - 1
        choices[i] = sorted({mask & prefix for mask in choices[i]}, key=int.bit_count)

    def visit(left, depth):
        pivot = left.bit_length()
        probe = left & apart[pivot]
        bound = depth
        while probe:
            bound -= 1
            if not bound:
                return False
            probe &= apart[probe.bit_length()]
        if depth == 1:
            for exclude in choices[pivot]:
                if not left & exclude:
                    return True
            return False
        depth -= 1
        cap = capacity[depth]
        for exclude in choices[pivot]:
            rest = left & exclude
            if rest.bit_count() <= cap and visit(rest, depth):
                return True
        return False

    limit = 1
    while capacity[limit] < n or not visit(full, limit):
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
