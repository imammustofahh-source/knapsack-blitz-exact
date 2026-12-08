"""Exact 0/1 knapsack solver.

Input:  first integer T, then per case "N W" and N lines "weight value".
Output: one line per case, the exact optimum total value.

Per case the cheapest exact method is picked by estimated cost:
  * meet-in-the-middle with Pareto pruning for small n,
  * capacity DP when n * W is affordable,
  * value DP when n * total_value is affordable,
  * branch-and-bound (density order, fractional bound via prefix sums
    and binary search) for everything else.
Identical items are first merged by binary splitting, which shrinks
every method when duplicates are present. No heuristic answer is ever
returned: each path proves the optimum.
"""

import sys
from bisect import bisect_right
from collections import Counter


def merge_duplicates(items):
    """Binary-split groups of identical (weight, value) items."""
    counts = Counter(items)
    if len(counts) == len(items):
        return items
    merged = []
    for (w, v), c in counts.items():
        chunk = 1
        while c:
            take = chunk if chunk < c else c
            merged.append((w * take, v * take))
            c -= take
            chunk <<= 1
    return merged


def solve_mitm(items, capacity):
    half = len(items) // 2

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(sw + w, sv + v) for sw, sv in out if sw + w <= capacity]
        return out

    right = subsets(items[half:])
    right.sort()
    # Pareto frontier of the right half: weight up, value strictly up.
    frontier_w = []
    frontier_v = []
    best_so_far = -1
    for w, v in right:
        if v > best_so_far:
            best_so_far = v
            frontier_w.append(w)
            frontier_v.append(v)
    answer = 0
    for w, v in subsets(items[:half]):
        idx = bisect_right(frontier_w, capacity - w) - 1
        total = v + (frontier_v[idx] if idx >= 0 else 0)
        if total > answer:
            answer = total
    return answer


def solve_dp_capacity(items, capacity):
    dp = [0] * (capacity + 1)
    for w, v in items:
        prev = dp
        dp = prev[:w] + [a if a >= b + v else b + v
                          for a, b in zip(prev[w:], prev)]
    return dp[capacity]


def solve_dp_value(items, capacity, total_value):
    unreachable = capacity + 1
    dp = [unreachable] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        prev = dp
        dp = prev[:v] + [a if a <= b + w else b + w
                          for a, b in zip(prev[v:], prev)]
    for value in range(total_value, -1, -1):
        if dp[value] <= capacity:
            return value
    return 0


def solve_branch_bound(items, capacity, node_limit=None):
    """Exact branch-and-bound; returns None if node_limit is exceeded."""
    # Density order makes the fractional relaxation a tight bound.
    items = sorted(items, key=lambda it: it[1] / it[0], reverse=True)
    n = len(items)
    weights = [w for w, _ in items]
    values = [v for _, v in items]
    prefix_w = [0] * (n + 1)
    prefix_v = [0] * (n + 1)
    for i in range(n):
        prefix_w[i + 1] = prefix_w[i] + weights[i]
        prefix_v[i + 1] = prefix_v[i] + values[i]

    # Incumbents: density greedy, value greedy, best single item.
    best = max(values)
    for order in (range(n),
                  sorted(range(n), key=lambda i: -values[i])):
        room = capacity
        total = 0
        for i in order:
            if weights[i] <= room:
                room -= weights[i]
                total += values[i]
        if total > best:
            best = total

    def fractional_bound(i, room, value):
        # Whole items i..j-1 fit; item j may contribute fractionally.
        j = bisect_right(prefix_w, prefix_w[i] + room, i, n + 1) - 1
        total = value + (prefix_v[j] - prefix_v[i])
        if j < n:
            leftover = room - (prefix_w[j] - prefix_w[i])
            if leftover:
                total += values[j] * leftover / weights[j]
        return total

    stack = [(0, capacity, 0)]
    nodes = 0
    while stack:
        nodes += 1
        if node_limit is not None and nodes > node_limit:
            return None
        i, room, value = stack.pop()
        if value > best:
            best = value
        if i >= n or fractional_bound(i, room, value) <= best:
            continue
        stack.append((i + 1, room, value))  # skip item i
        if weights[i] <= room:              # take item i (explored first)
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
    if sum(w for w, _ in kept) <= capacity:
        return free_value + sum(v for _, v in kept)
    kept = merge_duplicates(kept)
    kept = [(w, v) for w, v in kept if w <= capacity]
    n = len(kept)
    total_value = sum(v for _, v in kept)
    cost_capacity = n * (capacity + 1)
    cost_value = n * (total_value + 1)
    dp_cost = min(cost_capacity, cost_value)
    def run_dp():
        if cost_capacity <= cost_value:
            return solve_dp_capacity(kept, capacity)
        return solve_dp_value(kept, capacity, total_value)

    # A small DP table is predictable and fast; just run it.
    if dp_cost <= 3_000_000:
        return free_value + run_dp()
    # Otherwise branch-and-bound usually proves optimality in a tiny
    # fraction of the DP table size. Give it a node budget scaled to
    # the DP cost, then fall back to a table (or meet-in-the-middle
    # for small n with a huge table) if the bound is too weak, as on
    # strongly correlated instances. With no affordable fallback,
    # branch-and-bound runs unbounded.
    if dp_cost > 60_000_000 and n > 44:
        return free_value + solve_branch_bound(kept, capacity)
    node_limit = min(800_000, max(100_000, dp_cost // 40))
    result = solve_branch_bound(kept, capacity, node_limit)
    if result is not None:
        return free_value + result
    if n <= 44 and dp_cost > 60_000_000:
        return free_value + solve_mitm(kept, capacity)
    return free_value + run_dp()


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 1
    out = []
    for _ in range(data[0]):
        if pos + 1 >= len(data):
            break
        n, capacity = data[pos], data[pos + 1]
        pos += 2
        items = list(zip(data[pos:pos + 2 * n:2], data[pos + 1:pos + 2 * n:2]))
        pos += 2 * n
        out.append(str(solve_one(items, capacity)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
