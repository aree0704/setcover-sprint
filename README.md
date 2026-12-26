# Exact minimum set cover in Python 3.13
[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

## Method

The solver calls each subset a row. It tries increasing budgets for the number of rows, always branching on an uncovered point. The least common points in short rows tend to be the first pivots. Inputs with at most 16 points, or at most 24 points and 24 rows, use a separate width bound and a cache of failed budgets.

In the main search a point occupies one to three adjacent bits. A population count measures the total uncovered weight. If the longest row has at least six points and row sizes differ by at least three, two passes from rare to common raise weights while all incident rows have room. For fewer than six incidences per point on average, the ceiling is one above the longest row. At higher densities it is two above. Training and validation used separate generated seeds.

Each row stores two masks together. One removes covered points. The other removes marks for groups hit by those points. The group bound accounts for overlap with rows already chosen. A tight bound can force a sequence of choices without branching.

We build reduced lists only on first use. At bit positions 16 and up, rows with size spread at most two or maximum weighted size at least 13 use the raw list. The last pair always uses raw rows. In larger searches we expand two choices together, then rank the survivors by four times the remaining weight minus the number of live groups, smallest first. The score is a rounded approximation fitted to success labels on 6,000 generated systems. For each start, we remember a light residual with two slots left, including states reached during a forced sequence. At the next budget we try up to 16 of these with three slots.

## Why the answer is exact

**Root bound and termination.** A full row answers one. A point in no row makes a cover impossible. Otherwise the union of all rows is a cover. Positive whole blocks preserve exact membership. Even ignoring overlap and previous choices, the sum of the d heaviest row weights bounds the weight that d rows can cover. The first budget reaching the total weight is a lower bound. The small solver uses d times the maximum width. For a given residual, failure at a budget implies failure at all smaller budgets. Already chosen rows cover no remaining point, so caching by residual is valid.

**Projection and dominance.** Every completion contains a row through the pivot. All higher points are already covered. Intersecting the row complement with the prefix ending at the pivot preserves its effect. A previously retained complement contained in a new one gives a row covering at least as much of the residual. Replacing the new row by that earlier one preserves the existence of a completion. The earlier row's own group mask is used. Keeping extra choices, including ones dominated by a later row, is harmless. The raw path enumerates all choices.

**Group bound.** Let b be the positive floor chosen by the solver. A row of weight s above b owns s − b private nonempty groups. Allocate its weight units cyclically. For two groups, a point of weight at least two marks both, and single units alternate. With one group all points mark it. Covering a point of weight w therefore kills at most w groups per owner. If t units of a row are already covered, it has at least s − b − t groups left. Its additional gain is at most b plus its own live count. Lighter rows also satisfy this inequality. Since groups are private, any d distinct rows gain at most d times b plus the total live count. Repeating a row cannot increase the gain.

**Forced choices.** At equality, omitting any row that owns a live group would leave insufficient capacity. Select one such owner. It gains at most b plus its live count and kills at least its own live groups. Consequently the updated bound stays tight or becomes insufficient. We check for insufficiency after every forced pick. The argument also applies after a projected choice because groups touching a previously covered point are already dead.

**Last pair.** The incompatibility mask of a point contains the points sharing no row with it. Three pairwise incompatible remaining points rule out two rows. Otherwise enumerating every row through the pivot and checking the remainder for containment in one row is exact. Two incompatible points in that remainder reject it immediately. With no live groups, b bounds the last row's gain.

**Order and replay.** A saved two-slot state at budget d was reached by d − 2 legal rows, even if the last pick was forced and the subsequent bound failed. Three more rows supply a cover within d + 1. Failed probes never skip the full search. Every ranking changes only the order of valid choices. A complete cover before exhausting the current budget would contradict exclusion of smaller budgets. By induction the first successful budget is the optimum.

The [experiment notes](NOTES.md) give the fitting procedure, alternative proofs, timings and limits.

## CPU measurements

Each comparison used one pinned CPU, Python 3.13.18 with `-P -s`, and fresh processes including compilation and file access. Times are mean user plus system milliseconds per batch after subtracting an adjacent null process. Intervals are approximate 95% intervals on round means. Old and new alternated around the control. The paired change cancels the null cost. The first three rows pool two 148-round runs of the fixed program on CPU 4. The unseen set uses 56 rounds on 40 batches generated after all choices were fixed.

| Workload | v5 | v6 | Paired change | Reduction |
|---|---:|---:|---:|---:|
| Practice, 61 instances | 26.130 ± 0.562 | 23.383 ± 0.557 | −2.747 ± 0.529 | 10.5% |
| Large, 60 instances | 27.511 ± 0.721 | 25.309 ± 0.638 | −2.202 ± 0.454 | 8.0% |
| Mixed, 10 batches | 30.598 ± 0.418 | 27.176 ± 0.344 | −3.422 ± 0.183 | 11.2% |
| Unseen, 40 batches | 29.536 ± 0.327 | 25.825 ± 0.258 | −3.712 ± 0.116 | 12.6% |

The 21 and 22 ms local targets were missed. A separate 100-round public-only run measured 22.939 ± 0.481 and 24.367 ± 0.507 ms respectively. Load varied across runs. Six generator families improved in paired tests. The small family and a separate subset of 250 instances with at most 13 points were statistically inconclusive. The data cannot establish a guarantee for every instance or predict leaderboard times.

The three generated stress batches took 69.310 ± 1.083 ms in v5 and 64.077 ± 0.979 in v6 across 60 rounds. The paired saving was 5.233 ± 0.849 ms. The slowest v6 wall run there was 165.96 ms. A separate homogeneous timing campaign reached 329.84 ms wall on one batch. The notes give the full breakdown.

Earlier baselines were measured in separate 42-round comparisons on the ten mixed batches.

| Baseline | Baseline net ms | v6 net ms | Paired change |
|---|---:|---:|---:|
| v4 | 38.009 ± 1.030 | 27.167 ± 0.693 | −10.842 ± 0.523 |
| v2 | 39.295 ± 0.717 | 27.030 ± 0.669 | −12.265 ± 0.341 |
| v1 | 44.334 ± 1.112 | 25.862 ± 0.482 | −18.472 ± 0.650 |

## Running

Run `python3.13 -P -s main.py` with one `<id>.in` file in `/input` and an existing `/output` directory. The solver writes `<id>.out` with one answer per line. Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to override those directories. The program uses only the standard library.

From the project root, use the following commands. The checker computes independent answers. The notes include the additional training, single-maker and confirmation suites.

```sh
python3.13 tests/checker.py
python3.13 tests/generate.py
python3.13 tests/labels.py
python3.13 tests/run_public.py --all lab/*.py main.py
python3.13 tests/exhaustive.py lab/*.py main.py
python3.13 tests/duplicates.py lab/*.py main.py
python3.13 tests/lifted.py lab/*.py main.py
python3.13 tests/ban_cases.py
python3.13 tests/never6.py prepare
python3.13 tests/never6.py verify lab/*.py main.py
python3.13 tests/nodes.py lab/v5.py v5
python3.13 tests/nodes.py main.py v6
python3.13 tests/compare.py lab/v5.py main.py --rounds 148
python3.13 tests/never6.py never lab/v5.py main.py 56
python3.13 tests/compare.py lab/v5.py main.py --suite stress --rounds 60
```

For the original one-minute benchmark use `python3.13 tests/bench.py lab/v5.py main.py`.

The four public examples are the contest's own files, so this repository holds no copy: put the kit's `examples` folder at `tests/examples` first. The public test writes to `out/` by default. Generation places reproducible local cases and independent answers under `.work/`. The benchmark needs Linux with `taskset` and `os.wait4`. Without a repeat count it estimates a one-minute run from the warmup. Set `BENCH_CPU` to choose an allowed CPU.

## Licence

[MIT](LICENSE)
