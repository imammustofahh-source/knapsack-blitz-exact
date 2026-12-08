"""Exact 0/1 knapsack solver: reads T cases from stdin, prints optima.

Strategy is chosen per instance by estimated cost:
- meet-in-the-middle for n <= 44,
- capacity DP when n * W is small,
- value DP when n * total_value is small,
- branch and bound with a fractional-knapsack bound otherwise.
Every path returns the exact optimum; there is no heuristic answer.
"""

import sys
from bisect import bisect_right


def solve_mitm(items, capacity):
    half = len(items) // 2
    left, right = items[:half], items[half:]

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(sw + w, sv + v) for sw, sv in out if sw + w <= capacity]
        return out

    right_subs = subsets(right)
    right_subs.sort()
    pruned_w = []
    pruned_v = []
    best = -1
    for w, v in right_subs:
        if v > best:
            best = v
            pruned_w.append(w)
            pruned_v.append(v)
    answer = 0
    for w, v in subsets(left):
        idx = bisect_right(pruned_w, capacity - w) - 1
        total = v + (pruned_v[idx] if idx >= 0 else 0)
        if total > answer:
            answer = total
    return answer


def solve_dp_capacity(items, capacity):
    dp = [0] * (capacity + 1)
    for w, v in items:
        if w == 0:
            if v > 0:
                dp = [x + v for x in dp]
            continue
        prev = dp
        dp = prev[:w] + [a if a >= b + v else b + v
                          for a, b in zip(prev[w:], prev)]
    return dp[capacity]


def solve_dp_value(items, capacity):
    total_value = sum(v for _, v in items if v > 0)
    inf = capacity + 1
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        if v <= 0:
            continue
        prev = dp
        dp = prev[:v] + [a if a <= b + w else b + w
                          for a, b in zip(prev[v:], prev)]
    answer = 0
    for value in range(total_value, -1, -1):
        if dp[value] <= capacity:
            answer = value
            break
    return answer


def solve_branch_bound(items, capacity):
    # Sort by value density, best first; zero-weight value already removed.
    items = sorted(items, key=lambda it: it[1] / it[0], reverse=True)
    n = len(items)
    weights = [w for w, _ in items]
    values = [v for _, v in items]

    # Greedy incumbent.
    room = capacity
    best = 0
    for w, v in items:
        if w <= room:
            room -= w
            best += v

    # Suffix fractional bound helpers: cumulative weight/value from i.
    def bound(i, room, value):
        total = value
        while i < n and weights[i] <= room:
            room -= weights[i]
            total += values[i]
            i += 1
        if i < n and room > 0:
            total += values[i] * room / weights[i]
        return total

    stack = [(0, capacity, 0)]
    while stack:
        i, room, value = stack.pop()
        if value > best:
            best = value
        if i >= n:
            continue
        if bound(i, room, value) <= best:
            continue
        # Branch: skip item i, then take it if it fits (take explored first).
        stack.append((i + 1, room, value))
        if weights[i] <= room:
            stack.append((i + 1, room - weights[i], value + values[i]))
    return best


def solve_one(items, capacity):
    free_value = 0
    kept = []
    for w, v in items:
        if v <= 0:
            continue
        if w == 0:
            free_value += v
        elif w <= capacity:
            kept.append((w, v))
    if not kept or capacity == 0:
        return free_value
    n = len(kept)
    total_value = sum(v for _, v in kept)
    if n <= 44:
        return free_value + solve_mitm(kept, capacity)
    cost_capacity = n * (capacity + 1)
    cost_value = n * (total_value + 1)
    if cost_capacity <= 40_000_000 and cost_capacity <= cost_value:
        return free_value + solve_dp_capacity(kept, capacity)
    if cost_value <= 40_000_000:
        return free_value + solve_dp_value(kept, capacity)
    return free_value + solve_branch_bound(kept, capacity)


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    cases = data[pos]
    pos += 1
    out = []
    for _ in range(cases):
        if pos >= len(data):
            break
        n, capacity = data[pos], data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((data[pos], data[pos + 1]))
            pos += 2
        out.append(str(solve_one(items, capacity)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
