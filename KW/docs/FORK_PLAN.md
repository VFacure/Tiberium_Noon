# Fork plan (Kane's Wrath edition)

How the KW edition of Tiberium Noon was set up, what moved where, and what the build reads.

## Origin

The KW edition starts from the predecessor KW project, a standalone single-`.big` port on stock Kane's Wrath 1.2
whose data descends from Tiberium Resonance and uses Firestorm content. Its last build, `compile-ai-072`, is the
equivalence reference for stage A. Its git history stays with the predecessor; Tiberium Noon starts a fresh history.

## The move (owner's order)

Everything of the predecessor's working tree except its `.git` was moved, by same-drive rename, into
`Tiberium_Noon/KW/`. Nothing was copied or deleted.

| Measure | Before | After |
|---|---|---|
| Files | 56,684 | 56,684 |
| Bytes | 13,524,048,508 | 13,524,048,508 |
| SHA-256 sample | 203 files | 203 equal |

Record: `docs/move-verification.json`. No junctions or symbolic links were present.

Historical material that does not belong to the current build (old round reports, one-off deploy, launch and
diagnostic scripts, old cleanup and final-build notes, an obsolete 4K launcher, old diagnostics) was moved into
`KW/_archive/` (git-ignored). The list is `KW/_archive/ARCHIVED.json`. Nothing there is read by the build.

Disk: the copies made before the move order (48,346 files, 5,995,659,941 bytes in `Tiberium_Noon/_kw_copy_tmp`)
are byte copies of files that now live in `KW/`. Deleted on 2026-11-19 after stage A was proven: a recount matched the
plan (48,346 files, 5,995,659,941 bytes); 6,073,159,680 bytes freed on C:.

## External inputs: the asset library

The unpacked third-party folders stay where they are, outside the repository, and are never written to.
What a build reads from them is cloned (true byte copies) into the shared library `Tiberium_Noon/_assets/`:

| Slug | Cloned paths | Files | Bytes |
|---|---|---|---|
| `resonance-unpacked` | `Unpack/references/TW` (KW link-time catalogue), `Unpack/tools/manifest.py` (read by the TW edition) | 36 | 30,584,874 |

- Tool: `_shared/clone_assets.py` (clone; `--verify` re-hashes against the manifest and the original; `--dedupe`).
- Manifest: `_assets/MANIFEST/resonance-unpacked.json.gz` (path, size, SHA-256, source path). Committed.
- The one path setting: `_shared/asset_paths.py`. `TIBERIUM_NOON_ASSETS` overrides the library root (default
  `Tiberium_Noon/_assets`); `TIBERIUM_NOON_RESONANCE` points the Resonance slug straight at the original folder,
  which is how a rebuild from the original is compared with a rebuild from the clone.
- The installed game (KW 1.2) is read for stock maps and stock streams, as before.

## Rebrand

- Names scrubbed in every file outside `_archive/`; a final grep for the predecessor names is empty.
- Renamed: `Rebuild_Tiberium_Noon.py/.ps1`, the docs, `_Balance/BALANCE_LOG.md`.
- Visible strings: the menu version label `Version:Format2` is " Tiberium Noon v0.1.0" (`branding.json`). No other
  mod-identity string exists in the CSF.
- Output: `Tiberium_Noon.big` with `Tiberium_Noon.skudef` (`mod-game 1.2`, `add-big Tiberium_Noon.big`). Every build is
  packaged to `_Build/ai-candidates/<build>.big`; `tools/deploy_build.py` promotes one to `build/`.
- Internal identifiers (`FR_*`, `FSC_*`, `Command_FR_*`, `Upgrade_FSC_*`) are kept. They are invisible to players;
  renaming them would touch the compiled stream and the AI for no gameplay benefit.

## Links to other folders that will read stale

Other workspace projects' notes mention the predecessor paths in text. They are not edited by this fork.
