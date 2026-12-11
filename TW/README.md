# Tiberium Noon: Tiberium Wars edition

Tiberium Noon is a **cross-game mixed fork of Firestorm and Tiberium Resonance** for *Command & Conquer 3*. This
folder is the **Tiberium Wars** edition. The Kane's Wrath edition lives in [`../KW/`](../KW/). The two editions are one
family: same name, same roster, same credits. They are built, versioned and tested separately.

The TW edition is one standalone archive, `Tiberium_Noon.big`, started by `Tiberium Noon_<version>.skudef` on stock
*Tiberium Wars* 1.09 (the skudef's `mod-game 1.9`). Everything the game needs is in that one archive: the Firestorm 1.12
base (interface, art, audio, maps) and the Tiberium Noon data on top (roster, crawlers, AI, balance, the 43 campaign
missions). With one archive and no separate base, every part of the mod can now be edited, campaign missions included.

## Status

Version **1.0.2**: 1.0.1 with the Zone Defenders needing the Orbital Command Uplink (Defensive), like the Zone Lancers and
Enforcers (`docs/ZONE_DEFENDER_GATE.md`). The data build `compile-112-079` is merged with its Firestorm 1.12 base into one archive.
The mod name label reads *Tiberium Noon V1.0.2*. What changed since the fork is in [`CHANGELOG.md`](CHANGELOG.md); the proof of
the build is `reports/verify-merge-1.0.2.json`, and the
owner's live checks are in `docs/TESTING.md`.

`STATUS.json` holds the machine-readable state; `SESSION_STATE.md` is the running log of the current work.

## Install

1. Close the game.
2. Copy `Tiberium_Noon.big` and `Tiberium Noon_<version>.skudef` (from `build/`, or from a release) into
   `Documents\Command & Conquer 3 Tiberium Wars\Mods\Tiberium_Noon\`.
3. Start *Tiberium Wars*, open **Game Browser / Mods** and pick **Tiberium Noon**.

To uninstall, delete that folder. Other mods in `Mods\` are not affected.

**No DLL or engine patch is needed.** Tiberium Noon is data only, and no file hash of the game is checked. The
skudef starts the 1.9 engine (`mod-game 1.9`), which every store's install keeps in `RetailExe\1.9`, including the
Steam and EA app copies updated to 1.10 in 2025. Optional extras, none required: TWEngine (engine speed-ups and
crash reports), Minimap Rotator and Zoom Limit Remover. Without them the game behaves exactly as stock Tiberium
Wars 1.9 does. Nothing in Tiberium Noon is missing.

## Build

`python Rebuild_Tiberium_Noon.py` writes `build/Tiberium_Noon.big`, `build/Tiberium Noon_<version>.skudef`,
`build/SHA256SUMS` and `build/build-report.json`, then `python tools/verify_merge.py` proves the result. Details,
inputs and the authoring pipeline are in [`BUILDING.md`](BUILDING.md). What goes into a GitHub release is in
[`RELEASE_FILES.md`](RELEASE_FILES.md).

## Layout

| Path | What it is |
|---|---|
| `Rebuild_Tiberium_Noon.py` | The build: merges the two input archives into one and brands it. |
| `inputs/` | The two input archives (local, not in git) and `INPUTS.json`, their pinned sizes and hashes. |
| `build/` | The current build (local, not in git). |
| `tools/` | Build and check tools: `bigfile.py` (BIG4 reader/writer), `verify_merge.py`. The asset-library tools (`asset_paths.py`, `clone_assets.py`) are shared with the other edition in `../_shared/`. |
| `_Build/` | The authoring pipeline: authored game source, roster config, stream tools, the 064 gameplay validators, compiled 063/064 streams and the SAGE toolchain. |
| `_Balance/` | Balance design notes, owner decisions, per-change notes, unit stats tools. |
| `reports/` | Proofs of the current build. `_Build/reports/` holds the evidence of earlier compiles. |
| `docs/` | Merge plan, fork plan, testing guide, legacy launcher. |
| `runtime-support/` | `Set-TW-LargeAddressAware.ps1`: inspects or sets the 4 GB flag on the TW engine (optional). |

The structure shared by both editions is described in [`../_shared/STRUCTURE.md`](../_shared/STRUCTURE.md).

## Credits

Tiberium Noon is a cross-game mixed fork of **Firestorm** (by the Firestorm mod team) and **Tiberium Resonance** (by
the Tiberium Resonance authors), on *Command & Conquer 3* by EA Los Angeles. The original authors keep their credit
and rights; their artwork, including logos and menu textures, is used unchanged. See [`../CREDITS.md`](../CREDITS.md).
The repository holds sources, tools and docs only; built archives and third-party media are never committed.
