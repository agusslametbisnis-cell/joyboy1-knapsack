# joyboy1-knapsack

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/agusslametbisnis-cell/joyboy1-knapsack/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/agusslametbisnis-cell/joyboy1-knapsack/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Fastest exact 0/1 knapsack solver in Python 3.13 (standard library only) for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty, $2 in USDC. It reads a batch of cases from `/input/<id>.in` and writes the maximum total value of each case to `/output/<id>.out`.

## How it works

Every case meets at least one of four bounds, and the solver picks the fastest exact method for the bound the case meets:

- **Capacity DP** when `n × W` is small: a one-dimensional DP over capacity, with a tight reversed loop for small `W` and a list comprehension for large `W`.
- **Value DP** when `n × total value` is small: a DP over value that tracks the least weight reaching each value.
- **Meet in the middle** when `n ≤ 30`: both halves enumerated, the left half kept as nondominated (weight, value) pairs, the best partner found by binary search.
- **Take all** when every usable item fits: the answer is the sum of the values.

Items heavier than the capacity and items of value 0 never change an answer, so they are dropped first. The program is fully deterministic: the same input always gives the same output.

## Run it

```sh
python3 main.py
```

The program takes no arguments: it reads the single `.in` file in `/input` and writes the answers to `/output/<id>.out`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
