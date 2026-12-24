# Exact minimum set cover in Python 3.13
[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aree0704/setcover-sprint/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

## Method

Each subset is a row. The solver tries increasing numbers of rows, starting at the first depth where the largest row sizes sum to at least the universe size. It tracks the uncovered points and the surviving groups of points in two integers.

A point in few or small rows receives a high bit. The highest uncovered bit selects a pivot. All higher points have already been covered, so the solver projects every candidate onto the prefix ending at its pivot. It sorts and removes dominated projections only when it needs to branch there. The last row can be checked directly against the projection dictionary.

## Why the bounds are exact

An absent point makes the answer −1. Otherwise the union of all rows is a cover. Every completion must include a row covering the pivot. Replacing it with a row covering a superset of its remaining points costs no more. Projection and dominance therefore preserve an optimal branch.

To account for overlap, choose a threshold `b` one below the size of the last row needed by the initial size bound, with a minimum of one. If the largest row is bigger than `b + 1` and there are at least six incidences per point on average, lower `b` by one, still keeping it positive. These choices affect speed only.

Partition each row of size `s > b` into `s - b` private groups. A group dies when any member is covered. If a row has lost `t` points, at most `t` of its groups have died. Its remaining gain is at most `b` plus its live group count. Small rows already fit under `b`. Since each group belongs to one row, any `d` distinct rows can cover at most `d * b + total_live_groups` new points. A single AND updates all groups. **Once no groups survive, no future row can gain more than `b` points.** The solver then skips group transitions entirely and checks that tighter limit even on the final row.

The solver also collects points that cannot share any row. Each needs a different row, giving another safe lower bound. The final pair is checked directly. All smaller depths have already been excluded, so finishing early inside an attempted depth is impossible. The first successful depth is the exact minimum.

## Local measurements

Python 3.13.18 on one pinned CPU. Entries run in fresh processes with `-P -s`. Values are mean user plus system milliseconds per batch after subtracting the null process, with approximate 95% confidence intervals across paired rounds.

| Workload | v1 | Revision 2 |
|---|---:|---:|
| Ten tuning batches | 41.194 ± 0.139 | 35.811 ± 0.094 |
| Public practice in the same run | 38.175 ± 0.216 | 33.087 ± 0.202 |
| Ten held-out batches | 39.815 ± 0.175 | 34.011 ± 0.147 |

The tuning batches used 13.1% less net CPU, short of the 30% goal. Whole-process wall time including startup was 48.54 ms on public large and at most 128.08 ms on the three generated stress batches in a correctness run. These measurements give no guarantee on other machines or unseen inputs. [Experiment notes](NOTES.md) include the weighting experiments, node counts and timing methodology.

## Running

Run `python3.13 -P -s main.py` with one `<id>.in` file in `/input` and an existing `/output` directory. Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to override those directories. The program writes `<id>.out` with one minimum per line.

From the project root, use Python 3.13 for the test drivers. They pass their own interpreter and the contest flags to each entry process.

```sh
python3.13 tests/run_public.py
python3.13 tests/checker.py
python3.13 tests/generate.py
python3.13 tests/run_public.py --all
python3.13 tests/exhaustive.py
python3.13 tests/bench.py lab/v1.py main.py
python3.13 tests/bench.py lab/v1.py main.py --holdout
python3.13 tests/labels.py
python3.13 tests/nodes.py lab/v1.py before
python3.13 tests/nodes.py main.py after
```

The four public examples are the contest's own files, so this repository holds no copy: put the kit's `examples` folder at `tests/examples` first. The public test writes to `out/` by default. Generation places reproducible local cases and independent answers under `.work/`. The benchmark needs Linux with `taskset` and `os.wait4`. Without a repeat count it estimates a one-minute run from the warmup. Set `BENCH_CPU` to choose an allowed CPU.

## Licence

[MIT](LICENSE)
