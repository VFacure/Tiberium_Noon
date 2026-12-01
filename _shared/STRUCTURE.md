# One structure for both editions

`TW/` and `KW/` are separate projects with one shape and one naming, so an agent who knows one edition finds its
way in the other without reading it. The TW edition is the reference: it has the longest compile history. Neither
edition reads, imports or names files of the other; something both need goes to `_shared/` (with a note in
`_shared/README.md`), and each edition must still build from this repository and its own local inputs alone.

## Repository root

| Path | Owner | What it is |
|---|---|---|
| `README.md`, `CREDITS.md`, `.gitignore`, `.gitattributes` | KW lead; changes through Star | The repository's front page, credits, ignore rules. |
| `TIBERIUM NOON.md` | The reviewer | The family overview. |
| `_shared/` | both | Tools, helpers, validators and docs common to both editions. This file. |
| `_assets/` | both, by source | The shared, **cloned** asset library (git-ignored, true byte copies). `_assets/<source>/<path in that source>`; one manifest per source in `_assets/MANIFEST/<source>.json.gz` (path, size, sha256, source path; committed). Tools read it through one setting: env `TIBERIUM_NOON_ASSETS`, default `<repo>/_assets`. |
| `TW/`, `KW/` | one edition each | The editions. |

## Inside an edition

| Path | In git | What it is |
|---|---|---|
| `README.md` | yes | What the edition is, status, install, build, layout, credits. Written for the owner and for agents. |
| `BUILDING.md` | yes | How to build and validate, inputs and their hashes, the asset library setting, the authoring pipeline. |
| `STATUS.json` | yes | Machine-readable state: version, build hashes, validation, deployment, live-test state, next step. |
| `SESSION_STATE.md` | yes | Running log of the current work, newest at the bottom, so a restart loses nothing. |
| `RELEASE_FILES.md` | yes | Exactly which built files go into a repository release, their release asset names and hashes. |
| `BACKLOG.md`, `DECISIONS.md` | yes | Work waiting to be distributed; questions for the owner (answered after `A:`). |
| `Rebuild_Tiberium_Noon.py` | yes | The one release build command. It writes only into `build/`. |
| `inputs/` | `INPUTS.json` only | Read-only input archives, pinned by size and sha256 in `INPUTS.json`. The build refuses a mismatch. |
| `build/` | no | The current build: `Tiberium_Noon.big`, `Tiberium Noon_<version>.skudef`, `SHA256SUMS`, `build-report.json`. |
| `tools/` | yes | The edition's own build and check tools (archive reader/writer, release validators; the asset-library tools `asset_paths.py` and `clone_assets.py` live in `_shared/`). |
| `_Build/` | sources, configs, tools, small reports | The authoring pipeline: `source/` (authored game XML), roster/config JSON, `tools/` (stream tools, gameplay validators, SAGE toolchain), `reports/` (evidence of past compiles), `compile-<series>-<NNN>/` (compiled streams, local), `ai-candidates/` (built archives of past compiles, the current one and one rollback, local). |
| `_Balance/` | yes | Balance design notes, owner decisions, per-change notes (`UPPER_CASE_TOPIC.md`), stats tools and sheets. |
| `reports/` | yes | Proofs of the current release build: `verify-merge-<version>.json`, `deployment-<version>.json`. |
| `docs/` | yes | Plans and guides: `MERGE_PLAN.md`, `FORK_PLAN.md`, `TESTING.md`, `legacy/`. |
| `tests/` | yes | Automated tests, when an edition has them. |
| `runtime-support/` | yes | Optional helpers for the installed game (not part of the mod). |

## Naming

- **Release files:** `Tiberium_Noon.big` and `Tiberium Noon_<version>.skudef` (the launcher reads *name_version* from it), installed in `Documents\<game>\Mods\Tiberium_Noon\`.
  In a repository release they carry an edition suffix: `Tiberium_Noon_TW.big`, `Tiberium_Noon_KW.big`, and so on.
- **Versions:** `MAJOR.MINOR.PATCH` per edition (TW and KW are versioned separately). The main-menu label reads
  `Tiberium Noon V<version>`.
- **Compiles:** `_Build/compile-<series>-<NNN>/` with a three-digit running number per series, the archive
  `_Build/ai-candidates/compile-<series>-<NNN>.big`. Keep the current compile and one rollback.
- **Stream-patch tools:** `build_<topic>_<NNN>.py`, `package_<topic>_<NNN>.py`, `verify_<topic>_<NNN>.py`, where
  `<NNN>` is the compile they produce; their reports `_Build/reports/build-<topic>-<NNN>.json`,
  `package-<topic>-<NNN>.json` and a validation report.
- **Release reports:** `reports/<what>-<version>.json`.
- **Docs:** topic notes in `UPPER_CASE.md`; dated logs carry ISO dates (`2026-11-19`).
- **Neutral names only:** no predecessor project, archive or folder name appears in either edition. Internal game
  identifiers (`FR_*`, `FSC_*`, `Command_FR_*`, `Upgrade_FSC_*`) stay: they are invisible in game and renaming them
  would change the compiled data and the AI.

## Edition-specific

Things only one edition has keep an obvious place in the same scheme: configuration of the edition's own build at
the edition root next to `Rebuild_Tiberium_Noon.py` (for example a branding or localization JSON), extra build
stages as `tools/<stage>.py`, their notes in `docs/`. Each such item is listed here with its edition when it is
added. TW today has none beyond the table above.

## Renamed in the TW reference

The TW authoring folder was renamed to `_Build/` (the KW name; its old name carried the predecessor's identity). The
input archives moved to `inputs/`, the release build to `build/`. The KW edition adopts the remaining names after its
own stage-B build.
