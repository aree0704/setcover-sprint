# Exact minimum set cover in Python 3.13
[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

## Method

Each subset is a row. The solver tries increasing row budgets. For most inputs it starts at the first budget for which the largest row sizes sum to at least the number of points. Two integers track the uncovered points and the surviving groups of points. A point in few or small rows receives a high bit. The highest uncovered bit selects the pivot.

The solver projects row complements onto the prefix ending at the pivot. It removes dominated choices on demand, except when the largest row contains at least 13 points and the pivot prefix has at least 24 bits. There it keeps all distinct projections to save pairwise comparisons. It checks the last pair directly, using the raw projection dictionary for the final row.

On systems of at least 30 points with at least six incidences per point on average, two ways of choosing the first two rows can shorten the successful search. Both need a budget of at least five.

* When row sizes span at least two and incidence averages at least nine, wait until the budget times the largest size exceeds the point count by at least five. Try surviving two-row starts in order of fewest uncovered points, breaking ties by most live groups and then mask value.
* On the other eligible systems, keep the two-row start that left the fewest points uncovered at either of two checkpoints, just after an admissible pair or after a penultimate choice. If the trial fails, try that start first at the next budget.

For at most 16 points, or at most 24 points and 24 rows, the solver skips the projection and group tables. It starts at the point count divided by the largest row size, rounded up, and caches failed budgets by uncovered set.

## Why it is exact

An absent point makes the answer −1. Otherwise all rows together are a cover. Both starting budgets are lower bounds because the sum of the selected sizes bounds the size of their union. A full row solves the instance immediately.

Every completion needs a row containing the pivot. Higher bits are already covered, so projection preserves every possible gain. Among projected rows, any superset can replace a subset at equal cost. Keeping extra candidates when the solver skips dominance simply explores more legal branches. Equal projections remove the same uncovered points. A group is live exactly when all its points are still uncovered, so equal projections also give the same live groups in a reachable state. It suffices to keep one transition per projection.

Let `b` be one less than the size of the last row used by the initial size bound. Lower it once more if the size spread is at least three and the mean incidence is at least nine. Keep it at least one throughout. Partition each row of size `s > b` into `s - b` private groups. Covering any member kills its group. If a row has lost `t` points, at most `t` groups have died. Its remaining gain is at most `b` plus its live group count. Smaller rows already fit under `b`. Each group belongs to one row, so any `d` distinct rows gain at most `d * b + total_live_groups` points. Repetitions can be omitted. When the live count reaches zero, the solver can skip further group updates.

A collection of pairwise incompatible points requires a separate row per point. Intersecting masks of points that share no row with each chosen point constructs such a collection. If it exceeds the budget, the branch fails. When checking the last pair, any residual point incompatible with the final pivot rules out a single finishing row.

Ordering changes which branch runs first. To refute a budget, every surviving two-row start is searched unless its complete state was already tried at this budget. Even when replaying an old start, both rows came from a legal branch. The small solver only skips a failed residual when the new budget is no larger. A selected row can never help again, so future choices depend only on what remains. Every step covers the pivot. Finishing early in the large solver would contradict a previously excluded smaller budget. Thus the first successful budget is optimal.

## Local CPU measurements

Local Python 3.13.18, one pinned CPU, mean net user plus system milliseconds per batch with approximate 95% intervals. Each paired comparison alternates the programs around a null process. The first four rows use 48 rounds. Mixed averages ten batches. The original reserve averages twenty more. A new set of twenty unused batches was measured for 36 rounds after the last code change. The separate v1 comparison used 36 rounds.

| Workload | Baseline | Entry | Paired change |
|---|---:|---:|---:|
| Practice | v2 33.989 ± 0.153 | 30.394 ± 0.199 | −3.595 ± 0.240 |
| Large | v2 40.258 ± 0.467 | 33.702 ± 0.444 | −6.557 ± 0.389 |
| Mixed | v2 37.080 ± 0.178 | 34.845 ± 0.093 | −2.235 ± 0.116 |
| Original reserve | v2 38.815 ± 0.103 | 36.401 ± 0.119 | −2.415 ± 0.077 |
| Unused | v2 38.148 ± 0.118 | 35.827 ± 0.104 | −2.322 ± 0.061 |
| Practice | v1 38.213 ± 0.309 | 29.859 ± 0.237 | −8.354 ± 0.225 |
| Large | v1 45.669 ± 0.431 | 32.932 ± 0.394 | −12.737 ± 0.483 |
| Mixed | v1 41.569 ± 0.286 | 34.131 ± 0.169 | −7.438 ± 0.189 |

The mean savings against v2 were 10.6% on practice, 16.3% on large, 6.0% on mixed, 6.2% on the original reserve and 6.1% on the new unused sample. Both public intervals were below the local targets. All seven generator families improved on 60-instance batches. Two shorter regrouped batches had slower point estimates with intervals spanning zero. The [experiment notes](NOTES.md) give the per-family results, timings of individual changes and correctness tests. Hidden cases and grader timing remain unknown.

## Running

Run `python3.13 -P -s main.py` with one `<id>.in` file in `/input` and an existing `/output` directory. Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to override those directories. The program writes `<id>.out` with one minimum per line.

From the project root, use Python 3.13 for the test drivers. The independent solver supplies expected answers for generated batches. Additional checks use union DP, including small systems expanded to 30–40 points by making indistinguishable copies of points. `bench.py` provides the original short comparison. `compare.py` and `confirm.py` take explicit round counts for the measurements above.

```sh
python3.13 tests/run_public.py
python3.13 tests/checker.py
python3.13 tests/generate.py
python3.13 tests/labels.py
python3.13 tests/run_public.py --all lab/*.py main.py
python3.13 tests/exhaustive.py lab/*.py main.py
python3.13 tests/duplicates.py lab/*.py main.py
python3.13 tests/lifted.py lab/*.py main.py
python3.13 tests/ban_cases.py
python3.13 tests/check_grid.py
python3.13 tests/compare.py lab/v2.py main.py --suite full --rounds 48
python3.13 tests/confirm.py prepare
python3.13 tests/confirm.py verify lab/*.py main.py
python3.13 tests/confirm.py lab/v2.py main.py 36
python3.13 tests/compare.py lab/v1.py main.py --rounds 36
python3.13 tests/nodes.py lab/v2.py before4
python3.13 tests/nodes.py main.py final4
```

The four public examples are the contest's own files, so this repository holds no copy: put the kit's `examples` folder at `tests/examples` first. The public test writes to `out/` by default. Generation places reproducible local cases and independent answers under `.work/`. The benchmark needs Linux with `taskset` and `os.wait4`. Without a repeat count it estimates a one-minute run from the warmup. Set `BENCH_CPU` to choose an allowed CPU.

## Licence

[MIT](LICENSE)
