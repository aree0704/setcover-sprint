import os


def solve(n, rows):
    freq = [0] * n
    for row in rows:
        for x in row:
            freq[x] += 1
    if 0 in freq:
        return -1
    rank = [0] * n
    for i, x in enumerate(sorted(range(n), key=freq.__getitem__, reverse=True)):
        rank[x] = i
    choices = [[] for _ in range(n + 1)]
    width = 0
    for row in sorted(rows, key=len, reverse=True):
        mask = 0
        for x in row:
            mask |= 1 << rank[x]
        for x in row:
            choices[rank[x] + 1].append(~mask)
        width = max(width, len(row))

    def visit(left, depth):
        if depth == 1:
            for exclude in choices[left.bit_length()]:
                if not left & exclude:
                    return True
            return False
        depth -= 1
        capacity = width * depth
        for exclude in choices[left.bit_length()]:
            rest = left & exclude
            if not rest or (rest.bit_count() <= capacity and visit(rest, depth)):
                return True
        return False

    limit = (n + width - 1) // width
    while not visit((1 << n) - 1, limit):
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
