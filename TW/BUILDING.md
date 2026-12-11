# Building Tiberium Noon (TW)

Windows, Python 3.11 or later, standard library only. About 3.1 GB free disk for the build output.

## The release build

```powershell
python Rebuild_Tiberium_Noon.py        # build/Tiberium_Noon.big, build/Tiberium Noon_<version>.skudef, build/SHA256SUMS, build/build-report.json
python tools/verify_merge.py           # the equivalence proof, writes reports/verify-merge-<version>.json
```

`Rebuild_Tiberium_Noon.py --plan` prints the merge plan without writing anything.

The build is deterministic: the same inputs give the same bytes (`build/SHA256SUMS`). It refuses to run when an input
does not match its pinned hash in `inputs/INPUTS.json`.

### Inputs

| File | What it is | Pinned sha256 |
|---|---|---|
| `inputs/compile-112-079.big` | The data build `compile-112-079`: `compile-112-078` (1.0.1, the formation ghosts) with the Zone Defenders needing the Orbital Command Uplink (Defensive), like the Zone Lancers and Enforcers (`_Build/tools/author_zd_079.py`, `build_zd_079.py`, proof `verify_zd_079.py`, `docs/ZONE_DEFENDER_GATE.md`). Same bytes as `_Build/ai-candidates/compile-112-079.big`. This is the input `Rebuild_Tiberium_Noon.py` 1.0.2 reads. | `2335e690...fcb2` |
| `inputs/compile-112-077.big` | The data build `compile-112-077`: `compile-112-076` with the seven free-choice powers forbidding only the crawler choice, and ten formation preview meshes drawn the stock way (`_Build/tools/author_b42_077.py`, `build_b42_077.py`, proof `verify_b42_077.py`, `docs/B42_CAMPAIGN_CRAWLERS_AND_GHOSTS.md`). Same bytes as `_Build/ai-candidates/compile-112-077.big`. This is the input `Rebuild_Tiberium_Noon.py` 0.1.16 reads. | `ab6d2ce3...d9da` |
| `inputs/compile-112-071.big` | The data build `compile-112-071`: `compile-112-070` with only five stock jump particle systems changed, so the jump-jet fumes last the whole flight (`_Build/tools/author_b10_071.py`, `build_b10_071.py`, proof `verify_b10_071.py`, `docs/JUMP_JET_FUMES.md`). Same bytes as `_Build/ai-candidates/compile-112-071.big`. This is the input `Rebuild_Tiberium_Noon.py` 0.1.8 reads. | `136bdd7a...2306` |
| `inputs/compile-112-070.big` | The data build `compile-112-070`: `compile-112-069` with only `data/mod.str` changed, the tech and upgrade localisation sweep (`_Build/tools/author_m32_070.py`, `build_m32_070.py`, proof `verify_m32_070.py`). Same bytes as `_Build/ai-candidates/compile-112-070.big`. It was the input of 0.1.7. | `a7e333b7...30fb` |
| `inputs/compile-112-069.big` | The previous data build `compile-112-069`: `compile-112-068` plus the Zone Trooper jump-jet fumes on the Zone Lancer and Zone Enforcer (`_Build/tools/author_b09_069.py`, `build_b09_069.py`, proof `verify_b09_069.py`, `docs/JUMP_JET_FUMES.md`). Same file as `_Build/ai-candidates/compile-112-069.big`. This is the input `Rebuild_Tiberium_Noon.py` 0.1.6 reads. | `f9b9fd40...2eff` |
| `inputs/compile-112-068.big` | The previous data build `compile-112-068`: `compile-112-067` plus the tech-coverage proposal, the owner's audit decisions, Air Supremacy removed and the Zone Lancer/Enforcer jump jets (`_Build/tools/author_b08_068.py`, `build_b08_068.py`, proof `verify_b08_068.py`, `docs/TECH_COVERAGE_IMPLEMENTED.md`). Same file as `_Build/ai-candidates/compile-112-068.big`. It was the input of 0.1.5. | `14d1edfd...5b3c` |
| `inputs/compile-112-066.big` | The data build `compile-112-066`: `compile-112-065` plus the silo and Growth Accelerator balance change (`_Build/tools/build_balance_066.py`, proof `verify_balance_066.py`, `docs/BALANCE_CHANGES.md`). Same file as `_Build/ai-candidates/compile-112-066.big`. | `0f1b4481...f375 |
| `inputs/compile-112-065.big` | The previous data build `compile-112-065` (rollback input): the owner's play-tested `compile-112-064` (v1.12-r11) minus the four Firestorm main menu logo stream assets (`_Build/tools/build_menu_065.py`). Same file as `_Build/ai-candidates/compile-112-065.big`. | `49df93c8...4991` |
| `inputs/compile-112-064.big` | The previous data build `compile-112-064` (the owner's play-tested v1.12-r11), kept as the pinned rollback input. Same file as `_Build/ai-candidates/compile-112-064.big`. | `f3eef529...bb33` |
| `inputs/Firestorm_1.12.big` | The Firestorm 1.12 base archive, unchanged. | `6eabbbff...2a11` |

Both are local files and never go to git (third-party content). Keep a copy of each with the owner's backups.

### What the build does

1. Takes every entry of `compile-112-066.big`, in its order.
2. Adds every entry of `Firestorm_1.12.big` (except the 14 main menu entries below) whose path is not already there, in its order. The 209 base paths that
   both archives hold are dropped, because the game already read the addon copy of each (`docs/MERGE_PLAN.md`).
3. Leaves out the base's custom main menu (14 entries: `data/aptui/mainmenu.*`, `data/maps/official/fs_mainmenu_shellmap/*`), so
   the stock files take over; points the shell map lines of `data/ini/gamedata.ini` back at the stock map; points the `Video MainMenu` block of
   `data/ini/video.ini` back at the stock `MainMenu` video (the base had `Filename = NONE`); replaces the
   version label in `data/mod.str` with `Tiberium Noon V<version>` (`docs/MAIN_MENU_REVERT.md`).
4. Writes a BIG4 archive, then reads every entry back and compares it to its source (round trip).
5. Writes `Tiberium Noon_<version>.skudef` (`mod-game 1.9`, `add-big Tiberium_Noon.big`), `SHA256SUMS` and the build report.

The version is the `VERSION` constant in `Rebuild_Tiberium_Noon.py`.

## Validators

| Command | What it proves |
|---|---|
| `python tools/verify_merge.py` | Every path of the new archive equals what the old two-archive layout gave the game, except the label in `data/mod.str`, the two shell map lines in `data/ini/gamedata.ini`, the main menu video line in `data/ini/video.ini` and the 14 main menu entries left out; no entry lost or invented; the data stream (26,293 assets: the 064 stream minus the four logo assets, with three objects' values patched) and the 43 campaign maps unchanged; the skudef; the two 064 validators below pass; no predecessor name anywhere in this tree. |
| `python tools/split_release.py` | The release files in `build/release/`: the archive in 2,000,000,000-byte parts, the skudef, `SHA256SUMS`; proves that joining the parts gives back the archive (`reports/release-<version>.json`). |
| `python tools/validate_campaign_free_crawlers.py` | Earlier work: each free crawler power forbids only the crawler choice; every campaign map gives each human one free provider; no script action in the 43 maps can disable or revoke the powers. |
| `python tools/validate_ghost_models.py` | Every mod unit's formation ghost is a preview mesh (preview shader), never its body model, and every movable mod unit has a ghost state on its main draw (every GameObject and ghost mesh of the archive decompiled). |
| `python tools/validate_preview_uvs.py` | Earlier work: no formation ghost is drawn with the opaque FXFormation3 or samples an opaque texel of the stock FXFormation atlas (115 preview meshes decompiled; the atlas comes from the asset library). |
| `cd _Build/tools; python verify_zd_079.py` | The Zone Defender gate (1.0.2): the 079 unit is the 078 unit with only its `GameDependency` edited, and it equals the Zone Lancer's and Zone Enforcer's. |
| `cd _Build/tools; python verify_b42_077.py` | Earlier work: decompile-and-diff of the 17 changed assets (076 against 077), the stream and the archive. |
| `cd _Build/tools; python verify_gameplay.py` | Source-level roster checks: crawler menus, uplink gates, producer queues, free choices. |
| `cd _Build/tools; python verify_balance_066.py` | The silo and Growth Accelerator change: decompiles the shipped 065 and the new 066 objects and diffs the XML (only the attributes of `docs/BALANCE_CHANGES.md` changed), the three string entries, the stream and the archive. |
| `cd _Build/tools; python verify_b08_068.py` | Earlier work: decompile-and-diff of every touched object at module level (only the intended modules, weapons, animation states, icons and attributes changed; voice/sound lists intact), the two new weapons, the strings, the two Lua files, no `AirSupremacy` left anywhere, the archive. |
| `cd _Build/tools; python verify_m32_070.py` | Earlier work: 069 and 070 archives differ only in `data/mod.str`; stream byte-identical; exactly the logged labels changed, byte-exact elsewhere; no structure named. |
| `cd _Build/tools; python verify_b09_069.py` | Earlier work: decompile-and-diff of the Zone Lancer and Zone Enforcer (068 against 069): the only change is the inserted Zone Trooper jump `ParticleSysBone`s, each one the Zone Trooper uses in that state, on bones the skeletons have; exactly those two assets changed; nothing named `NODDisruption*` touched; archive entries. |
| `cd _Build/tools; python verify_b10_071.py` | Earlier work: decompile-and-diff of the five jump FX templates (070 against 071): only `SystemLifetime` (and the thrusters' `BurstDelay`) changed; no GameObject, weapon, string or AI asset differs; archive entries. |
| `python tools/tech_audit/run_audit.py <work>` | Re-runs the tech audit on the built stream over the stock streams (read-only from the game install). |
| `cd _Build/tools; python verify_warfactory_064.py` | 42 checks on the 064 data stream: the Nod War Factory in slot 4, the AI crawler-dispatch button hidden from human yards, the AI opening plans, GDI and Scrin sets unchanged. |

Run the validators with `python`, not `python -I`: the tools import their neighbours.

## The shared asset library (`ASSETS_ROOT`)

Some tools read files recovered from the original mods (stock TW manifests, the manifest reader, Firestorm gameplay
XML, two EA SDK files). They read them from the shared, cloned asset library at the repository root, never from the
recovery folders themselves:

- **Setting:** `ASSETS_ROOT` is the environment variable `TIBERIUM_NOON_ASSETS`; when it is not set it is
  `<repo>/_assets`. `_shared/asset_paths.py` is the only place that resolves it; every tool goes through it.
- **Layout:** `_assets/<source>/<path in that source>`, with one manifest per source in
  `_assets/MANIFEST/<source>.json.gz` (path, size, sha256, source path). `_assets` is git-ignored; the manifests are the
  record.
- **TW reads:** `resonance-unpacked/Unpack/tools/manifest.py`, `resonance-unpacked/Unpack/references/TW/*.manifest`,
  `kw-modsdk-2020/_CnC3_SDK/CnC3Xml/{GlobalData/LogicCommand.xml, NOD/Structures/NODDisruptionTower.xml}`, and for the
  unit-stats tool `firestorm-unpacked/source/streams/StableGameplay/`.
- **Refreshing a clone:** `python ../_shared/clone_assets.py <source>` (true byte copies, each verified by sha256; it stops
  when less than 40 GB would remain free). The release build itself reads no asset from the library.

## The authoring pipeline (`_Build/`)

The game data is authored as XML in `_Build/source` (entry point `_Build/source/mod.xml`) with the roster config
`_Build/roster.json`. Since the AI era, changes are made as incremental, verified patches of the compiled data stream:
a `build_*` tool edits the stream assets of the previous build, a `package_*` tool packs the archive, a `verify_*` tool
checks it. `_Build/tools/build_warfactory_064.py`, `package_warfactory_064.py` and `verify_warfactory_064.py` are the
latest complete example; `stream_io.py` reads and writes stream assets; `inventory.py`, `addon_io.py`,
`archive_utils.py` and `refpack.py` are the shared helpers; `compiler-built/`, `sage-built/` and `runner/` are the SAGE
toolchain (binaries are local only). The compiled streams of the last two builds are in `_Build/compile-112-064/`
and `_Build/compile-112-063/`; their archives in `_Build/ai-candidates/` (local only).

A data change for a future Tiberium Noon version: patch the stream (as above) into a new `compile-*` build, point
`ADDON` in `Rebuild_Tiberium_Noon.py` at it (pin it in `inputs/INPUTS.json`), raise `VERSION`, rebuild, verify.
Because the base archive is now merged, base files (campaign maps, interface, art) can be replaced the same way:
add the replacement to the data build, and the merge rule makes it win.

### Editing source objects safely

Some files in `_Build/source/assets` do not compile to the object the game ships (an earlier change found five that lost their voice and sound
lists). Every `build_*` tool therefore compares a control compile of the unedited source with the shipped stream and refuses an
edit whose control copy differs; such an object is rebased on the SageRecover decompile of the shipped copy first
(`author_b08_068.REBASE`). A decompiled object recompiles to the same decompiled XML, so a stock object can be overridden from its
decompile. Exception: Firestorm's `NODDisruptionTower` does not decompile at all.
