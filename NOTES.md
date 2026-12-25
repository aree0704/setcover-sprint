# Search experiments

## Revision 4

The comparison baseline is the unchanged revision 2 entry in `lab/v2.py`. Revision 3 kept that entry. No other submission was used. All policy choices below are functions of the input sizes, incidence counts and current budget.

### How to read the measurements

Each comparison uses fresh processes on one CPU, alternating old / null / new with new / null / old. The timer reads child user plus system time with `wait4`. The null script removes estimated startup from both programs. Import, main-script compilation, input, solving and writing remain charged. There is one unmeasured warmup round. The paired difference cancels the null measurement. The approximate 95% intervals use the sample standard deviation across round means and a Student multiplier. They describe repeat noise on these fixed inputs. They do not estimate the variation across unknown contest inputs.

Practice and large refer to the two public timed workloads. Mixed is the average per batch over mix00–09. The family experiments regroup mix00–35 by generator, with up to 64 instances per process. The final evaluation reserves mix36–55 from revision 4 tuning. Earlier revisions used their own partitions. All times are milliseconds. In the change tables **negative is faster**. Each row compares a complete program with v2. Changes from different experiments cannot be added.

### One change at a time

The first six comparisons used 56 rounds. The complete implementation of the lower floor rule is in `lab/contrast.py`. The other isolated trials changed only the indicated part of v2.

| Change from v2 | Practice | Large | Mixed | Decision |
|---|---:|---:|---:|---|
| Disable cyclic GC at entry, including import | −0.373 ± 0.486 | −0.855 ± 0.269 | −0.621 ± 0.110 | Keep for the single-batch process |
| Test pairwise incompatibility at every node | +0.498 ± 0.206 | +0.362 ± 0.359 | +0.643 ± 0.096 | Keep conditional checks |
| Raw pivot rows for an uncached last pair | +0.067 ± 0.237 | −0.395 ± 0.528 | +0.079 ± 0.103 | Keep lazy reduction |
| Resolve point attributes into tuples | +0.823 ± 0.149 | +0.690 ± 0.253 | +1.040 ± 0.144 | Keep indexed lists |
| Lower floor at spread ≥3 and incidence ≥9 | −0.093 ± 0.155 | +0.830 ± 0.239 | −0.781 ± 0.072 | Retest in combination |
| Intermediate spread ≥2 and incidence ≥7 | +2.048 ± 0.244 | +2.863 ± 0.568 | −0.808 ± 0.130 | Drop |
| Retry after a failed budget, `lab/hint.py` | −4.159 ± 0.362 | −0.324 ± 0.374 | −0.246 ± 0.085 | Keep selectively |
| Two levels, live groups break ties, `lab/bonus.py` | +0.175 ± 0.509 | −6.466 ± 0.305 | −1.039 ± 0.123 | Keep selectively |

Here incidence is the sum of row lengths divided by the point count. Spread includes empty rows. V2 lowered the floor when the maximum exceeded the initial floor by more than one and incidence was at least six. Raising only that incidence test to nine gave changes of −0.398, −0.429 and −0.213. Also requiring spread at least three gave −0.763, −0.748 and −0.103.

### Opening the search

`python3.13 tests/grid.py --rounds 50` compares the configurable `lab/frontier.py` with v2. Slack means budget times maximum row size minus point count. The three cutoffs are minimum incidence, slack and budget. The always policies still leave at least two choices for the search. Even the off variant pays for compiling the extra code and reading the options.

| Policy | Levels | Cutoffs | Practice | Large | Mixed |
|---|---:|---|---:|---:|---:|
| off | 0 | — | +0.250 | +0.515 | +0.459 |
| full2 | 2 | 0 / 0 / 2 | +1.825 | −2.261 | +0.055 |
| full3 | 3 | 0 / 0 / 2 | +0.267 | −3.491 | −1.073 |
| broad | 2 | 5 / 2 / 4 | +1.997 | −1.764 | −0.052 |
| medium | 2 | 7 / 4 / 5 | +1.001 | −2.864 | +0.024 |
| dense | 2 | 9 / 5 / 5 | +1.147 | −2.717 | −0.229 |
| tight | 2 | 11 / 8 / 6 | +0.235 | −3.157 | +0.030 |
| unique | 2 | 9 / 5 / 5 | +1.149 | −2.169 | −0.133 |
| third | 3 | 9 / 5 / 5 | +0.922 | −2.763 | −0.335 |
| third_unique | 3 | 9 / 5 / 5 | +1.038 | −2.783 | +0.140 |
| room | 2 | 0 / 5 / 5 | +1.450 | −2.978 | −0.022 |
| degree | 2 | 9 / 0 / 4 | +0.934 | −2.034 | −0.023 |

Removing equal states paid too little to justify a set. Three unconditional levels did well on mixed but lost on practice. An explicit two-level loop using numeric mask order to break ties changed times by +0.388, −3.864 and −0.422. Putting more live groups first within equal residual sizes improved the large result to −6.466. Those groups estimate how much extra coverage could still be available. The tie break is never a feasibility test.

The standalone retry experiment (44 rounds) records a two-row start whenever a new smallest rest occurs in its search, including intermediate choices. The trial with one more row can replay exactly that state. In the combined program the two checkpoints are cheaper. It scores viable starts and penultimate choices. No solution is assumed from that score. The replayed state can be skipped in the ordinary loop because its uncovered set, surviving groups and remaining depth have already been searched. See the [entry proof](README.md#why-it-is-exact).

### Combining the changes

Per-instance timings with `tests/detail.py` suggested retries on nearly uniform rows and sorted starts on dense systems with varying sizes. The first blend in `lab/blend.py` changed the three means by −3.61, −5.92 and −1.51. With the same opening strategy the v2 floor gave −3.90, −5.64 and −1.12 in another run. Switching to the spread-three, incidence-nine rule gave −3.98, −6.15 and −2.15. That resolved the tradeoff seen in isolation.

The latter combination slowed figure batches by 1.157 ± 0.188 and small batches by 0.394 ± 0.198. A breadth-first union search made figures worse by about 10.24. Instead the entry uses a short width-bounded recursive solver with a dictionary of failed budgets on small systems, and limits the two-row opening to at least 30 points. A 31-round tuning recheck on 34 regrouped batches gave the following changes.

| Generator | Change |
|---|---:|
| Chance | −0.925 ± 0.136 |
| Fixed count | −1.913 ± 0.116 |
| Figures | −0.199 ± 0.120 |
| Neighborhoods | −3.140 ± 0.178 |
| Hidden partition | −1.308 ± 0.204 |
| Sizes | −1.239 ± 0.296 |
| Small | +0.002 ± 0.074 |

The table below sums paired differences in per-instance median solve time across mix00–09 in ms. This diagnostic excludes I/O and file compilation. Each cell is a total for that maker across the ten batches. Negative differences indicate savings. The full-three policy helped especially on sizes and hidden covers, while the retry policy helped neighborhoods but lost time on chance. The large improvements on practice from retries and on large from the live-group tie break motivated the split.

| Opening | Sizes | Chance | Hidden covers | Neighborhoods | Count | Figures | Small |
|---|---:|---:|---:|---:|---:|---:|---:|
| dense | −1.38 | −2.55 | −1.12 | −2.27 | +0.33 | +0.23 | 0.00 |
| tight | −2.32 | +0.51 | −0.31 | −1.34 | +0.94 | +0.01 | +0.01 |
| full3 | −10.39 | −0.30 | −4.37 | −0.03 | +0.36 | +0.49 | +0.02 |
| Two levels with group ties | −4.46 | −3.88 | −2.39 | −2.30 | −0.21 | −0.05 | 0.00 |
| Retry | −2.76 | +1.53 | −2.15 | −2.86 | +0.04 | +0.08 | 0.00 |

### Following up on regressions

The first combined version with the small solver opened at depth four. On the original mix36–55 sample, solver-only time fell in every family. Short whole processes with just 31 figures or 24 small systems still lost 0.324 ± 0.302 and 0.296 ± 0.054 ms. On fresh 60-instance batches those two improved, but chance was inconsistent. The first five fresh chance batches cost an extra 0.183 ± 0.336 ms. Another twenty cost an extra 0.279 ± 0.118.

Grouping the 1,500 chance instances by average incidence and optimum revealed a loss on dense systems needing six rows that offset most of the benefit on those needing five. We tested opening at five, using a moving bit for private groups, sorting complements in place after numeric ordering, testing the first row's bounds separately, using reduced lists for final membership, tightening the local capacity before the next row, and skipping dominance at high pivots. Dropping dominance across all high pivots hurt sparse systems. The entry restricts this shortcut to prefixes of at least 24 bits and a maximum row size of at least 13. It keeps the depth-five threshold, moving bit and in-place second sort. All pruning still uses the original mathematical bounds.

The revised combination saved 0.288 ± 0.388 on practice, 0.252 ± 0.154 on large and 0.177 ± 0.101 on mixed against the previous combination over 40 rounds. On 16 new chance batches at seed 637411, the candidate saved 0.778 ± 0.124 ms against v2. The final entry has the same Python syntax tree as this candidate.

The earlier mix36–55 batches had now been measured, so a second independent set of twenty mixed batches was generated with seed 2585047 and unused in development. The final timings below distinguish these two samples.

### Final paired comparison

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

The paired change uses differences before rounding. Against v2 the savings were 10.6% on practice, 16.3% on large, 6.0% on mixed, 6.2% on the original reserve and 6.1% on the new unused batches. Both public intervals were below the local targets. The comparison with v1 used a separate sequence of runs, so its absolute times differ.

### Whole processes by generator

For a uniform batch size, the final program ran against v2 for 20 alternating rounds on all 77 single-maker batches generated during follow-up. Each contains 60 instances. The chance group includes the samples that led to the final adjustment. This is a regression test. The independent mixed confirmation set is the check against tuning bias.

| Maker | Batches | v2 | Entry | Change |
|---|---:|---:|---:|---:|
| Chance | 41 | 31.119 ± 0.193 | 30.734 ± 0.170 | −0.385 ± 0.063 |
| Figures | 8 | 13.892 ± 0.171 | 13.154 ± 0.158 | −0.737 ± 0.087 |
| Small | 8 | 2.207 ± 0.118 | 1.871 ± 0.123 | −0.336 ± 0.068 |
| Fixed count | 5 | 33.926 ± 0.381 | 32.891 ± 0.338 | −1.035 ± 0.181 |
| Neighborhoods | 5 | 55.813 ± 0.379 | 53.065 ± 0.430 | −2.749 ± 0.273 |
| Hidden covers | 5 | 23.028 ± 0.396 | 22.424 ± 0.347 | −0.604 ± 0.184 |
| Sizes | 5 | 44.238 ± 0.320 | 41.189 ± 0.358 | −3.050 ± 0.182 |

To reproduce the saved batches from an empty local work directory, generate all four samples before using the aggregate driver. The early rounds below prepare inputs and check them. The aggregate driver recomputes every oracle result.

```sh
python3.13 tests/family.py lab/v2.py main.py --rounds 2 --fresh 471097 --kinds figure small --batches 8
python3.13 tests/family.py lab/v2.py main.py --rounds 2 --fresh 917311 --kinds sizes chance count graph partition --batches 5
python3.13 tests/family.py lab/v2.py main.py --rounds 2 --fresh 359034 --kinds chance --batches 20
python3.13 tests/family.py lab/v2.py main.py --rounds 2 --fresh 637411 --kinds chance --batches 16
python3.13 tests/check_fresh.py verify lab/*.py main.py
python3.13 tests/check_fresh.py lab/v2.py main.py 20
python3.13 tests/compare.py lab/v2.py main.py --suite reserved-kinds --rounds 28
```

Regrouping mix36–55 gives 21 processes per round and two unusually short batches. In 28 rounds the final changes were −0.984 ± 0.176 for chance, −1.937 ± 0.190 for fixed count, −4.028 ± 0.344 for neighborhoods, −1.020 ± 0.159 for hidden covers and −3.700 ± 0.198 for sizes. The 31-figure batch changed by **+0.239 ± 0.286** and the 24-small batch by **+0.156 ± 0.316**. Both point estimates are slower. The intervals include zero, and the extra compilation time makes short processes a real risk. The 60-instance measurements do not establish that all possible batches or individual instances improve.

### Search work in the final entry

`tests/nodes.py` profiles calls with the original attempted budget and the remaining depth. On mix00–09 the 513 solvable instances gave the following counts. Proof is the last unsuccessful budget, found the successful one. Missing trials contribute zero. The two-slot column overlaps the others. The entry now counts calls to either `walk` or `cover`. Explicitly expanded opening loops are outside those calls, so the change includes work moved out of recursion. These counts cannot stand in for elapsed time.

| Program | Initial bound exact | All calls | Proof | Found | Earlier | Two slots |
|---|---:|---:|---:|---:|---:|---:|
| v2 | 39 | 373234 | 226648 | 134405 | 12181 | 144268 |
| main | 38 | 327003 | 215499 | 101609 | 9895 | 118091 |

| Maker | v2 calls | Entry calls | Entry proof | Entry found |
|---|---:|---:|---:|---:|
| Sizes | 136843 | 108052 | 71152 | 34500 |
| Fixed count | 103742 | 95468 | 70805 | 19184 |
| Neighborhoods | 65028 | 58749 | 36852 | 21897 |
| Chance | 39168 | 38232 | 31360 | 5027 |
| Hidden covers | 27968 | 25822 | 5222 | 20460 |
| Figures | 443 | 508 | 10 | 498 |
| Small | 42 | 172 | 98 | 43 |

The small solver trades more, cheaper calls for less setup. Successful trials used 32,796 fewer calls. The last refutation still costs about two thirds of recursive calls. Eight profiling passes over mixed and practice sampled 721 ticks for the new entry. Recursive search took 496 (69%), `solve` including setup and opening loops 152 (21%), parsing and other `main` work 43 (6%), and lazy reductions 28 (4%). The other two were in the driver. These are rough shares of in-process work. Local compilation of the script averaged 1.362 ms in 1,000 iterations compared with 0.938 for v2.

### Correctness and limits

All twelve lab files and the entry passed the four public batches (163 instances) and every generated batch. The independent checker reproduced the public answers. The original 3,362 generated instances comprise 3,117 mixed, 64 edge-batch, one singleton and 180 stress cases. The extra 1,116 confirmation cases and 4,620 single-maker cases bring the independent generated total to 9,098 for each retained program. `tests/check_grid.py` also checked all twelve opening configurations on the original 3,525 public and generated instances.

Each of the thirteen retained programs matched union DP on all 65,808 nonempty families of distinct subsets on one to four points, 200,000 seeded systems on five to nine points and 12,000 expanded systems. The duplicate generator (seed 372913) included 137,664 systems with exact repeats and 192,804 with a pair differing by one point. The categories overlap. The expanded generator (seed 585749) replaces each point with a nonempty block of identical copies and duplicates rows. A row selection covers the blocks exactly when the corresponding original rows cover all original points. Thus the small DP is an oracle for these 30–40 point inputs. At the optimum, 4,004 systems qualified for retries, 1,452 for ordering and 6,115 for ordinary search. Another 429 had a missing point. Both explicit ban cases passed.

In the final validation pass, wall time for the entry was 39.73 ms on practice, 42.68 ms on large, at most 56.85 ms across the 56 original mixed batches and at most 109.56 ms on the three stress batches. These are observed whole-process times. Exact set cover has exponential worst cases and these samples do not certify a time limit on unseen inputs. Local Python was 3.13.18. Hidden workloads, grader CPU times and placement remain unknown.

### Next experiments

1. Bucket two-row starts by residual count and sort ties lazily to avoid sorting the full list when the first bucket succeeds.
2. At the last failed depth, cache refuted residuals with three or four rows left only where several starts converge. Count saved calls and memory before adding a general failure table.
3. Share more code between the small and full searches to reduce compilation cost. Benchmark both 20–30 and 60-instance processes alongside the usual mixed runs.

## Revision 3 archive

No sibling experiment displaced v2. These are historical paired results on mix00–09. V2 averaged 35.808 ± 0.127 in the 54-round comparison. The group variant also tied on a separate 24-round sample of mix10–19, with a change of +0.054 ± 0.095. A prior 24-round v1 comparison measured 41.473 ± 0.659 for v1 and 35.925 ± 0.236 for v2. Machine load differs across runs.

| File under lab/ | Experiment | Rounds | Change vs v2 | Recursive calls | Calls at optimum − 1 | Calls at optimum |
|---|---|---:|---:|---:|---:|---:|
| v1.py | Earlier entry | 24 | +5.547 ± 0.474 | 377988 | 230240 | 136500 |
| v2.py | Baseline | — | — | 373234 | 226648 | 134405 |
| siblings.py | Ban surplus groups of earlier families | 54 | −0.002 ± 0.089 | 364841 | 220200 | 132871 |
| explicit.py | Exclude exhausted families and forbidden second rows | 6 | +6.421 ± 0.287 | 305979 | 182980 | 111781 |
| ordered.py | Most groups first on uneven sizes | 6 | +1.951 ± 0.198 | 364976 | 220191 | 133015 |
| pairs.py | One order per pair sharing the pivot | 6 | +2.988 ± 0.226 | 373234 | 226648 | 134405 |
| pivot.py | Fewest reduced choices among four initial candidates | 7 | +1.337 ± 0.098 | 373743 | 226473 | 135507 |

Of 8,393 calls saved by group bans, 6,351 were on fixed count and 2,041 on chance. For equal-size systems with one group per row, any choice kills all siblings' groups because they all contain the pivot. Explicit exclusion removed 67,255 calls overall but maintaining identities cost more than those calls. Pair symmetry changes work inside leaves. Trying four root pivots did little to change the tree.

### Why those variants are exact

Assign each row through the pivot to one representative covering a superset of its projection. Combine equal rows into the family too. A family remains usable when any member is available, even if the representative itself was excluded. Consider a completion using only available rows. Take its earliest represented family and replace a member by that family's representative. The remaining required points can only shrink. No row in the remainder belongs to an earlier family, so excluding earlier families preserves a completion of the child. The representative is always an original input row. This one-way implication is enough for finding a cover whenever a completion avoiding the bans exists.

Thus bounds may count just the groups of available rows. Equal projections permit the same transition but require combining every identity and group when excluding the family. A single-group sibling loses its group on any pivot choice. The explicit tests in `tests/ban_cases.py` check a banned representative with both a strictly dominated available row and an equal available projection. They also check failure once the entire family is excluded.

A point incompatible with the pivot precludes a pair of two pivot rows. Otherwise the second-row candidates start with rows outside the pivot and add each representative after its first-row trial. Intersecting residual incidences then tests two pivot rows in one order. After dominance, two identical projections would need just one row and an earlier budget would already have succeeded.

The root experiment considers rows in descending size. A later row cannot strictly dominate a retained one. It can stop counting once tied with the current best. Exchanging the selected point with the highest bit just renumbers points.
