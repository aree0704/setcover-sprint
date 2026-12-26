# Exact minimum set cover in Python 3.13
[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

## Method

Each subset is a row. We try increasing budgets for the number of rows. The search pivots on the highest uncovered point, giving high positions to points that occur in fewer or shorter rows. A point of weight w occupies w adjacent bits. A population count gives the total uncovered weight.

For uneven systems with a longest row of at least six, we raise weights when the size spread is at least five, or at least three with average incidence at most nine. All weights start at one. In two passes from rarest to most common, add one if all incident rows stay within one unit of the original maximum size. Each row also owns private groups of weight units. Covering any member kills its group. During setup we pack point bits and group marks together so one OR per point builds both masks.

The first budget is the number of heaviest rows needed for their weights to sum to the total point weight. Each pivot uses row complements projected onto its prefix. The solver reduces dominated options on demand, except on wide rows with long prefixes. It checks the final pair directly.

When the budget is at least five and the weighted universe has at least 30 units (36 for maximum weight at most seven), we expand two choices together. We rank surviving starts by four times the remaining weight minus the number of live groups, smallest first. This is a rounded approximation of a pairwise ranking fit on 6,000 generated systems. For each start we save the lightest residual encountered with two slots left. On the next budget we try up to 16 saved states with three slots before starting a new search.

Small systems (up to 16 points, or up to 24 points and 24 rows) use a separate search with a width bound and a cache of failed budgets.

## Why it is exact

**Starting bound.** An absent point makes the answer −1. Otherwise all rows together cover the universe. A full row gives answer one. Every point has positive weight and a row covers whole blocks. The weight of a union cannot exceed the sum of the row weights. Even allowing the heaviest d rows regardless of prior choices gives an upper bound on what d rows can still cover. The small solver uses d times maximum width. A failed residual cannot succeed with an equal or smaller budget, and a previously used row cannot cover another remaining point.

**Projection.** Every completion uses a row containing the pivot. All bits above it are already covered. Two equal projections have identical effects on the residual and on the live groups, since any group touching a higher covered point is already dead. Replacing a projected row by a superset cannot increase the required number of choices. Keeping extra rows on large prefixes is safe. If three points cannot share rows pairwise, two choices are insufficient. The same argument rejects four incompatible points with three choices and two with one. The last-row test is exact containment.

**Weighted group bound.** Let b be a positive floor. A row of weight s above b owns s − b distinct nonempty groups. Assign its units cyclically to groups. For two groups we put points of weight two or three in both groups and alternate the unit-weight points. In all cases losing a point of weight w kills at most w groups of that row. A row that has lost t units has at least s − b − t surviving groups, so its possible gain is at most b plus its live group count. Lighter rows already satisfy this bound. Since groups belong to one row each, d distinct rows gain at most d × b plus the total number of live groups. Repeated rows cannot improve a cover.

**Forced rows.** If the remaining weight equals that upper bound, omitting even one live owner would make the bound too small. Select an owner, update the residual and all groups, and check the bound again. The new bound can only be tight or insufficient. Indeed the chosen row gains at most b plus its own live groups, and at least those groups disappear. When no groups survive, each future row can gain at most b units.

**Ordering and replay.** An unsuccessful trial with budget d reaches each saved two-slot state after selecting d − 2 legal rows. A successful three-row completion there supplies a cover of at most d + 1 rows. If these probes fail, the next full search still considers all admissible starts. The ranking never establishes feasibility or rules a branch out. Finishing before the last choice would contradict exclusion of all smaller budgets. The first successful budget is therefore optimal.

The [experiment notes](NOTES.md) give separate proofs and measurements for the alternatives.

## CPU measurements

These are local Python 3.13.18 results in net CPU milliseconds per batch. The program and baseline alternated around a null process on one pinned CPU. All values are means with approximate 95% intervals from round averages. The v4 comparison used 110 rounds for the first four rows, then 48 rounds on the 32 never-tuned batches. The earlier baselines had their own 32-round runs. Repeated runs can differ in absolute speed on this shared host.

| Workload | Baseline | Entry | Paired change |
|---|---:|---:|---:|
| Practice | v4 31.872 ± 0.586 | 25.101 ± 0.438 | −6.771 ± 0.491 |
| Large | v4 34.946 ± 0.575 | 26.272 ± 0.532 | −8.674 ± 0.514 |
| Mixed, 10 batches | v4 36.083 ± 0.214 | 29.192 ± 0.211 | −6.890 ± 0.169 |
| Previous reserve, 20 batches | v4 37.792 ± 0.247 | 29.518 ± 0.265 | −8.274 ± 0.167 |
| Never tuned, 32 batches | v4 37.487 ± 0.801 | 30.164 ± 0.690 | −7.323 ± 0.152 |
| Mixed | v2 37.805 ± 0.349 | 28.732 ± 0.203 | −9.073 ± 0.301 |
| Mixed | v1 43.920 ± 0.706 | 29.292 ± 0.557 | −14.629 ± 0.356 |

The entry used 21.2% less net CPU than v4 on practice, 24.8% less on large, 19.1% less on mixed and 19.5% less on never-tuned inputs. The 22 and 23 ms local goals were missed. Five of seven makers improved on 60-instance batches. The figure result was inconclusive and small batches were slower by 0.333 ± 0.118 ms. The results cannot predict official CPU times or placement.

## Running

Use `python3.13 -P -s main.py` with one `<id>.in` file in `/input` and an existing `/output` folder. The entry writes `<id>.out` in order, one minimum per line. Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to override either folder. The entry uses only the standard library.

Run these commands from the project root. The independent checker supplies expected answers for local data. The expanded DP cases duplicate points and rows without changing the optimum. Use the notes for training, exact LP certificates and single-maker reproduction.

```sh
python3.13 tests/checker.py
python3.13 tests/generate.py
python3.13 tests/labels.py
python3.13 tests/run_public.py --all lab/*.py main.py
python3.13 tests/exhaustive.py lab/*.py main.py
python3.13 tests/duplicates.py lab/*.py main.py
python3.13 tests/lifted.py lab/*.py main.py
python3.13 tests/ban_cases.py
python3.13 tests/compare.py lab/v4.py main.py --suite full --rounds 110
python3.13 tests/never5.py prepare
python3.13 tests/never5.py verify lab/*.py main.py
python3.13 tests/never5.py lab/v4.py main.py 48
python3.13 tests/nodes.py lab/v4.py v4
python3.13 tests/nodes.py main.py v5
```

For the original one-minute benchmark use `python3.13 tests/bench.py lab/v4.py main.py`.

The four public examples are the contest's own files, so this repository holds no copy: put the kit's `examples` folder at `tests/examples` first. The public test writes to `out/` by default. Generation places reproducible local cases and independent answers under `.work/`. The benchmark needs Linux with `taskset` and `os.wait4`. Without a repeat count it estimates a one-minute run from the warmup. Set `BENCH_CPU` to choose an allowed CPU.

## Licence

[MIT](LICENSE)
