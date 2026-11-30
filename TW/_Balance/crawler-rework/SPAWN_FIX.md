# Why the four moved infantry never spawned

2026-11-16. Fix built as TW `compile-112-059` and KW `compile-ai-066`. Nothing was played; the owner must test in game.

## Symptom

After the crawler rework (TW 058, KW 065) the Zone Defender, Falcon Commando, Cyborg Decimator and Cyborg Obliterator could be queued in the Barracks / Hand of Nod and in the Defensive Crawlers, but the unit never appeared.

## Cause (TW), established from the compiled data

The four objects (`GDIZoneDefenderSquad`, `GDICommando_EA`, `NODDecimatorSquad`, `NODObliterator`) are native objects in the TW stream, and each one carries **two complete object images** in the same asset (`bin`): the stock image at offset 0 and a second, larger image appended by the earlier Resonance patch (it holds the mod's added modules). The relocation table covers both; the second image's internal pointers are absolute offsets into the asset.

| Object | Asset size (058) | Second image starts at | Queue byte (offset 324 of each image) in 058 |
|---|---:|---:|---|
| `GDIZoneDefenderSquad` | 28,440 | 14,156 | image 1 = 2 (INFANTRY), image 2 = **3 (VEHICLE)** |
| `NODDecimatorSquad` | 24,836 | 12,364 | image 1 = 2, image 2 = **3** |
| `GDICommando_EA` | 63,728 | 31,884 | image 1 = 2, image 2 = **3** |
| `NODObliterator` | 37,140 | 18,560 | image 1 = 2, image 2 = **3** |

The 058 build (`build_crawler_058.py`) patched only offset 324 of the asset, that is, the first image. Native objects such as `GDIZoneTrooperSquad` and `NODFanaticSquad` have a single image. The appended image is the larger one (the Zone Defender's is 128 bytes longer than the first and differs from it in about 1,490 bytes, and it is close in size to a fresh compile of the mod's source, 14,284 vs 14,188 bytes), so it is the mod's version of the object. Which image the engine reads cannot be proven without launching the game; the stock image was already patched in 058 and the units still did not appear, which points at the second one. The structures' infantry production queue then accepted the command (the command button and prerequisites are data of the structure and the command), but the produced object was not an infantry-queue object, so it never left the queue.

Evidence (reproduce with `_Build\tools\verify_spawn_059.py`): the byte at `image start + 324` is 3 in both the deployed 057 and the 058 stream for all four objects; the fresh compile of the source has a single image with 2. In the old/new control compile the queue byte is the only difference.

Checked and ruled out: every other field of the four squads that matters for production (`KindOf` INFANTRY HORDE, `UnitCategory`, `BuildCompletion APPEARS_AT_RALLY_POINT`, `HordeContain`, `LocomotorSet`, `Geometry`) is the same as the Zone Enforcer / Templar squads that do spawn; no dropship delivery module (`DeliverPayload`, `ParaDrop`) exists on the four objects; `Command_FSC_Construct_*` copies build the real unit (they only rename the stock `Command_Construct*`).

## Cause (KW)

The KW core is a full recompile from XML, and the compiled KW objects have a single image with queue byte 2 (`compile-ai-065-core`, all four objects). The two-image defect therefore does not exist in KW 065 as compiled. KW `compile-ai-066` (full rebuild) was checked again: all four objects single-image, queue byte 2, and no other asset changed except the two Tiberium-armor objects (`KW\docs\FINAL_BUILD_066.md`). If the units also fail in KW, the cause there is not this defect.

## What changed

* TW `compile-112-059`: `build_spawn_059.py` patches byte 324 of **every** image (offsets 324 and `second image + 324`) to INFANTRY (2) in the four objects, asserting each is 3 beforehand. Verification: the four assets differ from 058 by exactly that one byte (`verify_spawn_059.py`).
* No source change was needed for the units (source already says INFANTRY).

## Not verified

Everything in game. The claim "the engine uses the second image" is an inference from the data (the first image was already INFANTRY in 058 and the symptom remained), not a launch. If the units still do not appear, the next experiment is to make the first image a byte-copy of the second (or to drop the first image) and test again.

## The KW cause, and a second TW defect

The owner tested Kane's Wrath only: the Zone Defender and the Cyborg Decimator still never appeared there. The cause is
the **squad members**: `GDIZoneDefenderSquad` spawns `GDIZoneDefender` soldiers and `NODDecimatorSquad` spawns `NODDecimator`
(`InitialPayload`), and the 058/059 and 065/066 changes made the squads INFANTRY but left both member objects at
`ProductionQueueType` VEHICLE (byte 324 = 3). Of the 42 INFANTRY squads in the build these are the only two with
non-INFANTRY members. Full evidence and what was ruled out: `KW\docs\KW_SPAWN_BUG.md`.

* KW `compile-ai-067`: members set to INFANTRY in the converted source (`tools/fix_squad_member_queue_c25.py`).
* TW `compile-112-060`: the same defect was in the deployed 059 stream (members are native objects, single image, byte
  324 = 3); `build_spawn_060.py` sets those two bytes to 2, nothing else differs from 059 (`verify_spawn_060.py`, report
  `_Build/reports/revision-112-r12-spawn-validation.json`). Deployed; rollback `ai-candidates/compile-112-059.big`.
* The Falcon Commando and the Cyborg Obliterator have no members; nothing further was found for them. Test them too.

Not verified in game. If the squads still do not appear, test with `KWEngine.ini` `[Engine] Enabled=0` (KW), then a
squad given a stock member.

Cleanup: deleted `_Build/ai-candidates/compile-112-058.big` (2,044,606,208 bytes freed); current 060, rollback 059.

## Spawned, then deleted at once: the squad exit-delay table in `scripts.lua`

After 060 / KW 067 the owner saw the Zone Defender and the Cyborg Decimator appear and vanish at once, in both games. The
cause is not in the unit objects: it is the mod's Lua.

`data/scripts/scripts.lua` (identical tables in TW and KW) runs an anti-exploit check on every squad wired to the
`Generic*SquadFunctions` event lists: `OnSquadAppearingAtBarracks` stores the frame the squad appears at its factory,
`OnSquadExitingBarracks` compares the frame it leaves, and if fewer than `SquadLookupTable(squad)` frames passed it runs
`ExecuteAction("NAMED_DELETE", self)`. The threshold is (members) x a per-factory rate:

| Squad | Members | Threshold before | Factory the rate fits |
|---|---:|---|---|
| Rifle, Missile, Grenadier, Sniper, Medic, Zone Trooper, Zone Raider; Militant, Rocket, Fanatic, Black Hand, Shadow, Cyborg, Tiberium Trooper, Pummeler | 2 to 7 | members x `delay1` (one frame per member) | Barracks / Hand of Nod |
| **Zone Defender** (`FCFB2118`) | 4 | **4 x `delay5` = 20** | dropship (where it was built until the crawler rework) |
| **Cyborg Decimator** (`BF15A95E`) | 2 | **2 x `delay5` = 10** | dropship |
| Scrin and mutant squads | | x `delay5` | their own factories |

Built from the Barracks / Hand of Nod or the Defensive Crawler's infantry queue, these two squads leave after about one
frame per member, far under 20 / 10, so the script deletes them the moment they exit. The Zone Enforcer, Lancer, Templar and
Reaper squads (`FSC_` copies) are not wired to the squad event lists and are never checked; the Falcon Commando and the
Obliterator are single units, not squads. That is exactly the set the owner saw fail. 064 worked because the dropship
path took longer than the threshold. The engine logs (`TWEngine.log`, `KWEngine.log`, 19:27 / 19:29) show no error, as
expected for a scripted delete.

Fix: `4 * delay1` and `2 * delay1`, the barracks rate every other Barracks squad uses (`_Build/tools/fix_squad_exit_delay_c26.py`,
two bytes). The anti-exploit check stays active for both squads. TW `compile-112-061` ships the 060 entry with those two
bytes changed; KW `compile-ai-068` likewise.

If they still vanish in game, the next step is to delete the two table rows (no check at all, like the `FSC_` squads).

Also in 061 / 068 (owner's request, the earlier part 2): the infantry menus have the commandos last. See `FINAL_BUILDS.md`.
