# knapsack-blitz-exact

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/imammustofahh-source/knapsack-blitz-exact/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/imammustofahh-source/knapsack-blitz-exact/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python 3 (standard library only, no
network). It reads `T` cases from stdin — each case is `N W` followed by
`N` lines of `weight value` — and prints the exact optimum value per
case, one per line.

Per case it picks the cheapest exact method by estimated cost:
branch-and-bound in density order with a fractional bound computed from
prefix sums and binary search (node-budgeted), capacity DP, value DP,
or meet-in-the-middle with Pareto pruning for small `n`. Identical
items are merged by binary splitting first. Every path proves the
optimum; there is no heuristic answer.

## Run it

```sh
printf '1\n3 50\n10 60\n20 100\n30 120\n' | python3 main.py
# 220
```

## License

MIT — see `LICENSE`.
