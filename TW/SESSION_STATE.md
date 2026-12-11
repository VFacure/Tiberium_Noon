# Tiberium Noon (TW) - session state

Notes kept as the work goes, so a restart loses nothing. Newest at the bottom.

## 2026-11-19

### Moves (OWNER AMENDMENT 2)

- 00:49 Moved everything of the predecessor addon folder (`Projects/<predecessor 1.12 addon>`) except its `.git` into `Projects/Tiberium_Noon/TW/`
  (same-drive rename, nothing copied, nothing deleted). Verified: 15,124 files, 12,842,670,360 bytes before and after,
  0 missing, 0 extra, 0 size differences, 300/300 SHA-256 sample equal. The old folder keeps only its `.git` and an empty
  build-folder shell (that shell was the working directory of the session doing the move, so it could not be renamed).
  No junctions or symlinks in the tree. Two names are one hard-linked file: `TW/<predecessor addon archive>.big` (now `TW/inputs/compile-112-064.big`) and
  `TW/_Build/ai-candidates/compile-112-064.big` (same file id), both moved, link intact.
- 00:50 Moved everything of `Projects/Firestorm Unpacked` except its `.git` into
  `Projects/Tiberium_Noon/_assets/Firestorm Unpacked/` (git-ignored, shared by both editions). 84,103 files,
  9,718,658,392 bytes, 42,368 of them hard-linked (hard links survive a same-drive rename, so no mirror broke).
  Verified against that repo's own index: all 53,552 tracked files present at the new location, 400/400 git blob hashes
  equal. Note: this folder holds very long paths (`work/partial-long-path-output/...`); the new location is 22 characters
  deeper, so tools reading it must use long-path-aware access (`\\?\` prefix) as before.
- 01:05 OWNER CORRECTION 2: the Unpacked folders stay untouched forever. Moved `Firestorm Unpacked` back to
  `Projects/Firestorm Unpacked` (same-drive rename of each top-level item back). Verified whole: 84,103 files,
  9,718,658,392 bytes, 42,368 hard links, `git status` clean, 400/400 git blob hashes equal.
- `Tiberium_Noon/_assets/` is the shared CLONED asset library (true byte copies, git-ignored). Layout agreed with
  The KW maintainer: `_assets/<slug>/<path relative to the source folder>`, manifests `_assets/MANIFEST/<slug>.json.gz`.
  TW reads it through `_shared/asset_paths.py` (env `TIBERIUM_NOON_ASSETS`, default `<repo>/_assets`).
  TW clones (mine): `firestorm-unpacked/source/streams/StableGameplay` (balance stats tool) and `kw-modsdk-2020`
  (two SDK XML files read by the gameplay validator). The KW maintainer cloned for TW: `resonance-unpacked/Unpack/tools/manifest.py`
  and `resonance-unpacked/Unpack/references/TW`.

### Root changes wanted (ask Star; root files are the KW maintainer's)

- Root `.gitignore`: the TW lines are fine as a floor; the real TW rules are in `TW/.gitignore`.

### Build, proof, deploy

- 00:53 Stage A: merge rule established (first-listed archive wins; evidence in `docs/MERGE_PLAN.md`). Inputs pinned in
  `inputs/INPUTS.json` (064 build `f3eef529...`, Firestorm 1.12 base `6eabbbff...`).
- 00:54 Built `build/Tiberium_Noon.big` 0.1.0: 7,332 entries, 3,048,724,739 B, sha256 `e715bd4d...4390`; skudef
  `50e21b2e...3567`. Round trip verified for every entry.
- Rebrand and scrub of the whole tree (`docs/FORK_PLAN.md` steps 3-4): 283 dead one-shot scripts dropped (kept in git history), the build folder is `_Build`, assets through `_shared/asset_paths.py`.
- 01:40 `tools/verify_merge.py`: 17/17 checks pass (`reports/verify-merge-0.1.0.json`). The data stream holds 26,297
  assets (an earlier note said 26,279; the stream is byte-identical to the 064 build either way).
- 01:43 Deployed side by side to `Documents/.../Mods/Tiberium_Noon` (new folder, game closed), hashes equal to the
  build; the previous mod folder untouched (`reports/deployment-0.1.0.json`). Rollback: delete the new folder.
- Commits in the shared repo, TW paths only: source, `_Build`, `_Balance`; docs and tools next.

### 0.1.1: stock main menu

- Investigation and decisions: `docs/MAIN_MENU_REVERT.md`. `Rebuild_Tiberium_Noon.py` no longer ships the base's
  `data/aptui/mainmenu.*` (5) and `data/maps/official/fs_mainmenu_shellmap/*` (9) and points `gamedata.ini` back at the stock
  shell map (`Maps\ShellMap1\ShellMap1.map`, `Assault.map`, read from the game's own patch9 file).
- Built `build/Tiberium_Noon.big` 0.1.1: 7,318 entries, 3,030,569,146 B, sha256 `1355e1ec...13d1`. A diff of the 0.1.0 and 0.1.1
  build reports: 14 entries removed, `data/ini/gamedata.ini` and `data/mod.str` changed, nothing else, order kept.
  `tools/verify_merge.py` expects exactly that (`reports/verify-merge-0.1.1.json`).

### Still open

- Owner's live test (`docs/TESTING.md`). Release: Star, after the test (split upload, the archive is over 2 GiB).
- 01:55 Clone `firestorm-unpacked` done (18,520 files, 1,140,399,996 B, each copy sha256-verified, no links).
  Proof that clones and originals give the same results: `reports/assets-equivalence-0.1.0.json`.

### 0.1.2: stock logo and stock background video

- Live boot of stock and of 0.1.1 side by side: planet, Tutorial button, teal buttons and hex frames are stock TW. The two real
  differences were the logo (stream assets `MainMenuLogo*` pointing at `OnDemandTexture:FS_MainMenu`) and the background
  (`data/ini/video.ini` `Video MainMenu` `Filename = NONE`). Details: `docs/MAIN_MENU_REVERT.md`.
- Built `compile-112-065` (`_Build/tools/build_menu_065.py`, report `_Build/reports/build-menu-065.json`, sha `49df93c8...4991`), pinned it
  in `inputs/INPUTS.json` (hard-linked to `_Build/ai-candidates/compile-112-065.big`), `Rebuild_Tiberium_Noon.py` 0.1.2 also restores
  the main menu video line.
- Built `build/Tiberium_Noon.big` 0.1.2: 7,318 entries, 3,030,567,758 B, sha256 `354803f4...6253a`. `tools/verify_merge.py`: 24/24.
- Deployed to `Documents/.../Mods/Tiberium_Noon` (game closed, hashes equal); the previous 0.1.1 is now the one rollback in
  `Tiberium_Noon_Rollback` (the 0.1.0 files there, 3,048,724,739 B + 41 B, were removed). Live boot of the installed copy: stock menu.
  Screenshots: `reports/live-0.1.2/`.

### 0.1.3: silo and Growth Accelerator balance

- Values, before/after and the notes (core-upgrade reading, the Growth Accelerator is `AlienSporePod`/"Terraforming Nexus"): `docs/BALANCE_CHANGES.md`.
- The shipped objects are not the crawler compile's copies (`merge-balance-r6-053.json` `left_as_052`), so `_Build/tools/build_balance_066.py` patches them in place
  (offsets asserted; `ActiveBody` exists twice in the object, both `MaxHealth` copies set); strings edited in `data/mod.str`; source XML and
  `progression-strings-037.json` carry the same values. Proof: `_Build/tools/verify_balance_066.py` (decompile and diff), report
  `_Build/reports/verify-balance-066.json`.
- `compile-112-066` sha `0f1b4481...f375`, pinned in `inputs/INPUTS.json` (hard-linked to `_Build/ai-candidates/compile-112-066.big`).
- Built `build/Tiberium_Noon.big` 0.1.3: 7,318 entries, 3,030,567,757 B, sha256 `c7a3a9ad...f109`. `tools/verify_merge.py`: 26/26.
- Deployed to `Documents/.../Mods/Tiberium_Noon` (game closed, hashes equal); 0.1.2 is now the one rollback in `Tiberium_Noon_Rollback` (the 0.1.1 files
  there, 3,030,569,146 B + 41 B, removed). Live boot of the installed copy: stock main menu, new stream loads. Not checked in a skirmish.
- Cleanup (plan listed first, only these paths): `_Build/compile-112-066-control/` 743,941,016 B (control compile of the unedited source, used by the abandoned
  recompile route) and the abandoned recompile output in `_Build/compile-112-066/` (`mod_crawler*`, `stringhashes*`, `build.log`, `mod.version`; 744,... MB
  in all; `release-root/` kept). Freed 1,487,882,024 B. `_Build/ai-candidates/compile-112-063.big` was deleted by mistake in the same pass (it was on the plan as
  superseded, but `verify_warfactory_064.py` compares 064 against it); it was rebuilt byte for byte with `_Build/tools/restore_063.py` (064 archive with the 063
  `data/mod.*` and `data/mod_l.*` from `compile-112-063/release-root`; sha256 `85bbc721...06be` equals `package-warfactory-064.json` `previous_sha256`) and is kept.
  Kept: `compile-112-063.big` (064 validator), `compile-112-064.big` (pinned input, the owner's play-tested release), `compile-112-065.big` (rollback input).

### 0.1.4: crawler queues, AI opening silos, tech audit

- What changed and why: `docs/CRAWLERS_AND_SILOS_B07.md`, `docs/TECH_AUDIT.md` (audit data `reports/b07/tech-audit.json`, scripts `tools/tech_audit/`).
- `compile-112-067`: incremental merge of exactly nine assets into the shipped 066 stream (new compile vs control compile of the same source;
  each control copy equals the shipped 066 copy) plus the `data/mod.str` text edits; sha `d655b680...c824`, pinned in `inputs/INPUTS.json`.
  Proof `_Build/tools/verify_b07_067.py`: 17/17.
- Built `build/Tiberium_Noon.big` 0.1.4: 3,030,570,540 B, sha256 `90d33d7b...42b1`. `tools/verify_merge.py`: 28/28.
- Deployed with `tools/deploy.py` (game closed, hashes equal, `reports/deployment-0.1.4.json`); 0.1.3 is the one rollback in `Tiberium_Noon_Rollback`
  (the 0.1.2 files there removed, 3,030,567,799 B freed).
- Live: booted the installed mod and played a skirmish; the GDI AI's two opening silos were seen paying +80 (`reports/b07/`). The game then
  closed itself about 18 s after each launch with no input (orderly quit, no crash log); the owner then needed the PC, so the rest of the live
  checks are PENDING LIVE TEST (`docs/TESTING.md` items 8-10). Live helpers: `tools/live/`.

### 0.1.5, in progress (resumed 19:31)

- Work folder: decompiled 067 stream of the relevant types via SageRecover (`$TEMP/claude/b08/x067`, scratch). Mini compiles with
  `tools/runner/TwBuild.exe <mod.xml> <out> mod.manifest,<baseline manifest>` take 2 s; a decompiled base object recompiles to the
  same decompiled XML (only an empty `EvaEventPromotedOwner=""` drops on the Phantom), so stock units can be overridden from the
  decompile and proven by decompile-and-diff.
- Air Supremacy was NOT inert: Lua `OnGDIAirSupremacyPurchased` (scripts.lua, event `OnAirSupremacyUpgraded` = USER_2+USER_5 in
  scriptevents.xml) granted `Upgrade_AirSupremacyLevelup` (LevelUpUpgrade +1, cap 4). Removal covers the Lua, the event lists, the
  three upgrade templates, the purchase command, the Airfield button and module, the button store, strings.
- Zone Defender already has the Zone Trooper's jump jets (same squad/member modules, same command set). Lancer and Enforcer do not.
- Built `compile-112-068` (`author_b08_068.py` + `jumpjets_b08.py` -> TwBuild compile -> `build_b08_068.py`): 22 source assets changed,
  20 stock objects overridden, 3 new, 4 Air Supremacy assets removed, 26,247 untouched assets byte-identical; sha `14d1edfd...5b3c`.
  `verify_b08_068.py` 56/56. Five source files had lost their voice/sound lists vs the shipped objects; rebased (DECISIONS.md).
- The Disruption Tower could not be edited: Firestorm's tower does not decompile (SageRecover throws); its text no longer claims the
  tech; open point in DECISIONS.md.
- Tech audit re-run (`tools/tech_audit/run_audit.py`): proposal units zero mismatches; coverage analyzer: every proposal unit at 2+.
- Built `build/Tiberium_Noon.big` 0.1.5: 3,030,363,312 B, sha256 `3707244e...c698`. `tools/verify_merge.py`: 30/30.
- Deployed with `tools/deploy.py` (game closed, hashes equal, `reports/deployment-0.1.5.json`); 0.1.4 is the one rollback.
- Live checks PENDING LIVE TEST (`docs/TESTING.md` items 11-14).

### 0.1.6, the TW maintainer, 2026-11-20

- Scope: Jump Jet fumes only. The Disruption Tower part of earlier work was withdrawn by the owner (leave the tower as it is); nothing
  of the tower was edited at any point.
- Lancer and Enforcer draws get the stock Zone Trooper jump particle systems (trail `GDIZTJumpTrailFire` + `GDIZTJumpTrailSmoke`
  on `B_SPINE2`; thruster FX on `T_BACKPACK` / `FXJUMPJET01`), `docs/JUMP_JET_FUMES.md`. Full compile: `tools/runner/TwBuild.exe
  source/mod.xml <out> mod.manifest,baseline/data/mod.manifest` (2-5 min); the control compile of the unedited source equals
  `compile-112-068` asset for asset.
- `compile-112-069` (`build_b09_069.py`): 2 assets changed, 26,290 byte-identical, sha `f9b9fd40...2eff`. `verify_b09_069.py` 27/27.
- Built `build/Tiberium_Noon.big` 0.1.6: 3,030,364,448 B, sha256 `eccb34a8...ba26`.
- Live check PENDING LIVE TEST (`docs/TESTING.md` item 15).

## 2026-11-20: TW 0.1.7

- Localisation sweep applied to `data/mod.str` only (64 labels), data build `compile-112-070`; owner decisions of 2026-11-20 as overrides in `_Build/tools/author_m32_070.py`. Effects found in the decompiled modded stream: Retribution Storm = the four units its tooltip named; Ion EMP Storm adds Phantasm; Blink Packs also Explorer and Reaver; Corrosive Ichor adds Ichor Irradiator; Planetary Devastation six units. Battle Drones: units named, the three buildings written as "GDI structures" (decision 3 over decision 1).
- Dead techs (Channeling Network, Plasma Disc, Composite Armor, Laser Capacitor, Confessor): `_shared/docs/BROKEN_TECHS.md`, text unchanged.
- verify_m32_070 20/20, verify_merge 34/34, tech audit rerun: no tech-text mismatch. Deployed 0.1.7 (rollback 0.1.6). Owner test: read the tooltips in game.

## 2026-11-20: TW 0.1.8

- Jump-jet fumes for the whole flight. Cause: the stock airborne FX run out (`GDIZTJumpTrail*` SystemLifetime 45 frames; `GDIZTFire*` 1 frame).
  Fix: the five templates overridden by id (SystemLifetime 270; thrusters BurstDelay 8), so every jumping unit gets it; no GameObject, no AI
  touched. Docs `docs/JUMP_JET_FUMES.md` (with the KW recipe for the KW maintainer).
- `compile-112-071` (`author_b10_071.py` -> TwBuild mini compile -> `build_b10_071.py`): 5 assets changed, 26,287 byte-identical, sha `136bdd7a...2306`.
  Decompile floats round by 1 bit on recompile; the build restores the shipped bytes there. `verify_b10_071.py` 31/31.
- `build/Tiberium_Noon.big` 0.1.8: 3,030,365,152 B, sha256 `aa720ef3...c08f30`. Live check: OWNER TEST (`docs/TESTING.md` item 16).

## 2026-11-21: TW 0.1.9, the owner's tweak lists

Working notes (scratch work in `%TEMP%/claude/b12`: `x071` = SageRecover decompile of the shipped 071 stream, `dstock` = stock
1.0-1.9 static streams, `merged` = stock overlaid by 071, `index.py`/`queues.py`/`gating.py` = queue and prerequisite dumps).

Objects found (TW names):
- Dropship Bay = `GDICDMTower`/`GDICDMTower2` (`GDIDropshipBayCommandSet`), `NODCDMTower`/`2` (`NODDropshipBayCommandSet`); neutral `CDMTower`.
- Defensive Crawler = `FSC_<F>DefensiveCrawler_Deployed` + AI copy `FR_AI_FSC_<F>DefensiveCrawler_Deployed` (one command set each).
- Nod War Factory = `NODDropZone`; the Nod hub (Reclamator Hub counterpart, "Redeemer Hub") = `NODWarmechFacility` ("Warmech Facility").
- GDI hub = `GDIReclamatorHub`. Scrin "Mobile Warp Chamber" = `AlienMobileWarpBeacon`.
- "Mammoth Mk IV" = `FSC_GDIMammothTank_EP1` (Mammoth Tank MK.II; delivered by `FSC_SpecialPowerGDIRainingMammoths`); Eiffel = `FSC_NODEiffel`
  (power `FSC_SpecialPowerNODDrillerPodSummonEiffel`). Mantis: ground = `FSC_NODMantis`, aerial duplicate to delete = `NODMantis`.
- Zone Defender squad needs `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` (crawler uplink), so the Barracks entry is dead without a crawler.
- KW Combat Support Airfield = KW `GDIAirSupport` (ZOCOM/SteelTalons copies) and `NodAirSupport` ("Air Support Tower"): rearm-only pads,
  KW-only models `GBAIRSUPPRT*` (recovered XML in `KW/_Build/kw-subfaction-recovered/GameObject/*AirSupport.xml`).
- Skirmish load screen: the Firestorm base ships `data/aptui/loadscreen.*` (+ `aptsource/loadscreen.swf`); stock is patch5 `loadscreen_5.*`.

## 2026-11-21: TW 0.1.9

- The owner's tweak lists: `docs/BALANCE_0.1.10.md` (every before/after and call), `docs/QUEUE_ORDER.md` (master order, 40 rewritten queues), `tools/validate_queue_order.py`.
- Authoring `_Build/tools/author_b12_072.py` (+ `_queues`, `_misc`, `run_b12_072.py`, `b12_lib.py`, `queue_master.py`; reset with `b12_reset.sh`; needs the scratch decompile 'merged' of the 071 stream, `%TEMP%/claude/b12`);
  every edited asset rebased on the shipped decompile. `build_b12_072.py`: one compile (77 s), incremental merge: 70 changed, 8 override, 2 new, 6 removed, 26,208 byte-identical; one typed AI reference restored to the shipped type hash. `verify_b12_072.py` 108/108.
- `compile-112-072` sha `87e60a3c...` pinned; `build/Tiberium_Noon.big` 0.1.9 sha `87e60a3c...`, 3,024,851,124 B. Loading screen: Rebuild no longer ships `data/aptui/loadscreen.*`.
- Not done: item 6, the Combat Support Airfields (DECISIONS.md). Item 8 checked: TW already spawns both silos.
- Owner test: queues and buttons on all crawlers/bays/hubs, Defender/Lancer damage, mission names, loading screen.

## 2026-11-21: TW 0.1.10, the Combat Support Airfields

- `_Build/tools/port_kw_airfield_073.py`: KW streams from the install, closure of `GDIAirSupport`/`NODAirSupport` (+ commands, command sets, XP, portraits), type-hash
  classification (byte copy vs recompile), KW SageRecover decompile, TW conversions (model type prefix, renamed portrait atlases, Nod select sound substitute, XP subfaction
  targets), the byte-copy reference stream `_assets/kw-airfield/bin`, mod.xml includes into `_assets/kw-airfield/tw`, the Support Crawler command sets. All KW files stay in the
  git-ignored `_assets/kw-airfield`.
- `build_b13_073.py` (control = compile-112-072): 4 changed, 255 compiled + 66 byte-copied appended, 26,284 byte-identical, every reference resolves. `verify_b13_073.py` 39/39.
  First compile found the model names typed wrong (decompile leaves out `W3DContainer:`); fixed in the convert step, second compile clean.
- `build/Tiberium_Noon.big` 0.1.10 sha `06105b87...`, 3,032,100,040 B. Owner test: TESTING items 17-18.

## 2026-11-22 -> TW 0.1.11

- Six spells restored: `_Build/tools/author_c45_074.py`, `build_c45_074.py`, `verify_c45_074.py`; data build `compile-112-074`; release `build/Tiberium_Noon.big` f8f89fd8..., verify_merge 42/42, deployed (rollback 0.1.10). `verify_merge.py` and `verify_gameplay.py` brought up to date (they had not been given earlier work). Owner test pending: `_shared/docs/SPELL_PARITY.md`.

## 2026-11-22 -> TW 0.1.13

- Crash at skirmish start ("Odyssey"): the merged stream had 683 forward references (incremental builds appended NEW assets after their importers); the game loads them as NULL. The Nod AI's random opening Support Crawler set's 20th command (`Command_ConstructNODAirSupport`, earlier work) was NULL and the AI build-list walk (`cnc3game.dat` 0x657BE4) dereferenced it. Not map-specific.
- Fix: `_Build/tools/stream_order.py` (dependency order; no-op on compiled streams), `build_c47_076.py` (075 reordered, every asset byte-identical, 0 forward refs). `verify_merge.py` now fails on any forward reference (46/46). Release 0.1.13 sha c2106f49..., deployed (rollback 0.1.12).
- **Every future incremental build must call `stream_order.dependency_order` before writing.** Re-test the airfields, ground Mantis, Nod EP plating, Zone Trooper railgun, Paladin overkill (NULL before). Doc: `_shared/docs/C47_ODYSSEY_CRASH.md`.

## 2026-11-22 -> TW 0.1.14

- Owner order: drop `[FS] ` from the map names and bring back the stock maps Firestorm hid. Cause: the base's `data/mapmetadata.*` has the same path as the stock stream (`MP/1.9/patch9.big`), so the stock `MapMetaData:Multiplayer` (25 skirmish maps) was never read; the base's `TheMapCache` carried the `[FS] ` names as literal strings (none in `mod.str`).
- Fix, no data compile: `tools/map_metadata.py` (called by `Rebuild_Tiberium_Noon.py`): names rewritten at the same length (` (FS)` suffix for the 8 that equal a stock name), stock asset appended from the game folder (`TN_TW_GAME`, pinned SHA-256, never stored in the repo). `tools/validate_maps.py` + `reports/validate-maps.json` (76 Firestorm + 30 stock names, no `[FS]`, no duplicates); `verify_merge.py` updated (47 checks). Doc `docs/MAPS.md`.
- Offline only: the owner must confirm in the game that the skirmish list shows the stock maps and the new names.

## 2026-11-22 -> TW 0.1.15

- Owner correction to earlier work: a stock map with a Firestorm revamp is not restored, and the Firestorm map keeps its plain name (no ` (FS)`). `map_metadata.STOCK_REVAMPED` (13 maps: the 8 name pairs, plus 5 found by start positions/size: Black5, Black9, Will1, Bender, 4-player Chuck1; table with evidence in `docs/MAPS.md`) is cut out of the appended stock asset's record array. 12 vanilla-exclusive stock maps are listed. `validate_maps.py` fails on `[FS]`, `(FS)`, a listed stock map matching a Firestorm map, duplicates. verify_merge 47/47. Offline only.

## 2026-11-30 -> TW 0.1.16

- Owner reports: in campaign the unused free crawler powers turn off after the first objective; the Wolf's formation ghost is a
  huge red sheet (and some other units' too). Both causes found and fixed; `docs/B42_CAMPAIGN_CRAWLERS_AND_GHOSTS.md`.
- Item 1: the seven free-choice templates forbade `Upgrade_FR_CampaignAIBlocked` besides the choice. Every campaign map places an
  `FR_CampaignAIBlocker` per AI player, and four missions hand an AI player or its default team to the human (GDI 1-1 and 1-2,
  Nod 3-2, Nod 4-5), so the human inherited the blocker. Now they forbid only `Upgrade_FSC_FreeCrawlerChosen`.
  `tools/validate_campaign_free_crawlers.py` (43 maps, every action that could disable the powers): pass; fails on 076.
- Item 2: ten preview meshes sampled opaque texels of the FXFormation atlas (skin UVs, or Firestorm's opaque FXFormation3):
  Wolf, Stealth Tank EP1 (2 meshes), Indra, Raider Tank EP1, Colossus, Devil's Tongue, Enlightened squad, Purifier part, Terror
  Drone. UVs regenerated to the stock convention (channel 0 in the tint swatch, channel 1 planar), FXFormation3 -> FXFormation.
  `tools/validate_preview_uvs.py` (115 preview meshes decompiled, alpha of the stock atlas from the asset library): 96/96 pass;
  fails on 076 on exactly these ten. The atlas was added to `_shared/clone_assets.py` (resonance-unpacked) and cloned.
- `compile-112-077` (`author_b42_077.py` -> `build_b42_077.py`): 17 assets changed, 26,594 byte-identical, sha `ab6d2ce3...`.
  `verify_b42_077.py` 31/31 (SageRecover reads a mesh's AABTree tail past its data, so the tree is left out of the diff).
- Stale checks updated: `verify_gameplay.py` asserted the bug (free powers forbidding the blocker); `verify_merge.py` knows an earlier change's
  assets and the 077 input record.
- `build/Tiberium_Noon.big` 0.1.16 sha `254a03ad...`, 3,032,128,462 B. KW: the KW maintainer's the earlier mirrors both items (same causes to look
  for: the blocker in the KW free templates; preview meshes off the FXFormation swatch).

## 2026-11-30 -> TW 1.0

- Owner order: Tiberium Noon 1.0 stable, both editions. TW: `VERSION = '1.0'` (the in-game label reads *Tiberium Noon V1.0*;
  the skudef carries no version), no data change (input still `compile-112-077`). `CHANGELOG.md` (new, 1.0 since the fork),
  README status, STATUS.json, RELEASE_FILES.md (1.0 hashes and sizes).
- `build/Tiberium_Noon.big` 1.0: 3,032,128,459 B, sha256 `645ffe6d...8643`. verify_merge, validate_maps,
  validate_campaign_free_crawlers, validate_preview_uvs, verify_gameplay pass.
- `tools/split_release.py` (new): `build/release/` holds `Tiberium_Noon_TW.big.part001` (2,000,000,000 B) and `.part002`
  (1,032,128,459 B), `Tiberium_Noon_TW.skudef`, `SHA256SUMS`; the join reproduces the archive (`reports/release-1.0.json`).
- KW release copies: already in `KW/build/release/` from the KW 1.0 build (1,415,660,486 B, under 2 GiB), hashes re-checked.

## 2026-11-30 -> TW 1.0.1: formation ghosts drawn with body models

- Owner report: the Hunter Tank's formation ghost is a red sheet. Cause: its ghost state names the body model. A scan of the
  whole archive (every GameObject and ghost mesh decompiled) found 40 mod units with the same cause: body models, mod `_FP`
  meshes drawn with the unit shader (Objects*.fx), or no ghost state on the main draw. Stock previews carry tangents too, so the
  test is the shader. `docs/FORMATION_GHOSTS.md`.
- Each ghost points at the stock preview of the nearest stock unit (Predator, Mammoth, Juggernaut, Pitbull, Orca, Hammerhead,
  the two MCVs, Avatar, Raider Tank, Flame Tank, Venom, Vertigo); the Underminer's radar draw ghosts FXINVISBONE.
- `compile-112-078` (`author_ghosts_078.py` -> `build_ghosts_078.py`): 40 units changed, 26,576 assets byte-identical, every gained
  reference equal to the stock unit's, sha `b5768f61...`; reproducible from source (change markers derived from content).
  `verify_ghosts_078.py` 42/42. New `tools/validate_ghost_models.py`: fails 41 on 1.0, passes on 1.0.1.
- `build/Tiberium_Noon.big` 1.0.1: 3,032,130,617 B, sha `0efbdc2e...`. The KW edition's own validator passes (0 body models as
  ghost); its check reads source meshes by vertex format, so the shader check may be worth running on KW too.

## 2026-12-11

- 1.0.2: the Zone Defenders need the Orbital Command Uplink (Defensive) like the Zone Lancers and Enforcers (owner's call), in
  data build `compile-112-079` (`docs/ZONE_DEFENDER_GATE.md`). author/build/verify_zd_079: the control compile equals the shipped
  078 bytes; only `GameObject:GDIZoneDefenderSquad` changed (26,610 assets byte-identical, no reference gained or lost); verify
  4/4. verify_merge 52/52 (verify_gameplay now asserts the Defender's gate equals the Lancer's and Enforcer's);
  validate_campaign_free_crawlers, validate_ghost_models and validate_preview_uvs pass. split_release and deploy now read the
  versioned skudef name (`Tiberium Noon_<version>.skudef`) from `build/SHA256SUMS`. Deployed with 1.0.1 as the rollback. The
  KW edition already gated the unit this way; `KW/tools/validate_zone_defender_gate.py` checks its source and compiled stream.
