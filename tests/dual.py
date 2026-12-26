"""Offline exact LP certificates. Integer dictionary simplex with a common divisor."""
from math import gcd


def dual(n, rows):
    # A row reads x_basic = rhs - sum(column[j] * x_j), scaled by denom.
    m = len(rows)
    table = []
    for row in rows:
        a = [0] * n + [1]
        for i in row:
            a[i] = 1
        table.append(a)
    table.append([-1] * n + [0])
    basic = list(range(n, n+m))
    free = list(range(n))
    denom = 1
    while True:
        objective = table[m]
        j = min((k for k in range(n) if objective[k] < 0),
                key=free.__getitem__, default=None)
        if j is None:
            break
        i = None
        for k in range(m):
            row = table[k]
            if row[j] <= 0:
                continue
            if i is None:
                i = k
                continue
            diff = row[-1] * table[i][j] - table[i][-1] * row[j]
            if diff < 0 or (not diff and basic[k] < basic[i]):
                i = k
        if i is None:
            raise ValueError('uncovered point')
        pivot = table[i]
        p = pivot[j]
        for k, row in enumerate(table):
            if k == i:
                continue
            c = row[j]
            if c:
                new = [(a*p - b*c)//denom for a, b in zip(row, pivot)]
                new[j] = -c
                table[k] = new
            elif p != denom:
                table[k] = [a*p//denom for a in row]
        pivot[j] = denom
        basic[i], free[j] = free[j], basic[i]
        denom = p
    weights = [0] * n
    prices = [0] * m
    for k, v in enumerate(basic):
        if v < n:
            weights[v] = table[k][-1]
    for k, v in enumerate(free):
        if v >= n:
            prices[v-n] = table[m][k]
    # Both sides feasible with identical objective proves optimality.
    assert min(weights) >= 0 and min(prices) >= 0
    assert sum(weights) == sum(prices) == table[m][-1]
    coverage = [0] * n
    for row, price in zip(rows, prices):
        assert sum(weights[i] for i in row) <= denom
        for i in row:
            coverage[i] += price
    assert min(coverage) >= denom
    factor = gcd(denom, *weights)
    return [w//factor for w in weights], denom//factor


def raised(n, rows, sequence, rounds=2, base=1, extra=1, stop=90):
    cap = max(map(len, rows))*base + extra
    through = [[] for _ in range(n)]
    room = []
    for j, row in enumerate(rows):
        room.append(cap - base*len(row))
        for x in row:
            through[x].append(j)
    weights = [base]*n
    total = n*base
    for _ in range(rounds):
        for x in sequence:
            if total >= stop:
                return weights
            if all(room[j] for j in through[x]):
                weights[x] += 1
                total += 1
                for j in through[x]:
                    room[j] -= 1
    return weights


def multiply(n, rows, rounds=6, target=120):
    w = [256]*n
    best = w
    high = max(map(len, rows))
    low = n
    for _ in range(rounds):
        loads = [sum(w[x] for x in row) for row in rows]
        peak = max(loads)
        if sum(w)*high > low*peak:
            best, high, low = w, peak, sum(w)
        pressure = [0]*n
        for row, load in zip(rows, loads):
            excess = max(0, load*6 - peak*5)
            if excess:
                for x in row:
                    pressure[x] += excess
        w = [max(1, (value*peak*4)//(peak*3+cost)) for value, cost in zip(w, pressure)]
    return [max(1, (value*target + low//2)//low) for value in best]
