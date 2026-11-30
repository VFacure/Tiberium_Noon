# `_shared/`: what both editions use

Everything here is common to the TW and KW editions. Each entry says what it is, who owns it and who uses it. An
edition may read from here; it never reads the other edition's folder. Each edition must still build from this
repository alone.

| File | What it is | Owner | Used by |
|---|---|---|---|
| `STRUCTURE.md` | The standard layout and naming of an edition (TW is the reference). | the TW maintainer (TW) | both |
| `asset_paths.py` | The asset-library setting (`TIBERIUM_NOON_ASSETS`, `TIBERIUM_NOON_RESONANCE`) and the named library paths. | both | both (TW switched; its own copy is gone) |
| `clone_assets.py` | Clone, `--verify` and `--dedupe` for every slug of both editions (merged from the two edition tools; one manifest format). | both | both (TW switched; its own copy is gone) |
| `docs/TECH_COVERAGE_PROPOSAL.md` | Which techs affect each skirmish unit in both editions, and the proposal to bring every unit to two (awaiting owner approval). | the reviewer | both |
| `tools/tech_coverage/` | Read-only analyzer behind that proposal (`analyze.py`, `finalize.py`, `tables.py`). It reads both editions' source, never a build, and writes its JSON to the current folder. Not part of any build. | the reviewer | both |

## Candidates to move here

These live in `TW/tools/` today and do nothing edition-specific. They move here (and both editions read them from
here) once the KW edition has conformed to `STRUCTURE.md`, so no build breaks in between:

- `bigfile.py`: BIG4 archive reader and writer with round-trip helpers.
