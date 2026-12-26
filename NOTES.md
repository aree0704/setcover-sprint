# Revision 6 experiments

## Origin and protocol

The entrant supplied descriptions in words of the weight ceiling, packed gain counters, conditional sorting, selective dominance and forced-row replay from their own entry in a similar contest. All implementations and timings here are local. Earlier hypotheses came from the supplied public titles “Largest Weights First”, “Dual-Weighted Bit Blocks”, “Weights as Bit Blocks” and “Exact minimum set cover: learned root order, direct last three picks”. No board or other entrant's code was consulted.

The baseline is the unmodified version 5 entry saved in `lab/v5.py`. Before edits it matched the entry byte for byte. All process comparisons alternated old/null/new and new/null/old on a single CPU with Python 3.13.18, `-P -s`, one warmup round and output verification on every trial. The parent measures user plus system time via `wait4`. We report means and approximate 95% intervals from round averages. The control cancels from the paired difference. Changes in these tables are **new minus old in ms per batch**. Each row uses its own contemporary baseline. Do not add the savings from different rows.

The 74-round v5 self-comparison measured +0.025 ± 0.209 on practice, +0.099 ± 0.368 on large and +0.123 ± 0.117 on mixed. Machine load varied markedly, including a one-minute load of 7.77. Results on different days or at different loads can move together. For preliminary screens `tests/quick5.py` measures CPU around each solver body, alternates programs, disables cyclic GC for both and checks all answers. It excludes parsing, file access and compilation. Those screens are marked separately below.

## Isolated experiments

| Change from v5 | Rounds | Practice | Large | Mixed, 10 batches |
|---|---:|---:|---:|---:|
| A. Raise up to width plus two below density nine | 102 | −0.421 ± 0.303 | +0.328 ± 0.224 | −0.183 ± 0.095 |
| B. Dense packed gains, `lab/packed.py` | 88 | +3.309 ± 0.430 | +3.793 ± 0.330 | +3.599 ± 0.099 |
| C. Keep traversal order when slack is small | 102 | +2.794 ± 0.382 | +0.435 ± 0.265 | +0.243 ± 0.110 |
| D. Skip dominance on regular high pivots and very wide rows | 102 | +0.042 ± 0.208 | +0.243 ± 0.270 | −0.270 ± 0.129 |
| E. Remember near misses during forced selection | 102 | −0.041 ± 0.273 | −1.180 ± 0.258 | −0.379 ± 0.086 |
| A + D + E | 88 | −0.346 ± 0.337 | −0.838 ± 0.326 | −0.903 ± 0.097 |
| Lazy projection for every table, `lab/lazy.py` | 88 | −0.287 ± 0.403 | −0.169 ± 0.369 | −0.115 ± 0.119 |
| Traversal after 48 recursive calls, `lab/switch.py` | 88 | +2.592 ± 0.357 | +1.923 ± 0.293 | +1.572 ± 0.108 |
| New subtree-time ranking | 95 | +0.328 ± 0.278 | +1.064 ± 0.376 | +0.480 ± 0.154 |
| Fitted method selection, `lab/dispatch.py` | 95 | −0.030 ± 0.334 | −0.406 ± 0.318 | −0.741 ± 0.123 |

A required at least 25 points, width at least six and spread at least three. The two passes keep the original group bound, including both group marks on heavy points when a row owns two groups. C used slack below six on equal widths or below nine for spread one or two, retaining the same two-level expansion. D skipped reduction at pivot positions at least 16 for equal widths or for any position at weighted width 13 or more. E saved a state entering a forced pair or reaching one after a forced pick, including before a bound rejection. In the final search we save after the pick. This needs only one extra check and preserves the important new states.

### Dense gain fields

B applied at mean incidence at least nine, spread at least three and initial size budget at least three. Each of up to 64 fields holds an exact row gain below 64 and a guard at 64. Adding 64 − k in each field sets the guard precisely for gains at least k. The sum never reaches 128. Subtracting the sum of incidence vectors of newly covered points cannot borrow from another field. The cache is indexed by that point set.

For r remaining points and d slots, a solution contains some row of gain at least h = ceil(r/d). The solver branches on the shorter of this list and the available pivot list. Any cover contains a first member in that order, so earlier members may be removed in each subsequent branch. Even allowing every available row to contribute its excess above h − 1, the capacity is at most d(h − 1) plus the sum of threshold counts for k at least h. Stop counting once the upper bound reaches r or no higher gain exists. The final pair may freely reuse the original row lists. This only relaxes the sibling restriction, and a returned pair is an actual completion.

Across 94 eligible systems from the ten mixed batches, the v5 body took 49.14 ms with 32,513 calls. B took 76.28 ms and 34,698 calls. A second implementation ordered rows by actual residual and inlined the pair at depth three. It took 67.38 ms and 14,872 calls. Inlining alone moves work outside the count. Both variants paid for maintaining counters on many easy systems. The first also expanded too many losing choices. The second lost 112.2 ms on the dense training group and 32.3 ms on validation. We dropped the separate search.

### Where ordering matters

On ten mixed batches the slowest 55 of 555 systems used 32.9% of v5 solver time. Of those, 25 had equal row widths, 11 were dense with unequal widths, eight medium, seven nearly uniform and four sparse. All six worst systems had 38–40 points, 59–64 rows and optima between seven and eleven. The first two dense examples alone took 4,540 and 3,317 calls. The slowest six accounted for 25.6% of practice and 35.5% of large. One slow large system had only 215 recursive calls, but 64 rows of size 11. The opening, setup and inner scans matter too.

The second order tried after 48 calls switched only at a completed start, keeping all untried states. On 20 mixed batches, reordering remaining starts by count then groups at 48 calls cost +0.768 ± 2.640 ms in a noisy body screen. Switching to a rare-point score after 96 cost +0.790 ± 0.752. A fixed count-only primary score on uniform instances cost +0.405 ± 0.217. The extra counters and list work were unhelpful. No restart or cutoff is used for pruning.

## Learning from actual costs

The separate training and validation seeds were 690017 and 690019. They give 6,000 and 1,800 solvable systems of at least 30 points with optimum at least four. The reference-work cutoff matches the local mixed generator. No public input or new final seed was used for fitting.

`lab/subtrees.py` completes each entire start, even after an earlier success. It still returns the first budget with a success. `tests/fit6.py` measures seven runs and uses the median CPU per start, including the successful one. For a proposed order it charges every failure before the first success and that success itself. All-failed budgets contribute constant cost and budgets solved during replay need no opening. This estimates reordered work with the original traversal's cache effects. Whole-process experiments test the resulting scores again.

The integer grid included traversal and the old order. Features were remaining weight, live groups, upper-half weight, pivot position, incompatible weight at that pivot and number of projected pivot choices. We first fitted the first three features, then tried adding each of the last three separately to leading scores. Ties prefer more groups then smaller residual masks. The v5 coefficients start with (4, −1), followed by zeros.

| Structure | Training starts lists / validation lists with a hit | Fixed failures ms, train / validation | Old → best three-feature CPU, train | Validation | Chosen first three coefficients |
|---|---:|---:|---:|---:|---|
| Regular | 839 / 267 | 352.47 / 104.60 | 213.82 → 202.70 | 66.07 → 64.52 | 4, 0, 0 |
| Nearly uniform | 753 / 229 | 67.76 / 30.16 | 102.53 → 97.89 | 30.11 → 29.62 | 4, −2, 1 |
| Sparse | 537 / 168 | 171.15 / 54.00 | 39.41 → 37.95 | 11.27 → 11.65 | 4, −1, −1 |
| Medium | 281 / 99 | 204.05 / 62.33 | 34.59 → 33.13 | 9.92 → 11.20 | 4, −1, −1 |
| Dense | 375 / 108 | 238.49 / 67.15 | 33.37 → 33.37 | 12.24 → 12.24 | 4, −1, 0 |

The process trial used the first two fitted scores and retained v5 elsewhere. The savings did not survive the added arithmetic, changed replay and new cache order. The final score remains the v5 approximation to the earlier success-label ranking.

### Selecting a method

`tests/select6.py` compares each candidate to v5 on identical generated instances, alternates the order and uses the median of five timed solver calls after warmup for each side. For each category the model selects the candidate with the lowest ratio of aggregated training times, including setup. The five bins require only the width range and total incidence. The outputs below are actual validation times relative to a freshly measured v5. The model makes no prediction about the optimum.

| Structure | Train n | Choice | Train ratio | Validation n | Validation ratio |
|---|---:|---|---:|---:|---:|
| Equal widths | 1724 | D and E | 0.9323 | 524 | 0.9346 |
| Spread 1–2 | 1044 | E | 0.9518 | 323 | 0.9653 |
| Spread ≥3, incidence <6 | 1146 | E | 0.9935 | 349 | 0.9975 |
| Spread ≥3, incidence 6 to below 9 | 1027 | Raise to width + 2 | 0.9651 | 309 | 0.9763 |
| Spread ≥3, incidence ≥9 | 1059 | Raise to width + 2 | 0.9810 | 295 | 0.9488 |

The regular winner also enabled A, which never applies there. The distinct rules were measured together in the dispatch prototype. Among the alternatives, unit weights cost 496.7 ms on sparse training cases and 161.3 ms in validation. A by itself increased sparse time by 3.1 ms in each sample but saved 14.2 and 2.8 ms on medium cases. The wider ceiling including dense cases saved 10.2 and 7.9 ms there. These results motivated one density threshold at six. In the combined entry we also save residuals during forced chains for all structures, avoiding a separate condition.

## Combining and simplifying

| Process experiment against v5 | Rounds | Practice | Large | Mixed |
|---|---:|---:|---:|---:|
| Raw pair lists and lazy projection | 90 | −0.759 ± 0.294 | −1.014 ± 0.209 | −1.234 ± 0.114 |
| Cache the two masks together for each projected choice | 90 | −1.034 ± 0.254 | −1.989 ± 0.298 | −1.909 ± 0.109 |
| Special equal-width setup | 116 | −1.142 ± 0.281 | −1.584 ± 0.399 | −1.881 ± 0.099 |
| Simpler setup and raw regular high pivots | 99 | −1.566 ± 0.309 | −1.759 ± 0.366 | −2.258 ± 0.095 |
| Share raw transitions, retain first dominating row in traversal | 90 | −1.752 ± 0.715 | −2.185 ± 0.868 | −3.003 ± 0.288 |

In solver-only screens, skipping all dominance cost 1.33 ms per mixed batch in the fixed-count contribution alone. Collapsing the two raising passes into a single raise of up to two cost 0.736 ± 0.184 ms overall against v5, despite including other improvements. A one-unit group-slack split saved only 0.318 ± 0.286 ms against v5, less than the other combined searches. A separate exact-cover search on initially tight budgets added 0.228 ± 0.159 ms against the equal-width setup. Checking for tightness throughout added 0.507 ± 0.120. These shortcuts missed useful saved residuals.

The special equal-width setup raised measured compilation by 0.145 ± 0.011 ms and the net time of short small-maker batches by 0.160 ± 0.070. The simplified transition representation avoids separate full-row and projected lookup dictionaries on the hot path. A 24-batch body comparison with this change gave −2.951 ± 0.363 ms against v5. Applying the raw path to nearly equal and very wide rows as well gave −2.942 ± 0.124. The original 13-point-and-under path retained the failed-budget cache throughout.

Three additional changes on 26 mixed batches did not improve the selected combination. Opening two levels on all weighted universes of at least 30 units cost +0.084 ± 0.282 ms. Skipping projection for lists of at most two cost +0.058 ± 0.094. Starting to raise at width five cost +0.030 ± 0.055. A third unit of ceiling on dense inputs gave −0.120 ± 0.128 on mixed but +4.392 ± 0.379 on practice. Removing the four-point incompatibility check when three slots remain saved 0.462 ± 0.128 on mixed. We kept that change. It can increase recursive call counts while lowering total cost.

## Final search and correctness checks

| Maker | v5 calls | v6 calls | Last failure v5 → v6 | Success v5 → v6 |
|---|---:|---:|---:|---:|
| Sizes | 74134 | 72162 | 51286 → 50183 | 21620 → 21034 |
| Chance | 22169 | 24432 | 20068 → 21979 | 1665 → 1969 |
| Hidden covers | 19009 | 16381 | 3313 → 3457 | 15589 → 12811 |
| Neighborhoods | 38181 | 35583 | 27695 → 28243 | 10486 → 7340 |
| Fixed count | 38084 | 40874 | 30108 → 32503 | 6550 → 6987 |
| Figures | 485 | 496 | 14 → 14 | 471 → 482 |
| Small | 172 | 172 | 98 → 98 | 43 → 43 |
| Total | 192234 | 190100 | 132582 → 136477 | 56424 → 50666 |

Calls count entries to the main recursion and the small search on mix00–09. The opening and forced loop are outside the count. The last pair is one call. Earlier budgets account for the balance. Across 513 solvable instances, both versions hit the first budget 38 times. V6 spent 1.1% fewer calls overall and 10.2% fewer at the successful budget. It used 2.9% more at the final failed budget. Less work per call and simpler setup account for much of the CPU gain.

In a 16-pass profile, 1,144 samples split into 583 in the recursive walk, 346 in setup and opening inside solve, 120 in main including parsing and output, 66 in forced chains, 22 in lazy reduction, one in the small search and six in the driver. Compilation was outside the samples. A paired 400-compile test gave 1.833 ± 0.029 ms for v5 and 1.771 ± 0.022 ms for v6, a change of −0.063 ± 0.027.

All 13 retained programs agreed with the independent expected results. The main input suite has 163 public and 3,362 generated systems. Other sets contain 1,116 older confirmation cases, 4,620 single-maker cases, 6,000 training cases, 1,800 validation cases, 1,819 previous unseen cases and 2,249 new cases. The last 40 batches used seed 827034119 after the entry was fixed. That gives 21,129 input checks per solver. Independent union DP added 65,808 exhaustive families, 200,000 repeated or near-duplicate systems and 12,000 expanded systems. Expanding a point into an inseparable block and duplicating rows preserve the optimum. Each solver passed 298,937 checks. The separate sibling-ban tests also passed. Checks are counted by suite and do not imply that all systems are distinct.

The entry's process verification peaked at 38.58 ms wall on the public files, 127.95 ms on the original mixed files and 127.09 ms on three stress files. Wall times in repeated timing runs depend on competing workloads. The official 1.7-second wall cap, hidden inputs, official CPU and rank have not been tested here. Local Python was 3.13.18. The kit describes 3.13.17.

## Repeatability

A second run of exactly the same entry on CPU 4 repeated the original 148-round experiment. The README pools all 296 round means. The intervals describe local timing variability under these loads and do not include uncertainty about hidden input composition. The two blocks separately were as follows.

| Workload | Block | v5 ms | v6 ms | Paired change |
|---|---:|---:|---:|---:|
| Practice | First | 26.853 ± 1.009 | 23.429 ± 0.702 | −3.424 ± 0.761 |
| Practice | Second | 25.408 ± 0.471 | 23.338 ± 0.867 | −2.070 ± 0.721 |
| Large | First | 28.145 ± 1.271 | 26.089 ± 1.129 | −2.056 ± 0.749 |
| Large | Second | 26.877 ± 0.668 | 24.529 ± 0.570 | −2.348 ± 0.514 |
| Mixed | First | 31.131 ± 0.737 | 27.671 ± 0.585 | −3.459 ± 0.304 |
| Mixed | Second | 30.066 ± 0.379 | 26.681 ± 0.347 | −3.385 ± 0.205 |

The first and second entry peak wall times were 127.37 and 158.80 ms. To reproduce the two blocks, run the 148-round command twice with separate `--log` filenames. For each workload within each block, first average the timed triples within each round. Pool those round averages across the two blocks before calculating means and intervals.

## Whole-process results by generator

The following runs used the same final source on CPU 4, with 54 measured rounds on 77 single-maker batches of 60 instances. The row for up to 13 points is a separate 200-round comparison on five batches of 250 total cases drawn from the small family.

| Maker | Batches | v5 net ms | v6 net ms | Paired change |
|---|---:|---:|---:|---:|
| Sizes | 5 | 36.566 ± 0.475 | 32.675 ± 0.461 | −3.891 ± 0.246 |
| Chance | 41 | 27.664 ± 0.368 | 25.432 ± 0.326 | −2.232 ± 0.110 |
| Hidden covers | 5 | 21.552 ± 0.705 | 18.375 ± 0.579 | −3.177 ± 0.282 |
| Neighborhoods | 5 | 45.460 ± 0.734 | 38.454 ± 0.623 | −7.006 ± 0.563 |
| Fixed count | 5 | 26.008 ± 0.575 | 23.738 ± 0.463 | −2.270 ± 0.345 |
| Figures | 8 | 13.743 ± 0.296 | 12.652 ± 0.319 | −1.091 ± 0.122 |
| Small | 8 | 2.251 ± 0.066 | 2.229 ± 0.117 | −0.021 ± 0.094 |
| Up to 13 | 5 | 1.704 ± 0.092 | 1.690 ± 0.093 | −0.014 ± 0.084 |

No family showed a statistically clear regression. Small changes of either sign remain possible. The public-only 100-round edge measurement gave 13.091 ± 0.463 → 12.588 ± 0.379 ms, a change of −0.503 ± 0.619. Across repeated whole-process trials the v6 peak wall was 173.44 ms on the new confirmation batches. On homogeneous batches it reached 329.84 ms compared with 320.16 ms for v5 and 100.74 ms for the null. The peak exceeded our 300 ms local guideline on that separate workload.

A separate 60-round measurement on the three original stress batches showed a paired change of −5.233 ± 0.849 ms and a v6 peak wall of 165.96 ms. The primary comparison, public-only comparison, unseen set and stress run all stayed under 300 ms. For comparison with the older baselines run the standard `tests/compare.py` command in the README with `--rounds 42` and replace the first path by each of `lab/v4.py`, `lab/v2.py` and `lab/v1.py`.

## Reproduction and retained alternatives

Generate the main inputs and labels as in the README. Additional suites and diagnostics use these commands.

```sh
python3.13 tests/confirm.py prepare
python3.13 tests/never5.py prepare
python3.13 tests/family.py lab/v5.py main.py --rounds 2 --fresh 471097 --kinds figure small --batches 8
python3.13 tests/family.py lab/v5.py main.py --rounds 2 --fresh 917311 --kinds sizes chance count graph partition --batches 5
python3.13 tests/family.py lab/v5.py main.py --rounds 2 --fresh 359034 --kinds chance --batches 20
python3.13 tests/family.py lab/v5.py main.py --rounds 2 --fresh 637411 --kinds chance --batches 16
python3.13 tests/learn.py collect 690017 6000
python3.13 tests/learn.py collect 690019 1800
python3.13 tests/fit6.py collect 690017 7
python3.13 tests/fit6.py collect 690019 7
python3.13 tests/fit6.py fit 690017 690019
python3.13 tests/suites5.py lab/*.py main.py
python3.13 tests/never5.py verify lab/*.py main.py
python3.13 tests/compile6.py lab/v5.py main.py
python3.13 tests/slow6.py 10 11 lab/v5.py lab/packed.py main.py
python3.13 tests/profile_entry.py main.py 16
python3.13 tests/check_fresh.py lab/v5.py main.py 54
python3.13 tests/never6.py tiny lab/v5.py main.py 200
python3.13 tests/never6.py public lab/v5.py main.py 100
```

For per-method timings run `python3.13 tests/select6.py compare 690017 5 lab/v5.py lab/*.py main.py`, repeat with seed 690019, then run `python3.13 tests/select6.py fit 690017 690019 lab/*.py main.py`. This recomputes the best bins for the supplied methods. The original screen used A, C, D, E, their A+D+E combination, lazy projection, switching, the fitted ranking, wider ceilings on all uneven systems, unit weights and the two gain-field trials. Only representative variants are retained under the twelve-file lab limit. The current retained set therefore gives a different selection experiment.

The earlier v5 study found 327,003 calls in v4 and 192,234 in v5. At fixed order the simple size bound used 549,172 / 324,853 calls at the last failed and successful budgets. Group marks used 213,721 / 132,351, two raising passes 453,464 / 310,006 and an offline exact LP dual 239,532 / 210,740. The dual's setup cost was 22.14 seconds for 513 cases. The entry keeps integer weights with group marks.

* The earlier baselines v1, v2, v4 and v5 are retained for paired comparisons. The explicit sibling, frontier and weighted experiments support earlier diagnostic scripts.
* In the explicit ban experiment, assign each dominated or equal choice to a retained representative. For any solution avoiding prior bans, choose the earliest represented family it uses. Replacing its member with the representative can only shrink the residual. All earlier families can be excluded, and a banned representative still stands for an available family member. This gives completeness. Every selected row is real.
* The frontier variants only enumerate more choices before recursion. Equal residuals at equal depth have the same completions. The weighted experiment uses positive blocks. Projected gain bounds actual gain from above, so a list sorted by projected gain may stop at the first insufficient gain. A root scan removing earlier rows is complete by taking each cover's earliest original row, with dominance disabled on that path.
* The packed search has its own proof above. Dispatch changes the bound parameters and order only. Lazy projection builds the same masks on demand. Switching retains all untried starts. The subtree recorder searches past success within a budget and reports the same minimum.

## Next three experiments

1. Maintain the rows that still have full gain as a single bitset and count only a second loss level when the remaining slack justifies it. This targets the cost of rebuilding exact gain fields.
2. Train a model for selecting which failed residuals to retry, using the measured cost of the next budget as the objective. Replay can bypass the entire opening.
3. Estimate the best possible gain of the final pair using a small set of preselected incompatible points. Charge all setup costs to the comparison, especially on short batches.
