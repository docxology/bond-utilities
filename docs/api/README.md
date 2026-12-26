# API and CLI interface index

This directory documents the public API surface of `bond-utilities`:
`bond_utilities`, the Q-BRANCH field utility library.

- [index.md](index.md) — module and entry-point index.
- [Library and worked examples](../library.md) — public classes/functions and
  usage snippets.
- [Architecture](../architecture.md) — module boundaries, persistence, and
  provenance contracts.
- [Scripts](../scripts.md) — CLI entry points and manuscript input generation.

## Package modules (`src/bond_utilities/`)

| Module | Public surface |
| --- | --- |
| `ciphers` | Classical cipher primitives and cryptanalysis helpers |
| `codenames` | Deterministic NATO/other codename generation and schemes |
| `clock` | `MissionSchedule`, elapsed/window math (`windows_overlap`, `merge_windows`), duration parsing, T-minus/status |
| `randomness` | Seed derivation and seeded sequence helpers |
| `mission_io` | JSON/YAML record persistence with atomic replace, schema validation, provenance record/verify/append, ledger load/summary |
| `reporting` | Plain-text banner, table, key/value, and schedule formatting |
| `manuscript_variables` | Config-to-`{{TOKEN}}` hydration for the manuscript |

## Script entry points

- `scripts/cryptanalyze.py`, `scripts/generate_codenames.py`,
  `scripts/record_mission.py`, and `scripts/z_generate_manuscript_variables.py`
  are thin argparse entry points over the library; see [scripts.md](../scripts.md).

## Persistence and platform boundary

`mission_io.save_record` writes to a sibling temp file, fsyncs, and atomically
replaces the target; replacing a record preserves its mode and directory fsync
is skipped where unsupported. `append_outcome` takes an advisory exclusive lock
via `fcntl` on a persistent `.<name>.lock` sidecar; on non-POSIX platforms where
`fcntl` is unavailable, import and atomic save/verify still work, but
`append_outcome` fails closed with a clear `RuntimeError` instead of pretending
to provide mutual exclusion. See [architecture.md](../architecture.md#mission_iopy--provenance-persistence).
