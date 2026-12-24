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

    complete = choices.copy()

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

    if capacity[1] == n:
        return 1

    def visit(left, depth):
        pivot = left.bit_length()
        probe = left & apart[pivot]
        if depth == 2:
            if probe:
                i = probe.bit_length()
                if not probe & apart[i]:
                    for other in complete[i]:
                        if not probe & other:
                            rest = left & other
                            if rest.bit_count() <= capacity[1]:
                                for exclude in choices[pivot]:
                                    if not rest & exclude:
                                        return True
            else:
                for exclude in choices[pivot]:
                    rest = left & exclude
                    if rest.bit_count() <= capacity[1]:
                        i = rest.bit_length()
                        if not rest & apart[i]:
                            for other in choices[i]:
                                if not rest & other:
                                    return True
            return False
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
            if rest.bit_count() <= cap and visit(rest, depth):
                return True
        return False

    limit = 2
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
