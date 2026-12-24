# Search experiments

Each row comes from a paired run on the same ten mixed batches and the public practice batch. CPU columns show milliseconds per batch, net of a null process. The mixed difference subtracts the named parent on the ten mixed inputs only. A negative difference saves time. Intervals here measure run noise for the fixed inputs. Comparing absolute numbers across separate runs is less reliable than the paired differences. The warmup is excluded. Files are in lab/ under the names below.

| Version | Compared with | All 11 | Mixed | Mixed difference ± 95% | Rounds | Decision and reason |
|---|---|---:|---:|---:|---:|---|
| first | — | 300.92 | 311.43 | — | 5 | Baseline, rare point DFS and width bound |
| packing | first | 84.73 | 86.07 | −225.36 ± 8.11 | 5 | Keep sorted capacity and disjoint point packing |
| memo | packing | 88.02 | 89.47 | +3.84 ± 2.20 | 4 | Drop, few useful repeated states for the dictionary cost |
| weighted | packing | 69.81 | 71.10 | −14.50 ± 1.37 | 4 | Keep size weighted incidence to break ties, especially fixed counts |
| tail | weighted | 71.80 | 73.09 | +2.20 ± 0.30 | 5 | Drop unrolled pairs without the packing test |
| adaptive | weighted | 71.06 | 72.22 | +1.48 ± 1.20 | 5 | Drop early density switch, too many unpruned branches |
| lean | weighted | 64.21 | 65.32 | −4.85 ± 1.06 | 6 | Keep byte lookup, point bits, no early success test, direct exit |
| dominance | lean | 60.91 | 61.18 | −3.78 ± 0.22 | 5 | Keep prefix projection and domination despite slower practice |
| squared | dominance | 61.45 | 61.49 | +0.43 ± 0.24 | 6 | Drop squared weights, worse ordering |
| project | dominance | 65.00 | 65.42 | +3.93 ± 0.49 | 5 | Drop deduplication alone, dominated branches cost more than filtering |
| inline | dominance | 59.84 | 60.07 | −1.39 ± 0.80 | 7 | Keep pair enumeration with packing intact |
| pairs | inline | 59.96 | 60.18 | +0.34 ± 0.49 | 6 | Drop reversed pair search on incompatible points, inconclusive |
| fresh | inline | 56.07 | 56.02 | −4.04 ± 0.55 | 5 | Keep mask of untouched uniform rows for a tighter bound |
| near | fresh | 49.19 | 49.47 | −6.54 ± 0.54 | 6 | Extend full gain tracking to near uniform and one level deeper |
| groups | near | 50.85 | 51.15 | +1.94 ± 0.15 | 6 | Drop initial excess partition, setup cost too high |
| links | near | 47.13 | 47.76 | −1.67 ± 0.52 | 7 | Keep one transition per row, stable ties |
| slack | links | 44.49 | 45.09 | −2.79 ± 0.63 | 6 | Keep excess partitions with cheaper setup, lower threshold and shared DFS |
| lower | slack | 44.23 | 44.81 | −0.06 ± 0.44 | 7 | Drop threshold from estimated mean gain, within noise |
| direct | slack | 43.68 | 44.24 | −0.60 ± 0.25 | 9 | Keep projected transition dictionaries |
| shortcut | direct | 42.86 | 43.40 | −0.70 ± 0.15 | 8 | Keep first two packing steps outside loop |
| priority | shortcut | 40.77 | 41.02 | −2.73 ± 0.27 | 6 | Keep rare point order within equal projected gains |
| lex | priority | 44.15 | 44.12 | +2.99 ± 0.29 | 6 | Drop pure lexicographic order, loses larger gains |
| lazy | priority | 40.53 | 40.76 | −0.37 ± 0.17 | 8 | Keep selective packing under new group bound |
| last | lazy | 40.72 | 40.99 | +0.27 ± 0.28 | 5 | Drop final group count, no clear benefit |
| slice | lazy | 41.00 | 41.27 | +0.42 ± 0.37 | 6 | Drop final bit sliced row intersection, setup and iteration cost |
| forced | lazy | 41.08 | 41.38 | +0.48 ± 0.40 | 7 | Drop separate forced row preprocessing, few such rows |

All experiments use iterative deepening. The differences come from the bounds, the search order, how states are represented and how the last two choices are solved. The last three failed to improve on lazy. The entry uses that version with explanatory comments.

## Measurements and validation

All timings were local using Python 3.13.18 with the entry flags -P -s and CPU 0. The kit describes a 3.13.17 release pin. The comparisons launch a fresh process for each program and batch, bracket a null process with the two programs in alternating order and collect user plus system CPU with wait4. Every timed answer is checked byte for byte. The harness uses a conservative rounded Student multiplier on the standard error across repeat means, and the difference is paired within repeats. Its intervals describe machine variation for fixed batches. They omit sampling uncertainty about unseen instances and the effect of comparing many variants.

| Final paired run | First, ms | Final, ms | Saved, ms |
|---|---:|---:|---:|
| mix00…09 and practice, 14 rounds | 299.927 ± 3.304 | 40.602 ± 0.520 | 259.325 ± 2.844 |
| mix00…09 only | 310.515 ± 3.609 | 40.898 ± 0.529 | 269.617 ± 3.155 |
| practice only | 194.052 ± 0.885 | 37.642 ± 0.587 | 156.410 ± 0.904 |
| mix10…19 and practice, 19 rounds | 201.488 ± 0.515 | 39.072 ± 0.154 | 162.415 ± 0.513 |
| mix10…19 only | 202.130 ± 0.517 | 39.243 ± 0.172 | 162.887 ± 0.505 |

The first run took 62.53 s with a null cost of 12.465 ± 0.192 ms. The second took 61.27 s with a null cost of 12.334 ± 0.115 ms. The second set of mixed batches was reserved from tuning comparisons. The initial solver varied widely between these samples, giving speedups of 7.39× for the first combined workload and 5.15× for the second mixed sample alone.

### Where the time goes

SIGPROF samples from tests/profile_entry.py on the eleven tuning batches, excluding driver samples. In-process body times include profiler overhead. For profiling only, direct process exit is suppressed after the output is closed. Compile time is the mean of 1,000 separate compiles. Python had already imported os at startup under the contest flags. Its cached import took about 0.1 microseconds. The interpreter and ordinary shutdown are represented by the null process. The final entry also avoids normal shutdown, so these component timings do not sum to net process CPU.

| Phase | First | Final |
|---|---:|---:|
| Compilation per launch, outside body | 0.41 ms | 0.85 ms |
| Sampled body CPU per batch | 297.22 ms | 41.72 ms |
| Parsing, file handling and dispatch | 0.86% | 7.10% |
| Ranking, bound construction and reductions | 1.16% | 26.47% |
| Search | 97.98% | 66.43% |

The first body had 1,635 samples and the final one had 1,832. In the final run the row parser alone took 109 samples and the projection and dominance loop including transition construction took 227. Reproduce with `python3.13 tests/profile_entry.py main.py 16 -v` or `python3.13 tests/profile_entry.py lab/first.py 2`. Use `python3.13 tests/breakdown.py main.py` for a per-instance view.

### Local model

The independent oracle uses a static point order, a failed-state table, size sums and a greedy incompatible-point bound. Its recursive call count on public practice was 540,954. Seed 27182818 produced 56 batches of 50–63 instances with 502,641–558,851 calls each, averaging 513,937. Each has all seven families, impossible cases and cases selected to defeat greedy ties and a width-24 beam. The generator implements projective planes, Hamming neighborhoods, a Steiner triple system and boards for the figure family. Edge constructions follow the twelve descriptions and are independently shuffled. The public edge file also exercises the official versions. The generator approximates the maker probabilities, repair procedure and workload cutoffs. The reference's internal step measure and sealed cases are unavailable.

All 26 lab files and main.py passed all 163 public instances and 3,362 generated instances each. These consist of 3,117 mixed, 64 edge-batch, one singleton and 180 heavy instances. Each heavy batch required 1.83–2.04 million oracle calls. Whole-process wall times in the final validation run were 51.21 ms on practice, 58.84 ms on large, at most 65.50 ms across the 56 mixed batches and 116.60, 104.66 and 140.52 ms on the stress batches. The entry also matched a separate union DP on all 65,808 nonempty families of distinct subsets for one to four points. Reproduce the lab comparison with `python3.13 tests/run_public.py --all lab/*.py main.py`.

The exact search remains exponential. No bound on wall time for every possible input follows from these tests. The local intervals do not model the official timing clock, hidden qualification trial, trimmed heat or playoff.

### Further experiments

1. Use several group thresholds at once and test whether extra pruning pays for additional integer operations.
2. Derive disjoint point witnesses from the best remaining row gains to cut branches before constructing their children.
3. Measure a residual component split when sparse instances disconnect after several choices.

