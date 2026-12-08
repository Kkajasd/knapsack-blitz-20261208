# 0/1 Knapsack Blitz — Fastest Exact Solver

A Python 3.13, standard-library-only program that solves batches of exact
0/1 knapsack cases as fast as possible — an entry for the make.fun bounty
"0/1 Knapsack Blitz: Fastest Solver Wins".

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Kkajasd/knapsack-blitz-20261208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Kkajasd/knapsack-blitz-20261208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

## How it works

`main.py` reads one batch from `/input/<id>.in` and writes one answer line
per case to `/output/<id>.out`. For each case it picks the cheapest exact
method the case admits:

- every usable item fits in the capacity → the sum of their values;
- a Pareto frontier over nondominated (weight, value) pairs, with a
  work-budget abort to the DP when the frontier stops being cheapest
  (n ≤ 2000);
- meet in the middle for n ≤ 34;
- DP over capacities (list-comprehension slices) or DP over values,
  whichever has fewer cells.

All answers are exact — no heuristics. Verified against brute force on
3,000 random small cases, against all four public kit examples, and
against an independent reference solver on synthetic copies of all ten
hidden-test shapes (all inside their time caps).
