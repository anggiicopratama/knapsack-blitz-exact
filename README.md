# knapsack-blitz-exact

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/anggiicopratama/knapsack-blitz-exact/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/anggiicopratama/knapsack-blitz-exact/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An adaptive exact solver for the [0/1 Knapsack Blitz bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

- Entry fee: $0
- Entries close: 2026-12-11 22:00 UTC
- Runtime: Python 3.13, standard library only
- Deliverable: `main.py` at the repository root
- Input: `/input/<id>.in`
- Output: `/output/<id>.out`

## Local grading

Run from the unpacked kit directory:

```sh
node cli/makefun.mjs grade-local --kit . --bot ../solution --driver process --worktree
```

The process driver runs locally without Docker. It is unisolated, so its `result_sha256` is not expected to match the server sandbox.

## Solver

`main.py` selects an exact method for each case:

- all-items-fit and single-item shortcuts;
- Lagrangian reduced-cost fixing with exact integer bounds and packed core DP;
- exact-ratio branch-and-bound with prefix-sum bounds and a deterministic node limit;
- sparse Pareto DP with bounded conversion to packed big-integer capacity lanes;
- exact same-weight compression and dense capacity DP for very large item counts;
- packed big-integer value lanes for small total values;
- meet-in-the-middle with a Pareto frontier and binary search for large-weight cases with at most 30 items.

The implementation uses only the Python standard library, direct POSIX file I/O, and no network or compiled module. It reads and writes the required files and produces no standard-output protocol output.

## Validation

```sh
python3.13 -m unittest -v
```

The tests cover edge cases, every solver method, sparse-to-packed conversion, and randomized comparisons against brute force. See `OPTIMIZATION.md` for local benchmark results.

---

<sub>Entered on [make.fun](https://make.fun/?ref=8y56y4k7&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
