# 0/1 Knapsack Blitz solution

Initialized for the [0/1 Knapsack Blitz bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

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

## Solver requirements

The implementation must choose an exact method suitable for each case: capacity DP, value DP, meet-in-the-middle, or the all-items-fit shortcut. Approximations and heuristics do not qualify.
