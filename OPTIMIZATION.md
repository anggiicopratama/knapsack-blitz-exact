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

## Second iteration

- Exact-ratio branch-and-bound with prefix-sum/binary-search upper bounds solved all 20 public practice cases in 5,894 nodes and about 45 ms locally, before any fallback.
- Sparse-to-packed conversion reduced the n=150 benchmark to about 47 ms while retaining the 13 ms sparse path on the n=250 benchmark.
- Packed value lanes passed 1,000 randomized comparisons and reduced a 500-item small-values case to about 23 ms from about 72 ms.
- Alternating subprocess benchmarks of direct POSIX I/O plus fast exit produced a 201.27 ms median on public practice, compared with 242.13 ms for the previous file-I/O version.

## Third iteration

- Ratio ordering uses fast float keys with exact integer tie groups. Combined with one greedy pass and Lagrangian reduced-cost fixing, public practice fell from about 47 ms to 25 ms in the reduced-core benchmark.
- Same-weight compression keeps only the `capacity // weight` highest values for each weight. On the 20,000-item, capacity-60 benchmark it reduced the input to 261 items and the solve time from about 479 ms to 33 ms.
- Randomized tests compare reduction, compression, packed lanes, sparse conversion, and branch-and-bound against direct reference methods.

## Fourth iteration

- Removed the `functools` import. Exact ratio ties now use integer insertion sort only inside equal-float groups, reducing module-import overhead while preserving exact ordering.
- Combined greedy and prefix-sum construction and hoisted the incumbent bound outside the reduction loop.
- The third official entry scored 100 and improved from 280 ms to 230 ms; this iteration targets the remaining interpreter and reduction overhead.

The process driver is unisolated and uses Python 3.13.18 locally; the server uses its pinned Python 3.13 runtime. Local timings are useful for comparisons but do not reproduce server CPU measurements or `result_sha256`.
