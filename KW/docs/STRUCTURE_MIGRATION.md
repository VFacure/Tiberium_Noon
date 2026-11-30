# Structure migration (owner order 6)

`KW/` conformed to `_shared/STRUCTURE.md` (TW as the reference) after the stage B build was verified, on 2026-11-19.

## Old → new

| Before | After | Why |
|---|---|---|
| `docs/BALANCE_LOG.md` | `_Balance/BALANCE_LOG.md` | Balance notes live in `_Balance/`. |
| `_Build/builds/<build>.big` | `_Build/ai-candidates/<build>.big` | Built archives of compiles (current and one rollback). |
| (none) | `build/` (`Tiberium_Noon.big`, `.skudef`, `SHA256SUMS`, `build-report.json`) | The current build, written by `tools/deploy_build.py`. |
| `tools/noon_paths.py` | `../_shared/asset_paths.py` | One asset-library setting for both editions. |
| `tools/clone_assets.py` | `../_shared/clone_assets.py` | One cloning tool for both editions (merged with the TW one; unified manifest format). |
| (none) | `BACKLOG.md`, `DECISIONS.md` | Required edition files. |
| menu label ` Tiberium Noon v0.1.0` | ` Tiberium Noon V0.1.0` | Naming rule `Tiberium Noon V<version>`. |

Tool and doc paths were updated with the moves (`make_compile_catalogue.py`, `package_candidate.py`,
`deploy_build.py`, `README.md`, `BUILDING.md`, `docs/FORK_PLAN.md`, `STATUS.json`).

## Edition-specific (KW only)

| Path | What |
|---|---|
| `branding.json` | Visible mod-identity strings applied by `tools/build_kw_localization.py`. |
| `_Build/inputs/`, `_Build/recovered-native/`, `_Build/reference/` | KW reads stock data from the installed game plus these prepared, frozen references; there are no input archives, so there is no `inputs/` folder and no `INPUTS.json`. |
| `_archive/` (git-ignored) | Historical material moved with the predecessor tree; nothing reads it. |
| `tools/compare_builds.py`, `tools/explain_build_diff.py` | Build-to-build equivalence proofs. |
| `tools/trace_subfaction_campaign.py`, `tools/trace_subfaction_ai.py`, `tools/validate_subfactions.py` | Stage B evidence and validation. |

## Proof

A fresh full rebuild after the migration (`compile-noon-002`) is compared with `compile-noon-001`
(`reports/structure-migration-equivalence.json`). Expected and checked: every stream payload and every cdata file
is identical, and no other entry differs.
