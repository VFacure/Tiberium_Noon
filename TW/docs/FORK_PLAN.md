# Fork plan: how the TW edition was set up

Stage B of the fork (2026-11-19). The predecessor is the final two-archive TW project (data build
`compile-112-064`, release v1.12-r11). It stays untouched as a backup until the owner declares Tiberium Noon stable;
nothing in this tree reads from it, points to it or depends on it.

## 1. Move (owner's order: move, do not copy; delete nothing)

Everything of the predecessor project folder except its `.git` was moved into `Tiberium_Noon/TW/` by same-drive
rename (no data copied, no extra disk). Verified before and after: **15,124 files, 12,842,670,360 bytes**, 0 missing,
0 extra, 0 size differences, 300/300 SHA-256 sample equal. No junctions or symlinks. One file had two names (hard
link): the root archive and `_Build/ai-candidates/compile-112-064.big`; both moved, the link intact. The predecessor's
folder keeps only its `.git`, plus one empty build-folder shell that was a session's working directory at the time
(it now holds the two untracked DLLs listed in step 4).

The Firestorm and Tiberium Resonance recovery folders are **not** part of Tiberium Noon and stay untouched. (The
Firestorm one was moved in and, on the owner's correction, moved back the same hour; verified whole after: 84,103
files, 9,718,658,392 bytes, 42,368 hard links, clean `git status`, 400/400 blob hashes.)

## 2. Renames

| Before | After | Why |
|---|---|---|
| root archive of the data build | `inputs/compile-112-064.big` | it is an input of the merge, named by its build |
| `Firestorm_1.12.big` at the root | `inputs/Firestorm_1.12.big` | input of the merge |
| the two-archive launcher | `docs/legacy/predecessor-two-archive.skudef` (archive lines now name the inputs) | record of the old load order |
| the authoring folder | `_Build/` | neutral name, same as the KW edition |

## 3. Rebrand

A mechanical, byte-level mapping over every text file (line endings untouched): the predecessor's project, archive,
launcher, repository and display names became `Tiberium_Noon` / `Tiberium Noon` / `Tiberium_Noon.big` /
`Tiberium_Noon.skudef`; its Documents mod folder became `Mods\Tiberium_Noon`; its project paths became
`Projects\Tiberium_Noon\TW`; the former name of the workspace folder became `Projects`; references to the KW
predecessor became "KW" / "the KW edition"; references to other retired builds and folders became neutral words.
116 + 82 files changed, about 4,750 replacements, nothing left over. Internal game identifiers (`FR_*`, `FSC_*`,
`Command_FR_*`, `Upgrade_FSC_*`, ...) were **not** renamed: they are invisible in game and renaming them would change
the compiled stream and the AI. Credits for Firestorm and Tiberium Resonance stay. The only in-game change is the
version label in `data/mod.str`.

## 4. Dropped

- 283 one-time scripts of `_Build/tools` that no current build or validator uses (migrations, one-off fixes, old
  deploy and cleanup scripts, the older campaign-patch path). Each was tracked in the predecessor's repository, whose
  history is the backup. List: `docs/dropped-legacy-tools.json`. Two untracked compiler DLLs from `obj/` folders were
  moved back into the predecessor's folder rather than deleted.
- `verify_aihide_063.py` (needs the deleted 062 build; its the earlier checks are inside `verify_warfactory_064.py`).
- The predecessor's README, release-pack index and restore script, and its old release manifest: they described that
  repository's own GitHub releases. Backup: the predecessor's repository.

Kept in `_Build/tools`: the gameplay validators (`verify_gameplay.py`, `verify_warfactory_064.py`), the latest
stream-patch example (`build_`/`package_warfactory_064.py`, `build_lod_alias_112_055.py`), the shared helpers they
import (`inventory`, `stream_io`, `addon_io`, `archive_utils`, `refpack`, `campaign_maps`,
`campaign_script_reader_069`, `crawler_parking`, `extend_host_roster`, `menu_order_068`,
`progression_authoring_037`), and the SAGE toolchain folders.

## 5. External files: the shared asset library

Tools that read recovered third-party files now read them only from `Tiberium_Noon/_assets` (true byte copies,
git-ignored, manifests in `_assets/MANIFEST/`), through one setting: `ASSETS_ROOT` = env `TIBERIUM_NOON_ASSETS`,
default `<repo>/_assets`, resolved only in `_shared/asset_paths.py`. What TW reads is listed in `BUILDING.md`. The
release build reads no asset from the library; it reads only `inputs/`.

## 6. Build

`Rebuild_Tiberium_Noon.py` merges the two inputs by the rule in `docs/MERGE_PLAN.md`; `tools/verify_merge.py`
proves it. Results: `reports/verify-merge-0.1.0.json`, `build/build-report.json`.
