# Revision 2 measurements

## Final comparison

Local Python 3.13.18, CPU 0, fresh processes with -P -s. Each run used 51 paired rounds after a warmup. tests/bench.py pins with taskset, puts a null process between the two entries, alternates their order and checks each answer byte for byte. It measures child user and system CPU with wait4. The intervals use the standard error of paired round averages with a rounded Student multiplier. They measure repeatability on these fixed inputs, not variation across unseen instances.

| Batch set | v1 ms | main.py ms | Paired saving ms |
|---|---:|---:|---:|
| mix00…09 | 41.194 ± 0.139 | 35.811 ± 0.094 | 5.383 ± 0.089 |
| Practice in first run | 38.175 ± 0.216 | 33.087 ± 0.202 | 5.088 ± 0.155 |
| First ten plus practice | 40.919 ± 0.132 | 35.563 ± 0.092 | 5.356 ± 0.083 |
| mix10…19 reserved from tuning | 39.815 ± 0.175 | 34.011 ± 0.147 | 5.805 ± 0.143 |
| Second ten plus practice | 39.729 ± 0.271 | 33.971 ± 0.158 | 5.758 ± 0.199 |

The two runs took 59.97 and 58.44 seconds. Null costs were 9.163 ± 0.049 and 9.182 ± 0.070 ms. Net CPU dropped 13.1% on the first ten and 14.6% on the second ten, below the requested 30%. Only 1.26% of recursive calls disappeared on the first ten. Most of the saving came from cheaper work within a call or during setup.

## Experiments

CPU is in ms per mixed batch, excluding interpreter control. Each comparison used mix00 through mix09 and also ran practice. Deltas subtract the named parent in the same alternating run. The intervals are approximate 95% intervals for repeated timings of fixed inputs. Pilot runs were short, so small differences across rows from separate runs should be treated cautiously. The final and holdout comparisons above are independent measurements.

| Experiment | Parent | CPU | Paired delta | Rounds | Decision |
|---|---|---:|---:|---:|---|
| blocks, 120 bits without groups | v1 | 64.04 | +19.70 ± 1.61 | 4 | Drop, uniform instances branch much more |
| blocks, 120 with groups | v1 | 60.58 | +18.67 ± 0.34 | 4 | Group tracking helps but costs setup time |
| blocks, 120 with groups, packing off | v1 | 64.17 | +23.10 ± 2.72 | 3 | Keep disjoint packing |
| blocks, 60 with groups | v1 | 69.54 | +28.35 ± 0.98 | 4 | Drop, bad graph search order and loose bounds |
| blocks, 240 with groups | v1 | 65.85 | +24.90 ± 0.66 | 4 | Drop, wider masks do not help |
| Exact size set lookup in the last row | v1 | 41.59 | +0.51 ± 0.18 | 5 | Drop, only applies at exact capacity |
| Cache complete input lines | v1 | 41.57 | +0.69 ± 0.51 | 5 | Drop, little repetition |
| Fused score and capacity pass with greedy certificate | v1 | 41.10 | −0.05 ± 0.69 | 6 | Keep pass fusion in later experiments, drop greedy check |
| dual, two simultaneous thresholds | v1 | 44.37 | +3.09 ± 0.27 | 5 | Drop, fewer nodes but extra setup and counts |
| threshold, lower cutoff on uneven rows with empty-group test | v1 | 40.36 | −0.81 ± 0.23 | 14 | Refine, higher node count on fixed count |
| Bound by largest projected last row | v1 | 42.29 | +0.81 ± 0.36 | 8 | Drop, added work per candidate |
| Split sparse systems into connected components at root | threshold | 41.18 | +0.29 ± 0.34 | 6 | Drop, no measurable gain |
| dense, lower cutoff only on dense uneven rows and general empty-group test | threshold | 39.24 | −1.39 ± 0.29 | 9 | Keep, avoids most of the fixed count regression |
| demand, on-demand pivot reduction | dense | 37.54 | −1.60 ± 0.42 | 7 | Keep, avoid sorting unused pivots |
| fusion, points and destroyed groups in one integer | demand | 40.90 | +3.44 ± 0.25 | 5 | Drop, extra shifts and wider operands |
| empty, skip all group transitions once empty | demand | 36.56 | −0.91 ± 0.26 | 7 | Keep, irreversible state |
| Recompute point scores after removing each pivot | empty | 40.05 | +3.74 ± 0.46 | 6 | Drop, 343,991 nodes but expensive setup |
| flat, single split and mapped integers | empty | 36.11 | −0.37 ± 0.16 | 23 | Keep, simpler parsing |
| Deferred transition table and raw last row scan | flat | 35.62 | −0.32 ± 0.16 | 8 | Keep, final search strategy |
| Tighter final gain using live count | Final strategy | 35.78 | −0.07 ± 0.10 | 24 | Drop, within noise |
| Reuse an incompatible point to prefilter both rows | Final strategy | 36.98 | +1.09 ± 0.14 | 12 | Drop, added branch cost |

The other of the last three unsuccessful experiments changed ordering by using powers of row size plus one. Squaring, cubing and taking the fifth power increased nodes to 382,154, 395,804 and 434,022 respectively. This was screened by node count alone. Tuning stopped there. The nine files in lab/ preserve the named milestones, including the exact v1 snapshot. Other exploratory variants were temporary.

## Why the bit weights lost

The blocks experiment starts every point at one and gives each row a budget of at least its size. In two passes in constrained-point order, raise each point by the least unused budget among its incident rows, with a per-pass cap. Every point keeps a nonempty block, so the highest bit still identifies a pivot. Projection, dominance and group updates remove complete blocks. A row of weighted size s above the threshold has s minus the threshold groups of unit bits. Losing t bits can hit at most t groups of that row. The same proof as in the README applies.

The sum of the largest d weighted sizes bounds the total weight d rows can remove. With the largest weighted size W, dividing each point weight by W gives feasible fractional set cover dual prices. The experiment takes the stronger of the unweighted and weighted root lower bounds. For reproduction use `BITS=60 GROUPS_ON=1 python3.13 tests/nodes.py lab/blocks.py g60` and substitute 120 or 240. The default is 120 without groups. Set `PACK_ON=0` to disable greedy packing while keeping the final one-row compatibility check.

| Target | Mean bits | Initial depth exact / 513 | Nodes | Fixed count | Graph |
|---|---:|---:|---:|---:|---:|
| v1 | 37.05 | 39 | 377,988 | 103,509 | 65,028 |
| 60 with groups | 60.18 | 48 | 696,432 | 80,766 | 343,369 |
| 120 with groups | 123.78 | 46 | 547,102 | 109,811 | 155,484 |
| 240 with groups | 247.77 | 46 | 586,534 | 115,672 | 175,691 |
| Final | 37.05 | 39 | 373,234 | 103,742 | 65,028 |

The 60-bit setting improved the bound on some sparse inputs. Its nine extra exact starts were five partitions and four small instances. No fixed count or chance instance started at its optimum. At 120 bits without groups, the search took 781,808 calls. Nonuniform weighting weakened pruning on many equal-size rows, where the original unit weights already saturate every row constraint.

## Node distribution

After tests/generate.py, run tests/labels.py to replay the fixed seed. It verifies input instances and oracle answers before writing maker names alongside the generated data. tests/nodes.py uses a call profiler outside the timed runs. Its CSV has a row per instance, trial depth and remaining depth with the maker, initial limit, answer, bit width and node count. Give a third argument of 56 to include every mixed batch. The default is the ten tuning batches. Impossible cases are recorded in the CSV and excluded from the 513 solvable cases below. A node is a call to walk, including the last pair test. A proof is the trial at optimum minus one, with zero nodes if already excluded by the initial bound.

| Maker | Cases | v1 nodes | Final nodes | v1 proof | Final proof | v1 feasible | Final feasible |
|---|---:|---:|---:|---:|---:|---:|---:|
| sizes | 157 | 136843 | 136843 | 81820 | 81820 | 52022 | 52022 |
| fixed count | 111 | 103509 | 103742 | 71020 | 71740 | 26708 | 25252 |
| neighborhoods | 86 | 65028 | 65028 | 37439 | 37439 | 27580 | 27580 |
| chance | 70 | 44155 | 39168 | 34521 | 30209 | 7356 | 6717 |
| hidden partition | 66 | 27968 | 27968 | 5415 | 5415 | 22378 | 22378 |
| figures | 12 | 443 | 443 | 17 | 17 | 426 | 426 |
| small | 11 | 42 | 42 | 8 | 8 | 30 | 30 |
| Total | 513 | 377988 | 373234 | 230240 | 226648 | 136500 | 134405 |

| Remaining rows | v1 proof | Final proof | v1 feasible | Final feasible |
|---:|---:|---:|---:|---:|
| 2 | 86973 | 80774 | 64221 | 62093 |
| 3 | 63263 | 65718 | 34396 | 34429 |
| 4 | 43616 | 43767 | 20883 | 20883 |
| 5 | 22076 | 22077 | 10464 | 10464 |
| 6 | 9144 | 9144 | 3901 | 3901 |
| 7 | 3244 | 3244 | 1413 | 1413 |
| 8 | 1188 | 1188 | 615 | 615 |
| 9 | 441 | 441 | 285 | 285 |
| 10 | 183 | 183 | 155 | 155 |
| 11 | 64 | 64 | 90 | 90 |
| 12 | 29 | 29 | 37 | 37 |
| 13 | 14 | 14 | 22 | 22 |
| 14 | 5 | 5 | 13 | 13 |
| 15 | 0 | 0 | 5 | 5 |

Earlier trials accounted for 11,248 and 12,181 calls respectively. Across all trials the two-row leaves fell from 152,884 to 144,268. The sizes maker still accounts for the most work. The two-threshold experiment cut its node count to 108,185 but lost time across the mixed batches. The final version keeps the cheaper bound and avoids group work after the last group dies.

## Profiling and validation

The final in-process profile used 12 rounds with tests/profile_entry.py. Of 1,193 body samples, 885 were in search (74.2%), 248 in setup and pivot reduction (20.8%) and 60 in input, dispatch and output (5.0%). Compilation averaged 0.90 ms against 0.85 ms for v1. v1 had about 26% setup and 7% I/O. Sampling suppresses direct exit and includes profiler overhead, so use the whole-process table for comparisons.

Each retained file passed all four public examples (163 instances) and 3,362 independent generated answers, including 3,117 mixed instances, the 64-instance edge batch, the singleton and 180 stress instances. The entry also passed all 65,808 nonempty families on up to four points against union DP. Wall time in one unpinned validation run reached 48.54 ms on public large, 56.18 ms on the slowest of 56 mixed batches and 128.08 ms on the slowest stress batch. The three stress batches took 1.83–2.04 million oracle calls each compared with 540,954 for practice.

The generator approximates the official maker mix and reference workload. The local interpreter differs slightly from the kit's documented 3.13.17 release pin. Hidden cases, grader timing, qualification and ranking remain unverified. Search is exponential in the worst case.

## Possible follow-up experiments

1. Evaluate point weights only after cheap search has identified an expensive residual instance.
2. Use a second threshold only for a narrow range of remaining depths on uniform inputs.
3. Compare exact tail tables shared across subproblems with the cost of indexing their reachable prefixes.

