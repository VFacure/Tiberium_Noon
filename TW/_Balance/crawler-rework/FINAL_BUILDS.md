# Update earlier work (2026-11-16): TW `compile-112-061`, KW `compile-ai-068`

Supersedes the build rows below. Nothing was played; everything in game is for the owner to test.

| | TW (Tiberium Noon) | KW (the KW edition) |
|---|---|---|
| Build | `compile-112-061` (runtime revision 18), incremental on 060 | `compile-ai-068`, full rebuild |
| File | `Tiberium_Noon.big`, 2,044,606,439 bytes | `KW-edition.big`, 1,415,395,388 bytes |
| SHA-256 | `b8865ba01e202b992a517aeebc5df73b3d3ad9cdbb5a31eeeb0431cfe8d1c479` | `a60cf8bb33f992802ee96de7fb68068af1daf947d3aac7ce8665d3b41da406d0` |
| Deployed | Documents and project root, hashes equal, no `cnc3game` | Documents and project root, hashes equal, no `cnc3ep1` |
| Rollback | `_Build\ai-candidates\compile-112-060.big` (`b8cbcea9...67e3`) | `_Build\ai-candidates\compile-ai-067.big` (`89da9919...7f64`) |
| Verified | `verify_infantry_061.py` all pass, `verify_gameplay.py` | `validate_c26.py` 23/23, all pipeline validators |

**1. Despawn fix.** `scripts.lua` deleted the Zone Defender and Cyborg Decimator squads as they left the factory (the squad
exit check kept the dropship rate); now the barracks rate. Cause and evidence: `SPAWN_FIX.md` (the earlier section) and
`KW\docs\KW_DESPAWN_BUG.md`.

**2. Commandos last.** The infantry buttons (infantry-queue construct commands) of the Barracks and Hand of Nod (main and
PVE) and the Defensive Crawlers (player sets and AI mirrors), in both ports, now end with:
GDI ... Zone Enforcers, Zone Defenders, Zone Lancers, Zone Commando (`GDICommando`), Falcon Commando (`GDICommando_EA`);
Nod ... Templar, Cyborg Decimator, Cyborg Obliterator, Cobra Commando (`NODCommando`). Every other infantry button keeps
its order. Every non-infantry button (stance, power, repair, sell, default, rally, Cybernetic Augmentation, vehicles, the
VEHICLE-queue Jetpack Trooper, silo, pack, research, uplink, MCV) keeps its exact slot. No move was unavoidable. No command
was added, dropped or duplicated, and each set keeps its entry count. The tool is `_Build\tools\reorder_infantry_c26.py`; full
before/after tables are in `_Build\reports\c26-infantry-order-tw.json` and `KW\reports\c26-infantry-order-kw.json`
(TW = KW). `roster.json` canonical `gdi/INFANTRY` and `nod/INFANTRY` now carry these tails, and `verify_gameplay.py`
enforces them. AI: the AI Defensive Crawler sets got the same reorder; opening plans, controllers and research are untouched.
Order does not change prices, gates or descriptions.

Slots that changed (all other slots identical):

**GDIBarracksCommandSet** (19 entries)

| Slot | Before | After |
|---:|---|---|
| 9 | GDICommando | **FSC:GDIZoneEnforcerSquad** |
| 15 | FSC:GDIZoneEnforcerSquad | **FSC:GDIZoneDefenderSquad** |
| 17 | FSC:GDIZoneDefenderSquad | **GDICommando** |

**GDIBarracksPVEGameModeCommandSet** (19 entries)

| Slot | Before | After |
|---:|---|---|
| 9 | GDICommando | **FSC:GDIZoneEnforcerSquad** |
| 15 | FSC:GDIZoneEnforcerSquad | **FSC:GDIZoneDefenderSquad** |
| 17 | FSC:GDIZoneDefenderSquad | **GDICommando** |

**NODHandOfNODCommandSet** (17 entries)

| Slot | Before | After |
|---:|---|---|
| 7 | NODCommando | **FSC:NODTemplarSquad** |
| 13 | FSC:NODTemplarSquad | **FSC:NODDecimatorSquad** |
| 15 | FSC:NODDecimatorSquad | **FSC:NODObliterator** |
| 16 | FSC:NODObliterator | **NODCommando** |

**NODHandOfNODPVEGameModeCommandSet** (17 entries)

| Slot | Before | After |
|---:|---|---|
| 7 | NODCommando | **FSC:NODTemplarSquad** |
| 13 | FSC:NODTemplarSquad | **FSC:NODDecimatorSquad** |
| 15 | FSC:NODDecimatorSquad | **FSC:NODObliterator** |
| 16 | FSC:NODObliterator | **NODCommando** |

**FSC_GDIDefensiveCrawler_DeployedCommandSet** (25 entries; the AI mirror `FR_AI_FSC_GDIDefensiveCrawler_DeployedCommandSet` has the identical change)

| Slot | Before | After |
|---:|---|---|
| 8 | GDICommando | **FSC:GDIZoneEnforcerSquad** |
| 10 | GDICommando_EA | **FSC:GDIZoneLancerSquad** |
| 17 | FSC:GDIZoneEnforcerSquad | **GDICommando** |
| 18 | FSC:GDIZoneLancerSquad | **GDICommando_EA** |

**FSC_NODDefensiveCrawler_DeployedCommandSet** (22 entries; the AI mirror `FR_AI_FSC_NODDefensiveCrawler_DeployedCommandSet` has the identical change)

| Slot | Before | After |
|---:|---|---|
| 6 | NODCommando | **FSC:NODTemplarSquad** |
| 15 | FSC:NODTemplarSquad | **NODCommando** |

Deleted (planned, sizes from `du -sb`): TW `ai-candidates\compile-112-059.big` 2,044,606,439, `compile-112-059` 1,212,698,782,
`compile-112-061\oldsrc` (control compile) 1,792,928,316, `compile-112-061\verify-extract` 464,540,478,
`compile-112-060\verify-extract` 464,096,399; KW 066 BIG, core, modes and log (see `KW\docs\CLEANUP_LOG.md`).
About 8.5 GB in all.

To test live: the Zone Defender and Decimator walk out and stay (Barracks / Hand of Nod and Defensive Crawler); the Falcon
Commando and Obliterator too; the button order in all four structures.

# Update earlier work (2026-11-16): TW `compile-112-059`, KW `compile-ai-066`

Supersedes the build rows below. TW `compile-112-059` (runtime revision 16): `Tiberium_Noon.big`, 2,044,606,439 bytes, SHA-256 `24d19ce6bfff2fd6fa0b2f8d428849a1964e9b92fbdc944c0186bf474dcfae3d`, deployed to `Documents` and the project root (hashes equal, no `cnc3game`); rollback `_Buildi-candidates\compile-112-058.big` (SHA-256 `d93e79463d0e93baa2d1ae978db722cf49541830b589200033186cace4e0832a`). KW `compile-ai-066`: SHA-256 `61d754ca4b7f84c71c933ce8dc8cc485bfda5472aff306df89658e2cc6862e4a`, 1,415,395,388 bytes, deployed the same way; rollback `_Buildi-candidates\compile-ai-065.big` (SHA-256 `bfb6c128...e3e`). Pushed to `main`, no release.
* Spawn fix: see `SPAWN_FIX.md` (queue byte now patched in both object images of the four native units). Tiberium immunity for the Zone Enforcer and Zone Lancer, description lines: see `TIBERIUM_IMMUNITY.md`. TW verification: `verify_spawn_059.py` all passed (only the 4 units + 2 armor objects differ from 058; `verify_gameplay.py` passes). KW: all pipeline validators pass.
* Deleted (sizes from `du`): TW `compile-112-057.big` 2.0 GB, `compile-112-058\deployed-057` 448 MB, `compile-112-058\oldsrc` 716 MB, `compile-112-059erify-extract` 443 MB, small 057/str scratch; KW `compile-ai-064.big` 1.4 GB, `compile-ai-065-core` 1.1 GB, `compile-ai-065-modes` 12 MB. About 6.1 GB.
* To test live: Zone Defender, Falcon Commando, Cyborg Decimator and Obliterator now appear from the Barracks / Hand of Nod and the Defensive Crawler; the Zone Enforcer and Zone Lancer take no Tiberium damage.

# Crawler rework: final builds

2026-11-16. Rework parts: earlier work (Support Crawler), earlier work (four infantry), earlier work (exit animations and builds). Nothing was played; everything in game is for the owner to test. No GitHub releases were made for these builds.

## Builds

| | TW (Tiberium Noon) | KW (the KW edition) |
|---|---|---|
| Build | `compile-112-058` (runtime revision 15) | `compile-ai-065` (full rebuild) |
| File | `Tiberium_Noon.big`, 2,044,606,208 bytes | `KW-edition.big`, 1,415,394,804 bytes |
| SHA-256 | `d93e79463d0e93baa2d1ae978db722cf49541830b589200033186cace4e0832a` | `bfb6c128ab3a96e627827476a05b5ec5a8911e748f9e96b5aaa9265d4a3e0e33` |
| Deployed to | `Documents\Command & Conquer 3 Tiberium Wars\Mods\Tiberium_Noon` and the project root, hashes equal | `Documents\Command & Conquer 3 Kane's Wrath\Mods\KW` and the project root, hashes equal |
| Game closed | yes (no `cnc3game`) | yes (no `cnc3ep1`) |
| Rollback | copy `_Build\ai-candidates\compile-112-057.big` (SHA-256 `31fb51aa21f09ceb4654b77e97ee3b3b1a48159f9d08a92f58f6cec9756dec27`) over the installed BIG | copy `_Build\ai-candidates\compile-ai-064.big` (SHA-256 `ed1c73b561288c942b7a7691b4f2e86a09b1357e0290bf36a3e72a7e4e580c96`, the v1.1.0 release) over the installed BIG |
| GitHub | pushed to `main`, no release | pushed to `main`, no release |

## TW method

Incremental merge into the deployed 057 stream (the 056 method), `tools\build_crawler_058.py`, `package_crawler_058.py`, `verify_crawler_058.py`, `deploy_crawler_058.py`.
* The mod compiled fresh (`compile_port.py compile-112-058`). A control compile of the source as it was before the rework (`57f718e`) showed which assets the rework changes (28 changed, 4 added, 11 removed) and that, for each of them except the four units, the deployed 057 bytes equal the old source's compile (no drift), so the new compile is a drop-in. Other assets that differ between a fresh compile and the deployed stream (about 136: W3D hierarchies, native objects, Titan weapons) are the existing native patches and were deliberately not taken.
* The four unit objects are native objects with appended patch data, so they are patched in place: one byte (offset 324, queue type 3 to 2), proven to be the only difference between the old and new source compile.
* `data\mod.*`, `data\mod_l.*` (regenerated by the 055 recipe) and `data\mod.str` are the only archive entries that changed; the other 2,555 entries (including the 43 campaign maps) are byte-identical to 057.
* `mod.str`: `merge_overrides.py` over the 056 table (kept as `compile-112-058\mod-056-base.str`) with the current overrides, plus the two Support Crawler Air structure names now reading "(Deployed)" (the merge tool touches only Type:/Desc: labels).
* A defect found on the way: the stock Barracks and Hand of Nod sets cannot reference the stock `Command_Construct*` commands of the four units ("Cannot resort ... as it would lead to a game crash"). Four renamed copies (`Command_FSC_Construct_GDIZoneDefenderSquad`, `..._GDICommando_EA`, `..._NODDecimatorSquad`, `..._NODObliterator`, the Templar pattern) were added to the TW and KW sources, `mod.xml` and (KW) the golden index, and the four Barracks / Hand of Nod sets (main and PVE) use them. Descriptions are unaffected (the generator resolves commands to the same objects).

## Checks that passed

* TW `verify_crawler_058.py` (`reports\revision-112-r10-crawler-validation.json`): only the 28 intended assets differ; exactly the 4 commands added and the 11 Vehicle-mode assets removed; no weapon, armor, attribute-modifier or AI-plan asset changed; the four units differ by exactly the queue byte; Barracks / Hand of Nod (main and PVE) list the four; Dropship Bays do not; Defensive Crawler sets (player and AI forms) still list them and the Defensive Crawler objects (exit-module patch of 051/052) are untouched; Support Crawler Air sets hold the five vehicles (player and AI); the packed crawler has only the Air unpack; no reference to a retired asset; 32 AI opening plans carry the `FR_OpeningCrawler` orders, none orders `NODDropZone`, all identical to 057; archive entries; `verify_gameplay.py`.
* `verify_gameplay.py` needed two reviewed adjustments for earlier work (it skips the retired Vehicle role, and the five custom vehicle commands are allowed on the Air crawler outside the canonical menu order).
* KW pipeline: runtime closure 0 missing / 0 invalid / 0 cycles, campaigns (13 plus tutorial), 227 command queues with 0 differences, source parity 0 unexplained changes, presentation 0 missing, entry re-read of 6060 entries. Compiled-core diff against 064: 27 changed, 4 added, 13 removed, same kinds as TW; AI opening plans 32 with `FR_OpeningCrawler` and none with `NODDropZone`, identical to 064; no dangling Support Crawler Vehicle-mode reference. Details: `KW\docs\FINAL_BUILD_065.md`.
* AI: `OpeningPlans.xml`, `FR_AIController*`, strategic states and research are unchanged; the AI Support Crawler clones carry the same five vehicles; the AI Defensive Crawler keeps both queues. Not run live.

## What the owner should test (live)

1. **Support Crawler Air deploy with the five-vehicle queue and landing** (TW and KW): the packed crawler has a single deploy button; build the vehicles (GDI Falcon, Guardian MRT, Predator, Heavy Harvester, MCV; Nod Attack Bike, Raider Buggy, Scorpion Tank, Stealthed Harvester, MCV) and check they leave the crawler; build an aircraft: it must appear, fly and park (2x2 slots) and rearm; queue a vehicle and an aircraft together; pack and redeploy. The exit-module order (vehicle exit before the parking place) is unproven without the engine; fallbacks are in `SUPPORT_CRAWLER.md`.
2. **The four infantry** (Zone Defender, Falcon Commando, Cyborg Decimator, Cyborg Obliterator): in the Barracks / Hand of Nod and the Defensive Crawlers' infantry queue; all four still need the Infantry Uplink (owner decision logged in `DECISIONS.md`, `INFANTRY_MOVE.md`); none in the Dropship Bays.
3. **The two exit animations** (Zone Defender, Decimator) when leaving the Defensive Crawler; also check the Commando and Obliterator. See `EXIT_ANIMATIONS.md`.
4. **AI crawlers still spawning** in skirmish (GDI and Nod place and use crawlers; Nod builds a Warmech Facility).
5. **Descriptions**: Barracks, Hand of Nod, Defensive Crawlers, Support Crawlers ("(Deployed)"), Dropship Bays; no cut-off text on the longer Support Crawler lists.

## Unverified

Everything in game. Whether a vehicle queue and an aircraft queue work on one structure (see 1); the exit animations; the AI in a live match; tooltip fit; the neutral Dropship Bay (stock set, not in the source) still lists the four units but now cannot build them (INFANTRY queue, uplink gate; logged in `INFANTRY_MOVE.md`). KW `FULL_SOURCE_INDEX.json` still lists the deleted Vehicle files (regenerated at export).

## Deletions (planned, then done; sizes from `du`)

| Path | Size |
|---|---|
| TW `_Build\ai-candidates\compile-112-056.big` | 2.0 GB |
| TW `_Build\compile-112-055` | 2.0 GB |
| TW `_Build\compile-112-056`, `compile-112-056-open`, `compile-112-056-main.log` | 1.2 GB |
| TW `compile-112-058\oldsrc\source` (scratch copy of the pre-rework source) and `compile-112-058\verify-extract` | 1.0 GB + 0.4 GB |
| TW scratch control compiles `compile-112-058-UnitsOld058`, `-UnitsNew058`, `-open` | 24 MB |
| KW `_Build\ai-candidates\compile-ai-063.big` | 1.4 GB |
| KW `_Build\compile-ai-064-core`, `compile-ai-064-modes` | about 1.1 GB |
| KW failed first attempt `compile-ai-065-core` / `-modes` (the golden index lacked the four new commands) | 1.1 GB |
Total about 10 GB.
