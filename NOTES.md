# Revision 5 experiments

## Scope and protocol

The baseline is the unchanged submitted revision 4 file in `lab/v4.py`. The titles “Largest Weights First”, “Dual-Weighted Bit Blocks”, “Weights as Bit Blocks” and “Exact minimum set cover: learned root order, direct last three picks” were supplied in the task. They suggested hypotheses B, C and D below. We did not inspect the board or any entry. The sparse two-pass raising rule and retrying failed starts with three more rows came from the supplied description of our sister program.

Use Python 3.13.18 with `-P -s` for entries, a single pinned CPU and alternating old / null / new and new / null / old order. The drivers count child user and system CPU via `os.wait4` and check output bytes. Each comparison omits one warmup round. Intervals are approximate 95% intervals on the mean of round averages. The null cancels from the paired difference. Load varied substantially with the concurrent build. A 52-round self-comparison of v4 gave changes of +0.296 ± 0.767, −0.836 ± 0.806 and +0.061 ± 0.252 ms. Treat small differences cautiously.

All changes are candidate minus baseline, in milliseconds **per batch**. Negative is faster. Practice and large have 61 and 60 instances. Mixed in the whole-process tables averages mix00–09. Each row has its own contemporaneous baseline. The solver-only screening driver `tests/quick5.py` alternates solver bodies with cyclic collection disabled symmetrically and excludes I/O and compilation. Its narrower comparisons guide experiments, while final comparisons include the full process.

## A. Sparse weights and retrying near covers

| Variant against v4, 100 rounds | Practice | Large | Mixed |
|---|---:|---:|---:|
| Sparse weights without groups, `lab/raise.py` | −0.315 ± 0.495 | +1.165 ± 0.507 | +1.699 ± 0.254 |
| Same with more incompatible-point tests | −3.284 ± 2.239 | −1.663 ± 2.985 | +0.659 ± 0.812 |
| Up to 16 three-row retries, `lab/retry.py` | +0.060 ± 0.979 | −2.730 ± 0.761 | −0.891 ± 0.293 |
| First and third together | −1.617 ± 1.634 | −2.118 ± 1.497 | +1.287 ± 0.374 |

The sparse policy required incidence at most six per point, at most 1.5 rows per point, spread at least three and initial slack at least three. Starting with ones, it raised points in reverse v4 rank order twice under a cap one above maximum size, stopping at 90 bits. It required total weight at least (initial budget − 1) times the cap. The diagnostic results below explain why replacing group bounds proved expensive. Retrying worked best in combination with sorting the two-row starts.

## B. Largest weights first

`tests/weight_order.py 78` controls three independent switches in `lab/weighted.py`. The common weighted path uses the sparse gate above and sorts rows by projected weight. P selects the highest-weight pivot, with rarity breaking ties. B stops at the first projected gain below the required gain. The projected weight bounds actual gain from above. R tries all possible first rows in descending weight, dropping earlier original rows in later subtrees and disabling dominance there. Every cover has a first row in this order. The suffix sum bounds the remaining available capacity. Dropping representatives without restoring the dominated rows could otherwise lose a solution.

| P B R | Practice | Large | Mixed |
|---|---:|---:|---:|
| 0 0 0 | +3.962 | +2.419 | +3.750 ± 0.454 |
| 1 0 0 | +2.848 | +1.935 | +5.232 ± 0.436 |
| 0 1 0 | +4.670 | +1.274 | +3.370 ± 0.834 |
| 0 0 1 | +5.638 | +6.352 | +10.443 ± 0.325 |
| 1 1 0 | +1.118 | +2.758 | +4.481 ± 0.840 |
| 1 1 1 | +3.712 | +4.198 | +12.433 ± 0.380 |

The root scan expanded too many starts. Early exit alone did little. All configurations lost to v4. The final program uses weight to order projected choices and retains the rare-point pivot.

### Bound quality at fixed order

`python3.13 tests/bounds5.py 0 10` generates a per-case CSV. Each cell gives calls at **optimum minus one / optimum**. A skipped budget contributes zero. The comparison uses the same rarity order, projected choices, greedy incompatible-point test and direct last pair in all columns. All have the sorted size bound. Each additional bound is tested separately. The group column has v4's floor. Here cheap raising and the LP are applied to every solvable case, without the sparse gate. These figures isolate bounds and differ from the actual programs' call counts.

| Maker | Cases | Size | Groups | Raise | Exact dual |
|---|---:|---:|---:|---:|---:|
| Sizes | 157 | 164068 / 122575 | 69008 / 48592 | 154488 / 121615 | 53481 / 77404 |
| Chance | 70 | 47836 / 7830 | 31494 / 7142 | 37005 / 7518 | 11386 / 4221 |
| Hidden covers | 66 | 24496 / 69103 | 5267 / 22162 | 22845 / 66900 | 3167 / 31953 |
| Neighborhoods | 86 | 143766 / 77760 | 37183 / 27392 | 143749 / 77751 | 143463 / 77353 |
| Fixed count | 111 | 168914 / 46737 | 70744 / 26607 | 95287 / 35374 | 27951 / 18994 |
| Figures | 12 | 84 / 818 | 17 / 426 | 84 / 818 | 84 / 785 |
| Small | 11 | 8 / 30 | 8 / 30 | 6 / 30 | 0 / 30 |
| Total | 513 | 549172 / 324853 | 213721 / 132351 | 453464 / 310006 | 239532 / 210740 |

`tests/dual.py` uses integer dictionary simplex with a common denominator. It verifies nonnegative feasible point weights and fractional row prices with identical objective for every solution. This proves LP optimality. The offline search keeps a separate bit for every point and sums weights with byte tables, so zero prices never erase a point. The six-round multiplicative alternative reduces weights on points in highly loaded rows and rescales the best iterate to small integers. Its rounded totals are approximate.

| Bound | First budget exact / 513 | All calls | Mean weight sum / peak row | Setup CPU across sample |
|---|---:|---:|---:|---:|
| Size | 39 | 900984 | 5.679 | shared |
| Groups | 39 | 356376 | 5.679 | shared |
| Two raises | 45 | 773295 | 6.288 | 24 ms |
| Multiplicative, target 60 | 44 | 807954 | 6.208 | 139 ms |
| Multiplicative, target 120 | 47 | 750976 | 6.388 | 137 ms |
| Multiplicative, target 240 | 47 | 731403 | 6.448 | 136 ms |
| Exact LP | 216 | 450338 | 7.237 | 22144 ms |

The exact LP is strong at the root, particularly for unequal rows, but its static prices often remain poor after overlap, especially for neighborhoods. The setup times are diagnostic costs of constructing weight vectors, excluding the common tables. The LP stays offline.

## C. Ranking starts

These commands regenerate the ranking experiment. The training and validation generators use the local reference-work cutoff. They keep solvable instances with at least 30 points and optimum at least four. No public cases are training records.

```sh
python3.13 tests/learn.py collect 690017 6000
python3.13 tests/learn.py collect 690019 1800
python3.13 tests/learn.py fit 690017 690019
python3.13 tests/validate5.py 690019 lab/v4.py lab/learned.py main.py
```

The independent checker gives the optimum. A separate completion search labels first and second choices at that budget. The fit regresses the score difference between successful and unsuccessful choices toward −1, with each instance contributing equal total pair weight. Features in order are remaining count, remaining raised weight, live groups, remaining points in the rarer half and total size of selected rows. Coefficients are rescaled to peak absolute value 48 and rounded. Positive scores rank later.

| Level | Full fitted vector | Validation first hits, baseline → fitted | Earlier failures, baseline → fitted |
|---|---|---:|---:|
| First | 10, 48, −17, 28, −10 | 1532 → 1557 | 452 → 399 |
| Second | 48, 21, −12, 18, 28 | 1337 → 1379 | 1539 → 1273 |

The validation baseline sorts admissible starts by count then live groups. The second-level count, live and rare fit was (48, −12, 31) overall and (48, −10, 31) on dense variable rows. On the dense validation subset the latter reduced failures from 212 to 165. The two-feature fit was (48, −14) overall and (48, −11) on dense systems. We tested the nearby ratio 4 to −1 on the weighted residual and live groups. This ratio is a hand-rounded approximation selected by mixed timings. The ten-order screen below includes alternatives. Learned scores never prune.

| Variant vs v4 | Practice | Large | Mixed | Feasible calls on validation |
|---|---:|---:|---:|---:|
| v4 | — | — | — | 346636 |
| Dense three-feature order, `lab/learned.py` | +1.929 | +2.856 | +0.151 ± 0.685 | 339770 |
| Sort each level separately | +4.179 | +8.048 | +0.883 ± 0.681 | 339924 |
| Joint list, three features | +1.344 | +0.387 | −0.480 ± 0.740 | 287107 |
| Probe predicted budget before proving smaller budgets | +1.246 | +4.719 | +0.659 ± 1.151 | — |

The first row of experiments ran 110 rounds, the other three 95. The budget probe used training gap histograms. Among 1,146 uneven low-density training cases none met the initial bound. In the next two density bands just 5/1696 and 2/390 did. The trial probed two budgets higher in the first band and one higher in the others. A failure refutes all smaller budgets by monotonicity. After success it explicitly tested smaller budgets and handled early completion. Extra work on successful probes outweighed the cheap initial failures.

## D. Direct last three

All three 95-round variants first test the greedy packing and flatten the pair loop after each admissible third-last row. Pair rejection uses three mutually incompatible points. If two points cannot share a row, every successful pair has one row through each. Choosing the shorter list is safe with full masks for the lower-ranked point. For the incidence lookup a bit survives exactly when that original row contains every residual point.

| Change vs v4 | Practice | Large | Mixed |
|---|---:|---:|---:|
| Inline scan, `lab/triple.py` | −0.324 | +0.524 | +0.783 ± 0.678 |
| Shorter of incompatible lists | +0.954 | −0.659 | +2.221 ± 0.826 |
| Final row by incidence intersection | +1.015 | +1.412 | +2.286 ± 0.759 |

The extra setup and per-choice operations consumed the saved calls. The entry retains a direct pair and calls it from the three-row search.

## Further bounds and combinations

Of 326,771 calls to v4's main recursive search over ten mixed batches, 57,849 hit equality in the group bound with live groups present. Those rows are forced. Only 27,734 calls repeated a prior (budget, residual) pair. The following whole-process changes use 80 rounds against v4.

| Experiment | Practice | Large | Mixed |
|---|---:|---:|---:|
| Force at equality, `lab/force.py` | +1.290 | −0.602 | −0.881 ± 1.249 |
| Inline the forced loop | +1.493 | +1.819 | −0.860 ± 1.205 |
| Cache all internal residuals | +2.065 | +2.388 | +2.601 ± 0.647 |
| Cache children with live groups | +3.493 | +3.919 | +3.292 ± 0.618 |
| Force plus three-row retries | −0.148 | −4.181 | −1.109 ± 0.758 |

The last combination took 262,889 walk calls compared with 327,003 total walk and small-cover calls for v4. Reintroducing weights **inside** the group bound changed the result from A. Each weight unit is a bit and each group contains at least one such unit. For an owner row, removing a point of weight w kills at most w of its groups. This retains the overlap information lost by using just the maximum weight.

Solver-only screens against the combined search gave the following mixed changes. Two passes with cap equal to maximum length saved 1.403 ms. Increasing the cap by one saved 1.958 ± 0.356, mostly fixed-count cases. Using the last row of the initial size budget as cap cost 0.978. Rising caps in three passes saved 0.932 and 1.117 in two schedules. Incidence thresholds 6, 8, 9, 10 and 14 gave changes of +0.220, −0.620, −0.771, −0.540 and −1.105 against the first cap-plus-one prototype after simplifying the group construction. Nine had a better practice result than ten or fourteen. Unlike the sparse isolation trial, the combined variant allows all row counts and has no 90-bit truncation. Two passes limit the length to three times the universe size.

| Whole process vs v4, 92 rounds | Practice | Large | Mixed |
|---|---:|---:|---:|
| Weighted groups, force, old prefix hint and retries | +1.071 | −5.295 | −3.213 ± 0.175 |
| Remove old hint | +0.400 | −5.702 | −3.832 ± 0.420 |
| Save one start per first row | −0.784 | +0.581 | −3.961 ± 0.181 |
| Save one start globally | +0.714 | +3.602 | −2.498 ± 0.157 |
| Joint learned order and retries | −2.944 | −3.360 | −4.965 ± 0.113 |

Further solver-only tests compared ten start scores over 24 mixed batches. Against the three-feature fit, using four times remaining weight minus live groups saved 1.632, 2.224 and 0.376 ± 0.154. Including twice the rare-half count also saved 0.371 on mixed, but saved less on both public batches. Nine pivot scores and eight neighbor-based adjustments gave no convincing reason to replace the v4 score. Plain degree alone cost 9.87 on mixed. Seven floor alternatives failed to win. Lowering the floor indiscriminately cost 14.94, especially on neighborhoods.

A one-unit slack experiment branched on including a live owner or discarding a group and forcing all the others. It saved 0.258 ± 0.170 in the mixed body screen. A bitset exact-cover shortcut on completely full budgets saved 0.703 on large and 0.001 on mixed. Their extra compilation costs and inconsistent public results argued against adding either path.

Finally we combined point and group marks during construction, simplified candidate sorting, removed the separate tagged-list cache and restricted packing to the last three slots. This package against the previous two-feature prototype saved 1.072 ± 0.525 on practice, 1.231 ± 0.523 on large and 0.786 ± 0.144 on mixed in 82 paired process rounds.

## Final selection and limits

Keeping group marks above the weighted point blocks throughout setup cut compilation. A separate two-group update alternates weight-one points and sets both bits for heavier ones. Extending raising to large spreads even in dense cases saved another 0.829 ± 0.415 on practice, 1.396 ± 0.850 on large and 1.003 ± 0.160 on mixed in 110 paired rounds against the compact restricted version. The final gate uses maximum row length at least six and either spread at least five, or spread at least three with mean incidence at most nine. The floor is one below the last weighted size needed by the initial budget, lowered once more at weighted maximum at least six and a gap of at least three to the smallest unweighted row. It stays positive.

After 150 minutes, four new approaches failed to improve mixed performance against the selected version. Each comparison ran 96 paired rounds. The final entry was kept unchanged for an independent evaluation.

| Additional approach | Practice | Large | Mixed |
|---|---:|---:|---:|
| Bucket scores and sort only ties reached | +0.500 | −0.019 | +0.203 ± 0.150 |
| Check last-row masks in parallel integer lanes | +0.743 | −0.743 | +0.369 ± 0.144 |
| Maximum projected gain through the pivot plus ordinary capacity | +1.300 | +1.327 | +1.511 ± 0.149 |
| Save a one-slot residual and retry with two rows | +1.412 | +0.530 | +0.414 ± 0.297 |

The [entry measurements](README.md#cpu-measurements) include absolute times and paired changes. The initial mixed run and the old reserve used 110 rounds. The final data from seed 412759853 used the same sampling protocol and a fresh output folder. It was generated after all algorithm choices and timed for 48 rounds.

### Per-generator check

All 77 saved homogeneous batches have 60 instances. Each program ran 36 times after warmup. The changes include compilation and I/O. These are regression samples from the prior revision, also used to investigate small and figure regressions. They are separate from the final mixed confirmation set.

| Maker | Batches | v4 | Entry | Paired change |
|---|---:|---:|---:|---:|
| Sizes | 5 | 43.759 ± 0.643 | 37.278 ± 0.803 | −6.481 ± 0.374 |
| Chance | 41 | 32.212 ± 0.137 | 27.017 ± 0.108 | −5.195 ± 0.134 |
| Hidden covers | 5 | 23.210 ± 0.193 | 20.890 ± 0.238 | −2.320 ± 0.263 |
| Neighborhoods | 5 | 55.367 ± 0.587 | 45.093 ± 0.724 | −10.274 ± 0.462 |
| Fixed count | 5 | 34.451 ± 0.334 | 25.243 ± 0.254 | −9.209 ± 0.320 |
| Figures | 8 | 13.598 ± 0.180 | 13.689 ± 0.271 | +0.091 ± 0.250 |
| Small | 8 | 1.964 ± 0.112 | 2.297 ± 0.091 | +0.333 ± 0.118 |

The no-regression goal was missed on small batches. Fixed script costs are a large fraction of these very short processes. Changes to the small solver alone could not pay for the larger main program. Keeping the small failure cache protects against repeated subtrees. The figure difference is inconclusive. The other five families improved.

### Recursion in the actual entries

Each call to `walk` or the small search `cover` counts once. The explicit two-level opening and the forced-owner loop do work outside that count. A saved three-row probe is charged to the new budget. The numbers are complementary to CPU measurements. Proof and feasible are only the final two budgets. Earlier budgets make up the difference.

| Maker | v4 all | Entry all | Entry proof | Entry feasible |
|---|---:|---:|---:|---:|
| Sizes | 108052 | 74134 | 51286 | 21620 |
| Chance | 38232 | 22169 | 20068 | 1665 |
| Hidden covers | 25822 | 19009 | 3313 | 15589 |
| Neighborhoods | 58749 | 38181 | 27695 | 10486 |
| Fixed count | 95468 | 38084 | 30108 | 6550 |
| Figures | 508 | 485 | 14 | 471 |
| Small | 172 | 172 | 98 | 43 |
| Total | 327003 | 192234 | 132582 | 56424 |

On the 1,800 ranking validation instances, all calls fell from 959,063 to 558,850. Last-failure calls went from 582,368 to 366,996 and feasible calls from 346,636 to 178,919. This includes all changes, while the earlier C table isolates the ranking prototypes.

Fourteen passes of `tests/profile_entry.py main.py 14` yielded 1,107 samples. The recursive walk took 581, setup and opening loops in solve 344, the main routine including parsing and output 80, lazy dominance 54, forcing 44, the small solver one and the driver three. A separate 1,000-compile test averaged 1.653 ms per script. The compiler cost is outside the samples and included in the process comparisons.

### Reproduction of additional checks

Run the README commands and the three training commands above. Then run the following from a clean work directory with those data present. The four family generation commands use two timing rounds just to populate their data. The aggregate comparison uses the saved inputs and recomputes the oracle.

```sh
python3.13 tests/confirm.py prepare
python3.13 tests/family.py lab/v4.py main.py --rounds 2 --fresh 471097 --kinds figure small --batches 8
python3.13 tests/family.py lab/v4.py main.py --rounds 2 --fresh 917311 --kinds sizes chance count graph partition --batches 5
python3.13 tests/family.py lab/v4.py main.py --rounds 2 --fresh 359034 --kinds chance --batches 20
python3.13 tests/family.py lab/v4.py main.py --rounds 2 --fresh 637411 --kinds chance --batches 16
python3.13 tests/check_fresh.py lab/v4.py main.py 36
python3.13 tests/suites5.py lab/*.py main.py
python3.13 tests/bounds5.py 0 10
python3.13 tests/weight_order.py 78
```

Every retained program matched all 163 public answers, 3,362 original generated instances, 1,116 previous confirmation cases, 4,620 single-maker instances, 6,000 training instances, 1,800 validation instances and 1,819 never-tuned cases. These 18,880 checks per program complement the union DP tests. Each program passed 65,808 exhaustive families through four points, 200,000 systems with repeated and near-duplicate rows, and 12,000 expanded systems. That is 296,688 checks per program, with no mismatches. The expansion duplicates each point into a nonempty block, replacing it by the whole block in every containing row. Duplicate rows and duplicate points preserve the optimum in both directions. The expansion script's category labels describe the older v4 opening policy.

The final process validation measured wall times of 34.26 ms on practice, 35.87 ms on large, up to 48.50 ms on the 56 original mixed batches and 89.45 ms on the three stress batches. The paired timing campaign included slower wall runs under load. Neither the local proxy nor sampling can establish a worst-case wall guarantee. The kit describes Python 3.13.17 and our local runtime was 3.13.18. No official grading, hidden tests, board timing or qualification were verified.

## Retained baselines and older experiments

The archive contains v1, v2 and v4 because their paired measurements anchor the comparison. The historical v2 search reached 373,234 walk calls on mix00–09. The explicit sibling experiment cut this to 305,979 but cost 6.421 ± 0.287 ms more per mixed batch. The configurable frontier experiment was the source of the two-level opening in v4. Both remain to support the earlier dedicated tests.

* In `lab/explicit.py` each dominated or equal projection belongs to a retained representative's family. For a solution avoiding prior bans, take the earliest represented family at the pivot. Replacing its member by the representative can only shrink the residual, and all earlier families may be excluded in this branch. A banned representative still stands for an available member. This proves the one-way completeness implication. All selected representatives are real input rows. Both dedicated ban checks passed.
* In `lab/frontier.py` expanding one more level merely enumerates the same choices before recursion. Equal states at equal depth have the same completions. Either keeping duplicates or removing them is safe.
* In `lab/learned.py` ranking only permutes valid choices. `lab/retry.py` and `lab/force.py` independently implement the three-slot replay and equality deduction proved in the README. `lab/raise.py` uses positive integer blocks and only the sorted weight bound on its weighted path. Sections B and D give the arguments for `lab/weighted.py` and `lab/triple.py`.

## Next three experiments

1. Learn from measured subtree costs as well as optimal-cover labels. A single expensive failed start can outweigh many cheap failures.
2. Use a small collection of pairwise conflicting live owners to strengthen the remaining group bound before equality, especially on equal-size neighborhoods.
3. Share more setup between the small and large searches. Track compilation time and end-to-end CPU on short batches as explicit acceptance criteria.

