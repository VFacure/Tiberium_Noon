# Support Crawler rework (part 1): Air mode only, custom 5-vehicle queue

Date: 2026-11-16. Source edits only, TW (`_Build\source`) and KW (`KW\_Build\source`). Nothing was built, deployed or played: the reviewer builds, the owner plays. Script that made every edit: `_Build\tools\author_support_air_only_c24.py` (idempotent, `--kw` for the KW tree).

## Result

The Support Crawler now has one deploy mode, the former Air mode (`FSC_GDISupportCrawler_StructureAircraft`, `FSC_NODSupportCrawler_StructureAircraft`, shown as "GDI/Nod Support Crawler (Deployed)"). It keeps its aircraft queue and gains a custom vehicle queue:

| Faction | Vehicle queue (commands, display names) |
|---|---|
| GDI | `Command_ConstructGDIFalcon` Falcon, `Command_ConstructGDIMRT` Guardian MRT, `Command_ConstructGDIPredator` Predator Tank, `Command_ConstructGDIHarvester` Heavy Harvester, `Command_ConstructGDIMCV` MCV |
| Nod | `Command_ConstructNODAttackBike` Attack Bike, `Command_ConstructNODScorpionBuggy` Raider Buggy, `Command_ConstructNODRaiderTank` Scorpion Tank, `Command_ConstructNODHarvester` Stealthed Harvester, `Command_ConstructNODMCV` MCV |

(Stock internal names are swapped on Nod: object `NODRaiderTank` is the "Scorpion Tank", `NODScorpionBuggy` is the "Raider Buggy"; `FSC_NODRaiderTank_EP1`, the Scorpion Tank MK.IV, is a different unit and is not in the queue. Falcon is the GDI vehicle, not the Falcon Commando.)

Aircraft queue unchanged: GDI 8 (Orca, Hammerhead, Firehawk, Arcus, Hammerhead MK.II, Hurricane, Orca MK.IV, Paladin), Nod 9 commands. Weaponized Crawlers, the Orbital / Subterranean Uplink research, the Tiberium Silo and Pack buttons are unchanged. Unit costs, build times and requirements are unchanged (the same stock commands the old Vehicle mode used). The crawler's own BuildCost (4500) and BuildTime are unchanged.

## Can a vehicle queue live on the Air structure? Design, and what is not proven

The Defensive Crawler already runs an infantry and a vehicle `ProductionUpdate` through one `QueueProductionExitUpdate`. The Air structure differed from the old Vehicle structure by exactly two things (diffed byte for byte): `ProductionUpdate Type="AIRCRAFT"` plus `ParkingPlaceBehavior` (2x2 slots, approach height 130) instead of `Type="VEHICLE"` plus `QueueProductionExitUpdate` (create point x=-3, rally x=140; the Nod one x=45), and the `HeliPark`/`RUNWAYnPARKnHAN` bones in `ExtraPublicBone`. The Air structure now has both: `ProductionUpdate AIRCRAFT`, a new `ProductionUpdate VEHICLE` (id `749674DE`, copied from the old Vehicle structure), the copied `QueueProductionExitUpdate` (id `09A084CF`), then `ParkingPlaceBehavior`.

What I could not verify (no engine access, and no stock object that mixes the two): which exit module the engine uses for each queue. SAGE resolves a structure's production exit from its module list; I placed the ground exit **before** `ParkingPlaceBehavior` so vehicles are guaranteed a ground exit. If the engine picks the first exit module for everything, aircraft would also spawn at the ground exit point (`AllowAirborneCreation="False"`) and lift off from there instead of from a pad; the `ParkingPlaceBehavior` remains on the object, and the earlier live test (compile-020) showed aircraft return to and park on the crawler regardless of where they were created. The alternative order (parking first) risks the opposite and worse failure: vehicles with no exit, stuck in the queue after being paid for. The closest precedent in the data is `AlienMobileWarpBeacon`, which carries an aircraft queue, a `QueueProductionExitUpdate` and a (0x0) `ParkingPlaceBehavior`.

**Owner live test, in this order:**
1. Deploy a Support Crawler (free choice crawler and a paid one). Build a vehicle (Predator Tank / Scorpion Tank): it must leave the crawler and be selectable.
2. Build an aircraft: it must appear, fly, and return to park (2x2 slots) after an order; check rearm.
3. Queue a vehicle and an aircraft together.
4. Pack up and redeploy (Pack button, then Unpack); the crawler must come back in Air mode with both queues.
5. Let the AI deploy its opening Support Crawler (AI clone `FR_AI_FSC_*SupportCrawler_StructureAircraft`).
If aircraft misbehave, the one-line fallback is to move the `QueueProductionExitUpdate` after `ParkingPlaceBehavior` (and accept the vehicle risk), or to make the vehicles exit through the parking place by giving the object no `QueueProductionExitUpdate`; neither was chosen without a live test.

I also added the `FS_WAR_FACTORY` KindOf to the Air structure (it had `FS_AIR_FIELD`), so the AI and any war-factory-keyed bonus treat the crawler as a vehicle factory as the old Vehicle structure was. Revert by deleting that token if it misbehaves.

## What was removed (Vehicle mode)

Per faction: objects `*SupportCrawler_StructureVehicle` and `*SupportCrawler_VehicleToStructureVehicle`; command sets `FSC_*SupportCrawler_StructureVehicleCommandSet`; OCL `FSC_OCL_*CrawlerVehicleToStructureVehicle`. Shared: `FSC_Command_UnPackUniCrawler_Vehicle` (command, its button template in `UnitAbilityButtonTemplateStore_FS.xml`, KW button template in `kw-generated/ButtonTemplates.xml`), `FSC_SpecialPower_GrantUnpackUpgrade_Vehicle`, `FSC_Upgrade_UnPack_Vehicle`. Edited: the packed crawler objects (`GameObject_*SupportCrawler.xml`: the Vehicle `SpecialPower` + `GiveOrRestoreUpgradeSpecialPower` + `ReplaceSelfUpgrade`, and in KW the Vehicle `AISpecialPowerUpdate`), the packed crawler command sets (Vehicle unpack button gone, so the only deploy button is `FSC_Command_UnPackUniCrawler_Aircraft`), `ExperienceLevelTemplate_GenericCrawlerExperienceLevel_1.xml` targets, `mod.xml` includes, and the labels in `progression-strings-037.json` (Aircraft names now read "(Deployed)", the two Vehicle label pairs deleted).

Kept on purpose: `*_TransformingToVehicle` (the pack-up transition, referenced by the Air structure and the AI clones), `*_VehicleToStructureAircraft` (the unpack transition) and the `FSC_Command_UnPackUniCrawler_Aircraft` button and its labels. The names contain "Vehicle" but they are the crawler's mobile state, not a mode.

## AI (checked)

- `AIStrategicStateDefinition_GDI/NODSupportCrawler` only create the crawler unit: no mode reference, nothing to change.
- The AI never chose the Vehicle form: opening plans, `Command_FR_AI*SupportCrawler` and the OCLs create `FR_AI_FSC_*SupportCrawler_StructureAircraft` directly. Those AI clones (TW `CrawlerAI.xml` and `OpeningCrawler042.xml`; KW `kw-generated/CrawlerAI.xml` and `OpeningCrawler042.xml`) received the same vehicle `ProductionUpdate`, `QueueProductionExitUpdate`, `FS_WAR_FACTORY` and the 5 commands in `FR_AI_FSC_*SupportCrawler_StructureAircraftCommandSet`, so the AI crawler is no weaker than the player's.
- KW: the packed crawler's `AISpecialPowerUpdate` for the Vehicle unpack was removed; the Aircraft one (the AI deploy trigger) is untouched. `FR_AIController*`, `OpeningPlans.xml`, `StrategicRecruitment.xml` and `ModeBootstrap.xml` contain no reference to the removed objects (grep).
- Not run: a live AI game (owner's job). The AI deploy path is the unchanged Aircraft one, which is why I did not touch it.

## KW full-rebuild inputs (the regression lesson, `FR_AI_CRAWLERS_REGRESSION.md`)

`compile_core.py --full` regenerates `Static.xml` from the frozen golden index, so deleting objects without updating it would fail the build. Done:
- `_Build/inputs/tw-golden-index.json`: the 11 rows of the deleted assets removed (reviewed change, not weakened validation).
- `_Build/inputs/tw-commandsets.json`: the two `StructureVehicle` sets removed; `reports/command-queue-overrides-057.json`: four reviewed overrides added (both packed crawler sets lose the Vehicle button, both Aircraft sets gain the 5 vehicle commands) so `validate_command_queues.py` expects exactly that.
- The model-qualified `kw-converted/render_GameObject_*SupportCrawler*.xml` copies (what the rebuild really compiles, via `source-conversion-map.json`) got the same edits as `assets/`; the four deleted render copies are gone; `AIChanges.xml`, `Static.xml` and `mod.xml` includes cleaned.
- `OpeningPlans.xml`, the recovered-native input and the AI opening overlay are untouched.
Not done: `FULL_SOURCE_INDEX.json` (generated by `export_release.py`, still lists the deleted files: regenerate at export) and the frozen reference reports under `reports/` that mention the old objects (history, not read by the build).

## TW verifiers adjusted

`verify_crawler_roles_112.py`, `verify_regular_053.py`, `verify_bulldog_queue_112.py` and `verify_uplinks.py` named the retired Vehicle form; each now skips only that retired check. `_Build\roster.json` still lists `*SupportCrawler_StructureVehicle` roles (the TW maintainer edits that file in the same round, so I left it); they are authoring inputs, not read by the compile. `audit_crawler_queue_coverage_112.py` is a historical audit and still lists the old form.

## Descriptions (2026 overhaul)

Overrides `overrides/gdi.json` and `nod.json` (TW) and the KW copies in `KW\docs\descriptions\overrides`: the Vehicle-structure entries deleted; the Aircraft-structure entries renamed "(Deployed)" and their Produces lists now include the five vehicles, sorted, eight shown plus "and N more" (GDI 13 entries: "and 5 more", Nod 12: "and 4 more"; the Nod list keeps its 7 curated aircraft). Unit entries for the crawlers already said "Deploys to produce aircraft and vehicles" (GDI) and "Deploys to produce units and Tiberium Silos" (Nod): still true. `gen_descriptions.py --overrides`: ALIEN 95/95, GDI 213/213, NEUTRAL 63/63, NOD 160/160 compliant, 0 failing entries (GDI and Nod each lose one object with the Vehicle structure). The tool then raised `KeyError: 'faction'` while writing its report (it reads a JSON in `overrides/` without that key, probably `resolved-labels.json`; the merge step regenerates that file): the counts above printed before the error. The texts reach `mod.str` / `cnc3.csf` only when the reviewer runs the merge (`merge_overrides.py`) in the build.

## What is verified, what is not

Verified (static): every touched XML parses; no reference to a removed id remains in either source tree outside history files; the four command sets, module order and the AI clones were diffed; descriptions compliant (above).
Not verified (needs the build, then the owner): TW and KW compile, the stream validators, the command-queue and source-parity validators, the exit/parking behaviour, the AI, tooltip fit of the longer "Produces" lists.
The reviewer: after building, run the repo validators; `KW` needs `compile_core.py --full` from this source (not an incremental delta), and the final KW check must confirm `OpeningPlans.xml` and the AI crawler still compile in (the regression lesson).
