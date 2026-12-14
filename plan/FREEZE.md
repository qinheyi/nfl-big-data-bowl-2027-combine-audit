# Freeze A (final)

| item | value |
| --- | --- |
| **freeze timestamp (UTC)** | `2026-12-14T01:27:07Z` |
| **freeze timestamp (local)** | `2026-12-14 09:27:07 CST` |
| **manifest hash (SHA-256)** | `b1a56d3c893e59d7d0b068055c0ae858dbd77e532ce755933b8087929ff80d60` |
| **files in the frozen set** | 35 |
| **the commit this freeze sits on** | `75f5e50` |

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
- **Not frozen:** the results. The frozen set fixes the method; it contains no
  reported number. The estimator refuses to run on real athlete identities
  without an explicit confirmation flag, which is what keeps the plan's ordering
  (§10 Step 4) — and the one time that gate was opened is recorded rather than
  hidden: see `CHANGELOG.md`, 2026-12-12, "a deviation", and the writeup's
  Limitations.
- **Not in this repository:** the competition data, and the player-level derived
  table that is work on it.
