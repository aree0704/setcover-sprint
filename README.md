# Exact minimum set cover in Python 3.13
[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

## Method

Each subset is a row. The solver keeps two integers during iterative deepening. One tracks uncovered points. The other tracks groups of points that still allow a row to make a large contribution.

Points lying in few or small rows get the high bits. The highest uncovered bit selects the next point to cover. Every higher bit has already been removed, so each candidate row can be projected onto a fixed prefix. The solver discards duplicates and dominated projections once per pivot. It tries larger projections first, breaking ties in favor of constrained points.

For a trial budget of `d` rows, the sum of the largest `d` sizes bounds the number of points they can cover. A second bound reacts to overlap. Choose a threshold `b` one below the size of the last row needed by the initial size bound, with a minimum of one. Partition every row of size `s > b` into `s - b` groups. A group stays live until any of its points is covered. One precomputed AND per branch updates all groups at once.

## Why the answer is exact

* An absent point makes the answer −1. Otherwise all rows together give a cover.
* Every completion must cover the pivot. A row can be replaced by one covering a superset of its remaining points for the same cost. The projection therefore preserves an optimal branch.
* If a row has lost `t` points, at most `t` of its groups have died. Its remaining gain is at most `b` plus its live group count. Groups belong to individual rows, so `d * b + total_live_groups` bounds the gain of any `d` distinct rows. Small rows already fit under `b`.
* Whenever the solver collects mutually incompatible points, each requires a different row. Skipping this test in some branches affects time only.
* The last two choices are enumerated directly. Depths below the current one have already been ruled out, so the search cannot finish early with a shorter cover. The first successful depth is the minimum.

## Measurements

Local Python 3.13.18, one pinned CPU, whole-process user plus system time minus the null interpreter run. The table gives milliseconds per batch with approximate 95% confidence intervals over 14 paired rounds after warmup.

| Workload | First version | Final entry |
|---|---:|---:|
| Ten generated batches and practice | 299.93 ± 3.30 | 40.60 ± 0.52 |
| Generated only | 310.52 ± 3.61 | 40.90 ± 0.53 |
| Public practice | 194.05 ± 0.89 | 37.64 ± 0.59 |

The paired saving was 259.33 ± 2.84 ms per batch. In a separate correctness run, wall time including startup was 58.84 ms on public large and at most 140.52 ms on the three generated stress batches. These local measurements cannot predict a leaderboard rank. [Experiment notes](NOTES.md) include the comparison table, sampling details and limitations.

## Running

Run `python3.13 -P -s main.py` with one `<id>.in` file in `/input` and an existing `/output` directory. Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to override those directories. The program writes `<id>.out` with one minimum per line.

From the project root, use Python 3.13 for the test drivers. They pass their own interpreter and the contest flags to each entry process.

```sh
python3.13 tests/run_public.py
python3.13 tests/checker.py
python3.13 tests/generate.py
python3.13 tests/run_public.py --all
python3.13 tests/exhaustive.py
python3.13 tests/bench.py lab/first.py main.py 14
python3.13 tests/bench.py lab/first.py main.py --holdout
```

The four public examples are the contest's own files, so this repository holds no copy: put the kit's `examples` folder at `tests/examples` first. The public test writes to `out/` by default. Generation places reproducible local cases and independent answers under `.work/`. The benchmark needs Linux with `taskset` and `os.wait4`. Without a repeat count it estimates a one-minute run from the warmup. Set `BENCH_CPU` to choose an allowed CPU.

## Licence

[MIT](LICENSE)

