# TODO — bond-utilities (Q-BRANCH)

`bond-utilities` is Layer 0 of the BOND suite: a dependency-light Python package
of mission primitives — nine classical ciphers with cryptanalysis helpers, five
deterministic codename schemes, UTC schedule math, seeded randomness,
provenance-carrying mission records, plain-text reporting, and shared pytest
fixtures. Every other bond package imports it; it imports none of them.

This file tracks what is *left*. Completed work is deleted from here — the
shipped surface is described in [`README.md`](../README.md) and
[`docs/architecture.md`](architecture.md), and the history is in `git log`.

The enforced quality gate is the coverage floor in
`pyproject.toml → [tool.coverage.report] fail_under`. Run the verification
commands in [`docs/AGENTS.md`](AGENTS.md) and read measured counts or
percentages from the run rather than from a committed snapshot.

---

## Open work

### Correctness

**None open.**

### Verification

Claims that are true today but are not yet bound by a test that can fail.

#### V1 — Algorithm constants in two sections are outside the bare-numeral guard

The abstract and conclusion claim generated numbers *with a stated exception*.
The exception is real: `mod 26`
(`docs/manuscript/02_methodology.md`), the `5x5` Playfair square, and the
reference IC values `~0.066` / `~0.038` are hand-written literals. Those two
sections are listed in `DEFINITIONAL_SECTIONS`
(`tests/test_manuscript_variables.py`) and excluded from
`QUANTITATIVE_SECTIONS`, so the bare-numeral guard never sees them. They are
covered only by the hand-copied-metric guard
(`tests/test_manuscript_variables.py`), which fails only if a literal *equals a
current metric value*.

- **Residual hole:** a new hand-authored number in
  `docs/manuscript/02_methodology.md` or
  `docs/manuscript/07_scope_and_related_work.md` that does not happen to equal
  a metric passes both guards.
- **Done looks like:** those two sections are scanned by a guard that admits
  only a closed, named set of algorithm constants (each carrying the reason it
  is a constant and not a measurement), and a planted extra numeral in either
  section makes the suite red. The previous author judged an exemption
  allowlist to be a worse boundary than the stated exception — if that judgment
  still holds, move this entry to Known limitations rather than half-building it.
- **Demonstrate:** insert a bare `17` into a prose line of
  `docs/manuscript/02_methodology.md`, then
  `uv run pytest tests/test_manuscript_variables.py -k "HandAuthored or HandCopied" -q`
  must fail; revert and it must pass.

#### V2 — `docs/manuscript/99_references.md` is excluded from the hand-copied-metric guard

Bibliographic volume/page/year numbers collide with package metrics, so the
bibliography is the one section the metric guard skips. The exclusion itself is
pinned in `tests/test_manuscript_variables.py`
(`test_only_the_bibliography_is_excluded`) so it cannot silently grow, but the
bibliography's own prose is guarded only by the code-binding tests in
`tests/test_documented_examples.py`.

- **Done looks like:** the guard scans `docs/manuscript/99_references.md` with
  citation metadata (the `volume`/`pages`/`year` fields of each entry, derived
  from `docs/manuscript/references.bib`) subtracted, so a hand-copied metric in
  a bibliography *annotation* is caught while a legitimate volume number is not.
- **Demonstrate:** paste the current `CIPHER_COUNT` value as a standalone
  numeral into an annotation line of `docs/manuscript/99_references.md`; the
  new guard must fail. Then confirm the untouched file passes:
  `uv run pytest tests/test_manuscript_variables.py::TestGeneratedMetricsAreNotHandCopied -q`.

#### V3 — `CRYPTANALYSIS_HELPERS` reverse binding rests on a hand-listed partition

`tests/test_ciphers.py` declares `_KEY_AND_CODENAME_UTILITIES = {generate_otp_key,
obfuscate_codename, restore_codename, codename_token}` and its partition tests
require `ciphers.__all__` to be exactly cipher entrypoints ∪
`CRYPTANALYSIS_HELPERS` ∪ that set. Adding a new public function does force a
classification decision, but an author can still mis-classify a genuine
analysis helper into the utility set and keep the gate green while
`CRYPTANALYSIS_HELPERS` under-counts.

- **Done looks like:** the registry is derived from the source rather than
  restated in the test — e.g. a marker decorator applied in
  `src/bond_utilities/ciphers.py` that both populates `CRYPTANALYSIS_HELPERS`
  and makes the utility set the *unmarked* remainder, so mis-classification is
  no longer expressible.
- **Demonstrate:** add a new analysis helper to `src/bond_utilities/ciphers.py`
  without touching any test file; `uv run pytest tests/test_ciphers.py -q` must
  pass with the helper counted, and the manuscript token
  `{{CRYPTANALYSIS_HELPERS}}` must change on the next
  `scripts/z_generate_manuscript_variables.py` run.
- **Note:** this requires editing `src/`.

#### V4 — The `bond-api` outcome contract is asserted only in prose

`src/bond_utilities/mission_io.py::record_provenance_outcome` and
`verify_provenance` are described in `../README.md` and `../AGENTS.md` as the
persistence surface that the Layer 1 `bond-api` repository's `Provenance` and
`MissionOutcome` objects land on. No code anywhere round-trips an actual
`bond-api` object through these functions. Layer 0 cannot write that test (it
depends on nothing in the suite).

- **Done looks like:** a test in the `bond-api` repository constructs a real
  `MissionOutcome` + `Provenance`, persists it through
  `record_provenance_outcome`, reloads it, and asserts `verify_provenance`
  returns `True` and the field names round-trip.
- **Demonstrate:** the `bond-api` provenance test passes, and this entry is
  deleted from here.

#### V5 — The clock and reporting examples in the README / AGENTS are unbound

`tests/test_documented_examples.py` executes and pins every cipher and codename
example, but stops there. Unbound documented outputs:

- `../README.md` — `win.status(...)  # 'ACTIVE'`
- `../README.md` — `windows_overlap(...)  # 48h`
- `../README.md` — `parse_duration("1d 2h30m")  # 1 day 2:30`
- `../README.md` — `nato_codename("QB7")  # 'QUEBEC-BRAVO-7'` (the same value
  is pinned for `docs/quickstart.md` in `tests/test_documented_examples.py`, but
  not for the README)
- `../AGENTS.md` — `window_open(...)  # True`

All five were hand-run and are correct today; nothing here is wrong, only
unguarded. Note that `# 48h` and `# 1 day 2:30` are prose paraphrases of
`2 days, 0:00:00` and `1 day, 2:30:00`, so a verbatim-substring assertion needs
either a reworded comment or a value-shaped match.

- **Done looks like:** a `TestClockExamples` class in
  `tests/test_documented_examples.py` computing each value and requiring its
  quoted form in the file that prints it, in the same two-directional style as
  the existing classes.
- **Demonstrate:** change `# 'ACTIVE'` to `# 'PENDING'` in `../README.md`;
  `uv run pytest tests/test_documented_examples.py -q` must fail.

#### V6 — The documented gate measures whatever `pytest` is first on `PATH`

`pytest` is declared in the `dev` extra (`pyproject.toml`), so a bare
`uv run pytest ...` installs nothing into the project environment and uv can
fall through to a host interpreter that imports foreign dependencies. The
documented commands should name the extra that declares the tool, or the tools
should move into `dev`, so each command fails loudly rather than resolving
elsewhere. `uv sync --extra dev` stays the install step it already documents.

- **Residual hole:** the documented command block is the only statement of
  which interpreter and tools ran; nothing in the suite notices when a line
  measures the host.
- **Done looks like:** every documented command names the extra or `--with`
  that provides its tool.
- **Command:** `uv run --extra dev pytest tests/ --cov=src --cov-fail-under=90`.

### Documentation

#### D1 — "Re-derive, don't edit the assertion" is not machine-enforced

The documented outputs `'QB-B6050C24'`, Caesar shift `8`, key `'MTSMQ'`, and
the 202-letter sample are pinned in `tests/test_documented_examples.py`, so a
deliberate change to `derive_seed` (`src/bond_utilities/randomness.py`) or the
chi-squared table (`src/bond_utilities/ciphers.py`) turns the module red *by
design*. The correct response is to re-derive the documented value, not to edit
the assertion — but that instruction lives only in the module docstring, not in
any failure message a maintainer actually reads when a test breaks.

- **Done looks like:** each assertion in that module carries a failure message
  naming the regeneration command
  (`uv run python scripts/z_generate_manuscript_variables.py` and/or the
  one-liner that recomputes the value), so the instruction is delivered at
  failure time.
- **Demonstrate:** break one documented value and read the pytest output — the
  remediation command must appear in it.

#### D2 — The API does not steer callers away from codenames as identifiers

`generate_codenames` / `alliterative_codename`
(`src/bond_utilities/codenames.py`) draw from small hand-curated word pools.
`docs/manuscript/07_scope_and_related_work.md` says they are not a secure
randomness source, and `../README.md` describes the pools — but a caller
reading only the docstring of `generate_codenames` gets no warning, and the
collision-safe alternatives (`numeric_codename` in
`src/bond_utilities/codenames.py`, `codename_token` in
`src/bond_utilities/ciphers.py`) are not named there.

- **Done looks like:** the `generate_codenames` and `alliterative_codename`
  docstrings state the capacity limit and point at `numeric_codename` /
  `codename_token` for identifier use.
- **Demonstrate:** `uv run python -c "from bond_utilities import generate_codenames; help(generate_codenames)"`
  shows the steering; `uv run pytest tests/ -q` still green.
- **Note:** this edits docstrings in `src/`.

### Extension

Genuine future work — nothing here is wrong today.

#### E1 — Manuscript rendering

The [pinned render guide](rendering.md) records the checkout, variable
substitution, render, and validation commands.

#### E2 — Measure the sample floor for `caesar_break` and `vigenere_break`

Both are chi-squared fits (`src/bond_utilities/ciphers.py`) and both return a
confident wrong answer on short text. The specific failures — a 16-letter and a
21-letter English sample recovering the wrong Caesar shift, and the 21-letter
Vigenère case recovering key `'MTSMQ'` — are asserted in
`tests/test_documented_examples.py` and stated in
`docs/manuscript/07_scope_and_related_work.md`, so nothing overclaims. What is
missing is a *measured* minimum-length curve to cite.

- **Done looks like:** an experiment script sweeping sample length against
  recovery rate over a fixed corpus and seed set, its output persisted under
  the generated-data conventions in `docs/output_conventions.md`, and a
  generated token (e.g. `{{CAESAR_SAMPLE_FLOOR}}`) carrying the number into
  `docs/manuscript/07_scope_and_related_work.md` instead of the current
  qualitative caveat.
- **Demonstrate:** the new script reproduces the same numbers twice, and
  `uv run pytest tests/test_manuscript_variables.py -q` passes with the new
  token cross-referenced.

#### E3 — Decide on `generate_codenames(..., allow_repeats=True)`

The default `adjective_noun` scheme samples without replacement
(`src/bond_utilities/codenames.py`) and raises above word-list capacity. That
is the correct default. A documented opt-in for callers who want more names
than the grid holds does not exist.

- **Done looks like:** either the keyword ships with a test covering the
  above-capacity path and a docstring stating the collision consequence, **or**
  this entry is deleted with a one-line note that no consumer asked for it.
- **Demonstrate:** `uv run pytest tests/test_codenames.py -q` covers
  `generate_codenames(500, seed=1, allow_repeats=True)` returning 500 names.
- **Trigger:** only worth building if a film package actually requests it.

---

## Known limitations (not bugs)

Accepted scope. These are recorded so they are not re-litigated.

- **The manuscript's honesty claim is scoped, not universal.** The abstract and
  conclusion state that every number is generated *except* algorithm-defining
  constants in `docs/manuscript/02_methodology.md` and
  `docs/manuscript/07_scope_and_related_work.md` — `mod 26`, the `5x5`
  Playfair square, IC `~0.066` / `~0.038`. Those are mathematics, not
  measurements of this package, and they are written as literals on purpose.
  The residual enforcement gap is tracked as **V1** — the *scope statement
  itself* is settled.
- **`docs/manuscript/99_references.md` is outside the numeric guard.**
  Bibliographic volume, page, and year numbers collide with package metrics by
  construction. The exclusion is pinned by
  `tests/test_manuscript_variables.py` so it cannot silently grow. Improving
  the guard is **V2**; excluding the bibliography from a naive numeric scan is
  correct and stays.
- **Documented outputs are coupled to implementation details.** Pinning
  `'QB-B6050C24'`, shift `8`, and key `'MTSMQ'` means a deliberate change to
  `derive_seed` or the chi-squared table breaks
  `tests/test_documented_examples.py`. That is intended: a doc example that can
  drift silently is worse than one that fails loudly. **D1** only asks for a
  better failure message.
- **No `mission.py`, no `MissionProvider`, no `GADGETS`.** The protocol belongs
  to `bond-api` (Layer 1). Implementing it here would invert the dependency
  direction. See [`docs/architecture.md`](architecture.md).
- **No cryptographic strength.** The cipher suite is educational and
  deterministic by design. Do not "harden" it; do not use it for secrecy. It
  provides no authentication, integrity, or non-repudiation.
- **The `alliterative` scheme repeats within a batch.** It seeds each index
  independently and the bundled word lists admit only a small number of
  alliterative pairs. Specified behaviour, stated in
  `docs/manuscript/07_scope_and_related_work.md` and asserted in
  `tests/test_codenames.py`. Only `adjective_noun` guarantees distinctness.
- **The word lists are small and hand-curated.** Fine for mission naming, wrong
  for anything needing entropy. **D2** asks only that the API say so; enlarging
  the lists is not planned.
- **No new dependencies.** `src/` stays on stdlib + numpy + matplotlib + pyyaml
  so every consumer's import stays cheap and mock-free. `pytest` is required
  only for `bond_utilities.testing`.
- **No renamed or reshaped public API.** The film fleet and Layers 1-4 import
  from `bond_utilities`. Add; do not rename.
- **No measured coverage percentage or test count is committed as current
  state.** `../README.md`, `../AGENTS.md`, and
  `../.agents/skills/bond-utilities/SKILL.md` deliberately quote only the
  enforced `fail_under` floor. Read measured numbers from a live run.

---

## Verification

Run the gates listed in [`docs/AGENTS.md`](AGENTS.md) (pytest with coverage,
ruff check and format, mypy, and the zero-mock scan). The coverage floor is
whatever `pyproject.toml → [tool.coverage.report] fail_under` says; do not paste
a measured percentage or test count into documentation.

Regenerate the token map and figures with
`uv run python scripts/z_generate_manuscript_variables.py`; generated output is
disposable and gitignored (see `docs/output_conventions.md`).

Falsifiable guards in the suite:

| Guard | Where |
| --- | --- |
| Every `{{TOKEN}}` in prose exists in the generated map | `tests/test_manuscript_variables.py` |
| Bare-numeral guard over quantitative sections, with a positive control | `tests/test_manuscript_variables.py` |
| Hand-copied-metric guard over every section but the bibliography | `tests/test_manuscript_variables.py` |
| Prose gate numbers equal the enforced `fail_under` / Python floor | `tests/test_manuscript_variables.py` |
| Registry drift: ciphers, cryptanalysis helpers, codename schemes, seeded helpers | `tests/test_ciphers.py`, `tests/test_codenames.py`, `tests/test_randomness.py` |
| Byte-determinism for both figures, with a negative control | `tests/test_figures.py` |
| End-to-end regeneration determinism across a real clock tick | `tests/test_regeneration_determinism.py` |
| Every documented worked example executed and required verbatim | `tests/test_documented_examples.py` |
| Provenance mutation rejection | `tests/test_mission_io.py` |
