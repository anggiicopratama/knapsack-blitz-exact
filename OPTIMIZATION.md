# Optimization

## Correctness baseline

The first exact implementation passed all four public examples but used dense capacity or value DP for most cases. It took about 0.98 seconds of CPU time on `p1-practice` on the local Android device and triggered the local wall-budget warning.

## Optimizations

1. Sort items by descending weight for sparse Pareto DP, prune dominated subset states, and convert to dense DP if the frontier exceeds 4096 states.
2. Keep dense capacity DP for very large item counts, avoiding per-item frontier sorting.
3. Restrict value DP to the reachable value range and process items by increasing value.
4. Generate both meet-in-the-middle halves, Pareto-prune one half, and use binary search instead of sorting and scanning both halves.
5. Use all-items-fit, empty, and single-item shortcuts before choosing a method.

## Hidden-like simulation

A separate local simulation generated suites matching the ten hidden-suite descriptions in `RULES.txt`. Every generated answer matched the direct reference methods. These are representative local timings, not server scores.

| Suite | Cases | First hybrid CPU | Optimized CPU |
|---|---:|---:|---:|
| Edge cases | 12 | 156.48 ms | 116.99 ms |
| Small random | 1500 | 285.49 ms | 154.62 ms |
| All items fit | 3 | 265.78 ms | 209.78 ms |
| 20,000 items / 250 usable | 1 | 209.49 ms | 136.06 ms |
| Mixed methods | 40 | 193.55 ms | 110.17 ms |
| Meet-in-the-middle | 3 | 1136.04 ms | 424.80 ms |
| n=150, W=8000 | 1 | 1256.17 ms | 321.98 ms |
| n=20,000, W=60 | 1 | 730.69 ms | 319.09 ms |
| Public practice | 20 | 333.15 ms | 150.05 ms |
| Small values | 2 | 1466.13 ms | 243.47 ms |

The process driver is unisolated and uses Python 3.13.18 locally; the server uses its pinned Python 3.13 runtime. Local timings are useful for comparisons but do not reproduce server CPU measurements or `result_sha256`.
