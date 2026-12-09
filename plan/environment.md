# Environment of the frozen run

The numbers in this repository were produced on the machine described here. Every
value is a measured fact about that machine, not a claim about what the code needs.

## Machine

| item | value |
| --- | --- |
| model | Macmini8,1 |
| CPU | Intel Core i7-8700B @ 3.20GHz, 12 logical cores |
| memory | 32 GB |
| graphics | none (this is a CPU-only analysis) |
| OS | macOS 15.8.3 (Darwin 24.6.0), x86_64 |
| disk used for the data | APFS, 29 GiB free before the download |

## Interpreter

| item | value |
| --- | --- |
| python | 3.9.6 |
| path | `/usr/bin/python3` (the system interpreter) |
| platform string | `macOS-15.8.3-x86_64-i386-64bit` |

## Dependencies of the analysis itself

**None.** The analysis code imports only the Python standard library: `csv`, `json`,
`math`, `os`, `re`, `statistics`, `collections`, `datetime`, `itertools`, `random`,
`argparse`, `hashlib`, `tempfile`, `unittest`. There is no numpy, no pandas, no
scipy, and no learned model anywhere in the frozen set.

This is deliberate. A pre-registration that depends on a third-party version is a
pre-registration whose numbers can drift when the dependency moves; a standard-library
analysis is pinned by the interpreter version alone, which is recorded above.

`requirements.lock.txt` is therefore empty by design, and the only pinned package in
this repository is `kaggle`, which is used **only** to download the competition files
and never to compute anything.

## The one pinned package, and what it is for

| package | version | used for |
| --- | --- | --- |
| kaggle | 1.7.4.5 | downloading `nfl-big-data-bowl-2027.zip` |

The Kaggle client runs in the project virtual environment at `.venv/`, which is not
part of the frozen set and is not needed to reproduce any published number.

## Determinism

- Every stochastic step draws from `random.Random(seed)` with the seed stored in
  `plan/thresholds.json`. No global random state is used.
- No step depends on thread count, dictionary ordering, or floating point summation
  order that varies between runs: the bootstrap resamples are built from sorted
  lists, and reductions are performed in a fixed order.
- The analysis is single threaded. It was not parallelised, because a parallel
  reduction would change the last bits of a sum and the freeze has to reproduce
  bit for bit.

## What the analysis does not use

- No GPU, no accelerator, no network access at analysis time.
- No wall clock and no wall-clock-dependent behaviour in any reported number.
- No personal data beyond the official competition files, and no external data of
  any kind in the reported estimates (see the plan's §8.3.4 and §15.2).
