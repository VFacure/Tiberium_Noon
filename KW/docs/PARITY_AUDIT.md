# Tiberium Noon parity audit

Date: 2026-11-15. Auditor: the KW maintainer. Investigation only: no build, deployed file or source was changed.

Subject: the deployed `Tiberium_Noon.big` (`compile-ai-061`, SHA-256 `da377392...86f04`, 1,415,419,913 bytes). The project copy and the copy in `Documents\Command & Conquer 3 Kane's Wrath\Mods\Tiberium_Noon` are byte-identical.
Ground truth: the TW addon `Tiberium_Noon_TW.big` (`compile-112-057`) on top of `Firestorm_1.12.big`.

Owner's report: the UI overhaul is missing (GDI HUD is blue), no Uplink techs, no Armed construction techs, no full roster, no backported Firestorm units, "did someone compile from a terribly old version?".

## Short answer

**The gameplay data is not old and is not missing.** Read directly out of the deployed BIG, the compiled FR stream matches the TW 057 build everywhere I measured:

| Check (compiled BIG vs compiled TW 057 + Firestorm 1.12) | Result |
|---|---|
| Every GameObject of Firestorm base and TW addon exists in FR | 1,721 of 1,721 (all 1,387 Firestorm-native, all 283 `FSC_*`) |
| Every asset name of every type (GameObject, LogicCommandSet, LogicCommand, UpgradeTemplate, SpecialPower, ButtonSingleStateData, ModifierList, Image...) | 0 missing; only 18 non-gameplay items absent (6 `StaticGameLOD`, 5 `MP3MusicTrack`, 4 `AudioFileMP3Passthrough`, `OnDemandTexture:FS_MainMenu`, the two button-template stores) |
| Command-queue contents (order and entries) of all 246 Firestorm/TW LogicCommandSets | 246 identical, 0 different |
| GameObject to CommandSet binding (u32 at payload offset 168) | 1,721 identical to TW; the only 2 differences are the FR-only AI controllers (`FR_AIControllerGDI/NOD`) |
| Image / texture / mapped-image assets from Firestorm and TW (1,993) | 1,992 present; 1,954 byte-identical payloads; 38 differ, all `Texture:` assets (unit skins re-encoded for KW and 5 `PackedImages_*` HUD atlases); the one absent is the main menu, by design |

Provenance is sound: earlier work (commit dfa07031) was a three-way merge per file, not a wholesale overwrite. `_Build/source/assets` has 7,653 assets against TW's 7,659; the six TW-only ones are the TW deployment pods, replaced by KW equivalents in `kw-converted`. 7,521 are byte-identical, 132 differ (KW-specific MCVs, yards, delivery crawlers, beacons, plus the earlier KW edits).

**What is really different from the TW addon is the user interface**, and that is a real, still-open gap (item 1). The Uplink and Armed (Weaponized) techs, the roster and the backported units are present in the compiled build; they sit in places that are reachable only after a specific sequence, or they are hidden by something I could not see without running the game (items 2 to 4).

## 1. UI overhaul. Verdict: PARTIALLY MISSING (unfinished port, not by design for the in-game HUD)

What the TW addon has: the addon itself ships no UI. Its Firestorm 1.12 base mod supplies 280 `data/aptui` assets (35 `.swf` sources, all windows) and 344 `.tga` in the BIG. The gold GDI look (`towgdi_*.swf`, shell, loading screens, main menu, tactical HUD) is the base mod's. The TW playertemplate colours GDI gold (`PreferredColor = R:230 G:125 B:0`), identical to Firestorm.

What FR carries (verified in the BIG):
- 9 HUD windows, KW-compiled: `standardcommandbutton`, `tacticalhud`, `tacticalhudbuildqueuepage`, `tacticalhudcommandmodebar`, `tacticalhudcommoncommandbar`, `tacticalhudmaincommandbar`, `tacticalhudradar`, `tacticalhudselectiondetails`, `tacticalplayerpowercommandbutton`. All differ in bytes from Firestorm's (KW layout) and sizes agree except radar (4.35 MB vs 2.25 MB) and selection details.
- No shell UI: no main menu, loading screen, mission select, options, pause or hotkeys windows. README: "front end and main menu stay stock KW" (BY DESIGN).
- `playertemplate.ini` carries the Firestorm colours (GDI gold, Nod red, Scrin purple). So team and radar colours are as designed.
- The gold artwork that exists is limited to icons and panels: `reports/gdi-button-art-056-deployment.json` states `interface_files: standardcommandbutton, tacticalplayerpowercommandbutton`, `gold_artwork_only: true`, `live_tested: false`; the README says "GDI selection-panel atlas uses gold Firestorm artwork in the KW GDI rectangle, while KW geometry is preserved".
- `reports/nov08-audio-hud-investigation.json`: "the actual blue backgrounds have not been conclusively mapped" (also: zero regions copied for `tacticalhudplayerpowersbar`, 20 selection-details geometries skipped). Nothing later maps them. No later report closes this.

Conclusion: the control-bar and selection backgrounds stay KW stock blue; only icon and panel art was recoloured. The owner's "Blue GDI" is exactly what the port's own notes predict. This is a genuine gap, not a regression. The README and the stage line `crawler_hud_eva_user_test_pending` describe it as unverified, but never state that the blue backgrounds remain.

What I could not determine: which atlas or window in the KW stock aptui carries the blue background (needs a screenshot plus a region map), and whether the gold regions applied in 056 are visible at all.

## 2. Uplink techs and Armed (Weaponized) construction techs. Verdict: PRESENT BUT NOT VISIBLE (reachable only through a deployed crawler)

TW addon: the Defensive, Offensive and Support Uplinks (`Command_FSC_GDIOrbitalCommandUplink_Infantry/Vehicle/Aircraft`, Nod `Command_FSC_NODSubterraneanOperationsUplink_*`) and the Weaponized techs (`Command_FSC_{GDI,NOD}Weaponized{Defensive,Offensive,Support}Crawlers`) are buttons in the crawler command sets, not in the construction yard.

Deployed FR build (compiled queue contents, identical to TW):

| Command set | Entries | Uplink | Weaponized |
|---|---|---|---|
| `FSC_GDIOffensiveCrawler_DeployedCommandSet` | 25 | `...OrbitalCommandUplink_Vehicle` (#22) | `...WeaponizedOffensiveCrawlers` (#21) |
| `FSC_GDIDefensiveCrawler_DeployedCommandSet` | 25 | `..._Infantry` (#22) | `...WeaponizedDefensiveCrawlers` (#21) |
| `FSC_GDISupportCrawler_StructureVehicle/AircraftCommandSet` | 25 / ... | `..._Aircraft` | `...WeaponizedSupportCrawlers` |
| Nod equivalents (6 sets) | | `...SubterraneanOperationsUplink_*` | `...NODWeaponized*Crawlers` |
| `FR_AI_FSC_*` (6 AI-only sets) | | present | present |

Related build state: `GDIConstructionYardCommandSet` has 30 entries (Space Command Uplink structure, Advanced Lab, the three Firestorm structures, `Command_FR_OpeningCrawlerGDI`). `GDIMCVCommandSet` has Unpack, Stop and the three free crawlers.

Why the owner may not see them:
1. The crawler must be chosen (free choice at the MCV, or `Command_FR_OpeningCrawlerGDI` at the yard), delivered and **unpacked**; the packed crawler's set is only `Stop`, `AttackMove`, `UnPackUniCrawler`. The uplink/weaponized buttons appear only on the deployed crawler.
2. They are the 21st and 22nd of 25 buttons. If the KW command bar shows fewer slots than the Firestorm bar, the tail (including Pack, uplink and weaponize) would be hidden. I could not test this offline. The HUD asset counts (73 geometries in the main command bar) and the byte size (582,840) match Firestorm's, which argues against it, but it is not proof.
3. The owner crashed on the GDI Offensive Crawler. An earlier change fixed that in 061 (committed 18:03, deployed 18:02 build). If the owner's session was before that fix, the crawler never got delivered.

No evidence of a defect in the data. Live check needed.

## 3. Full unit roster. Verdict: PRESENT in data; "not visible" is UNCLEAR (needs the live check from item 2)

Buildable lists, identical in FR and TW 057 (compiled tables):

| Structure | Entries | Notes |
|---|---|---|
| `GDIConstructionYardCommandSet` | 30 | includes the Firestorm structures (Arbalest, Arbiter, Avalanche) |
| `NODConstructionYardCommandSet` | 31 | |
| `GDIBarracksCommandSet` | 17 | Zone Enforcer and Zone Lancer added |
| `GDIWarFactoryCommandSet` | 26 | Bulldog, Hunter Tank, Mammoth Tank, Mastodon, Sheppard, Shockwave, Wolf |
| `GDIAirTowerCommandSet` | 18 | Arcus, Hammerhead, Hurricane, Orca, Paladin added |
| Offensive crawler deployed | 25 | vehicles + Weaponized + Uplink + Pack |
| Defensive crawler deployed | 25 | infantry + Rhino/Thunderhead, Titan, Armadillo, Disruptor, Orca Battle Fortress |
| Support crawler vehicle/aircraft forms | 25 / ... | |

Distinct buildable-construct commands across all queues: GDI 92, Nod 64, Scrin 72 (241 construct-type commands, 646 distinct commands in all queues). Total GameObjects: FR 2,333 against 1,721 TW-effective; the extra 612 are KW-native and FR-only objects (AI controllers, mission/mode glue, KW subfaction aliases).

The roster is split by design across the yard, ordinary factories and the three crawler types; much of it is gated behind the crawler uplinks (the owner's "keep the uplink as the gate"). A player who has not got a deployed crawler and its uplink sees a reduced roster. That is TW behaviour too.

Differences by design: Nod Drop Zone no longer buildable; imported Resonance Titan retired from queues (112-004); KW start (deployed yard, drop-pod animation, MCV choices) differs from TW (`Command_FR_OpeningCrawlerGDI`); the Support/aircraft queues obey `Support` uplink. No entry is missing or extra against TW 057.

The KW-specific yard and MCV files that an earlier change left alone (`GDIMCV`, `NODMCV`, `AlienMCV`, the three Construction Yards, the Delivery crawlers, the Deployment Pod Beacons) compile with the Firestorm queues (bindings verified above).

## 4. Backported Firestorm units. Verdict: PRESENT

All 1,387 Firestorm-native GameObjects and all 283 `FSC_*` objects exist in the deployed BIG. Every unit command (241 construct-type commands) resolves, and `reports/presentation-validation.json` reports 117 normal-roster objects, 6,085 image identities, 8,797 labels, 0 missing text, 0 missing images (static check; no live visual check performed).
`FSC_*` count: 283 in both builds. 0 gaps found. The 38 differing textures are KW re-encodings of unit skins.

## 5. Which content is the owner actually running? Verdict: loaded as designed, per every file I can read

- Mod folder: `Documents\Command & Conquer 3 Kane's Wrath\Mods\Tiberium_Noon` contains `Tiberium_Noon.skudef` (`mod-game 1.2`, `add-big Tiberium_Noon.big`), the big (hash identical to Projects) and docs. It loads on the 1.2 base.
- KW install: `D:\SteamLibrary\steamapps\common\Command and Conquer 3 - Kane's Wrath`. `CNC3EP1_english_1.2.SkuDef` is the stock configuration (restored 3 Nov 2026: Core/Meta/Lang/Audio/RetailExe/Movies, no `4KMod`, no `Patch103`). The leftover `CNC3EP1_english_1.3.SkuDef` still references `4KMod\config.txt` (a loose search path plus `tgaoverride`) and `Patch103` (102Scripts.big, 102texturefix.big, map packs). It is only used if the game is started on 1.3; the mod's skudef says 1.2. The `4KMod` folder only contains the texture search path and the skins switch tool.
- `Documents\Command & Conquer 3 Kanes Wrath` (no apostrophe) holds only Profiles with steam_autocloud; there is no log of any kind in either Documents folder, so I have no engine or mod-launch log to read. I could not find a crash or load trace for the latest sessions.
- KWEngine/KWD3D12/Minimap/Zoom do not touch data (hook DLLs only).
- Contrary evidence: the fact that the owner crashed on the Offensive Crawler (an object that exists only in the mod) proves the mod content loads.

What I could not determine: how the owner launches the mod (Steam, `WrathEd Mod Launcher.exe` or a custom exe) and which SkuDef it selects (1.2 vs 1.3). `WrathEd Mod Launcher.exe` ships in the KW folder and could pick a different configuration. If the session ran on 1.3 with 4KMod+Patch103, the stock scripts of Patch103 (102Scripts.big) and any loose tga override would load, but would still not remove FR objects.

## 6. Was anything built from an old version? Verdict: NO

- `git log` for `_Build/source`: earlier work (2026-11-13, dfa07031) is a 3-way merge with base TW commit `26e42de`; `PORT_BALANCE_LOG.md` lists ported (153 TW assets, 54 native-name overrides, the new armor) and not-ported (TW-only start objects, KW MCV/yard files, crawler `AISpecialPowerUpdate`, High Confessor line) items. The diff for dfa07031 deletes no gameplay assets (only `compile`/diagnostic build folders under the cleanup plan).
- `_Build/inputs/tw-golden-index.json`, `tw-commandsets.json` and `tw-roster-r6.json` are frozen at TW specification revision 6 (the Bulldog queue revision, compile-112-005). The "229 command queues, 0 differences" claim was measured against that frozen r6 snapshot plus the explicit approved overrides (`command-queue-overrides-057.json`), not against the live TW 057 build. This audit repeated the comparison against the compiled TW 057 stream: 246 queues, 0 differences, so the claim holds in practice, but the validator's reference is stale by design and should be re-pointed.
- `compile-ai-061-core` was a full rebuild (22,878 assets, `RESULT True`, `errors.log` empty). The rollback 056 build no longer exists, so the build-to-build comparison cannot be repeated.
- `_Build/compile-ai-062-core` is an empty directory created at 22:01 (someone started a build; there is no output).

## Diagnosis and fix plan

| Owner observation | Verdict | Fix |
|---|---|---|
| 1. UI overhaul absent, GDI blue | **Bug / unfinished port**: only icons and panel atlases are gold; the HUD backgrounds were never mapped (own note, 2026-11-08) | Map the KW HUD atlases that carry the blue background (selection details, main command bar, radar, build queue, player-power bar), repack the Firestorm gold regions (`tools/port_battle_hud_skin.py`, `port_kw_button_art_056.py` are the starting points), rebuild, deploy. Needs a screenshot of the in-game KW HUD and of the Firestorm HUD as reference. Size: 2 to 4 hours plus a live visual check; the owner decides whether shell windows (main menu, loading screens) should follow; the README says no. |
| 2. Uplink techs | **Present, not reproducible offline.** Data exists in the 6 deployed crawler sets (and the 6 AI sets); reachable only on a deployed crawler (#21/#22 of 25) | One live check: pick a free crawler, unpack it, and count the buttons shown. If the last buttons are cut off, the KW command bar has fewer slots than the 25-entry sets need; fix = reorder these sets (move Weaponized/Uplink/Pack ahead of the lower-value tail) or paginate; 1 to 2 hours plus rebuild. If they show, the owner simply had not deployed a crawler. |
| 2b. Armed construction techs | Same as above (Weaponized techs are the same crawler sets) | Same. |
| 3. Full unit roster | **Present** (identical to TW 057); visibility UNCLEAR, tied to 2 | Same live check on the yard (30 buttons) and the factories. |
| 4. Backported Firestorm units | **Present** (1,387 + 283 objects, all buildable commands resolve) | None. |
| "Compiled from an old version?" | **No**: provenance sound; the frozen r6 index is stale only as validator reference | Re-point `validate_command_queues.py` to the compiled TW 057 stream (small). |

Order: (a) a live check of the owner's yard and a deployed crawler with a screenshot (settles 2, 3 and the slot hypothesis in minutes); (b) the HUD background port (1); (c) re-point the validators.

What I could not determine: the exact HUD atlas of the blue background; whether the command bar shows 25 and 30 buttons; the owner's launch path (1.2 vs 1.3 SkuDef); any engine log (none exists on disk). Nothing here was live-tested.

## How this was measured

All comparisons read the deployed BIG and the TW and Firestorm BIGs directly (SAGE v5 manifests with `tools/manifest.py` and `tools/stream_io.py`): asset-name sets, `LogicCommandSet` bodies (count and reference table), the instance-hash reference at offset 168 of every GameObject payload (the command set binding), and texture payload hashes. The scripts are in the session scratchpad and are not shipped.
