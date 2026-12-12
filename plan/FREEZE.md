# Freeze A (corrected numbers)

| item | value |
| --- | --- |
| **freeze timestamp (UTC)** | `2026-12-12T16:29:48Z` |
| **freeze timestamp (local)** | `2026-12-13 00:29:48 CST` |
| **manifest hash (SHA-256)** | `e74886962e278bc8988b0299b4421d0c07c9656262dfcfb149d9fa39d210f24c` |
| **files in the frozen set** | 35 |
| **the commit this freeze sits on** | `33fe2e3` |

The manifest hash is the SHA-256 of `plan/manifest.sha256`, which lists the
SHA-256 of every file of the frozen set, sorted by path. It is verified by:

```bash
python3 src/11_freeze_hash.py --root . --check
```

The frozen set is the plan, the locked parameters, the code, the tests, the
environment note and the change log. **The competition data is not in it and is
not in this repository**: the data is CC BY-NC 4.0 and the rules forbid
redistributing it. Every published number is rebuilt from the official CSVs by
the code in this set.

This file is written **after** the manifest is verified and is deliberately not
part of the hashed set, so that recording the freeze cannot invalidate the
manifest it records.

## What was frozen, and what was not

- **Frozen:** the hypotheses and their explicit nulls, the drill list and its
  order, every threshold and the seed, the operational definitions of the
  statistics, the code that computes them, and the test suite.
- **Not frozen:** the results. No statistic of this layer was computed on real
  athlete identities before this timestamp. The code refuses to run on real
  identities without an explicit confirmation flag for exactly this reason.
- **Not in this repository:** the competition data, and the player-level derived
  table that is work on it.
