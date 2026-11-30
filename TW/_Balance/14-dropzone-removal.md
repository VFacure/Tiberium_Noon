# 14 - Drop Zone removal

> **Reversed by earlier work (compile-112-064 / compile-ai-072).** `NODDropZone` is EA's internal id for the ordinary Nod **War Factory** (stock `NAME:NODDropZone` = "War Factory"), not the Firestorm NPC Drop Zone. This change removed the real War Factory. See `NOD_WAR_FACTORY.md`.

Owner's order (2026-11-13): no Drop Zone building at all, anywhere. Build `compile-112-056` (runtime revision 13), deployed to Documents. The game was NOT launched; nothing here is live-tested.

## Dependency check (before anything changed)

The Nod Drop Zone (`NODDropZone`, PVE twin `NODDropZonePVEGameMode`) is a Nod vehicle factory (`FS_FACTORY`, `FS_WAR_FACTORY`, editor name "NODWarFactory", $2,000, command set `NODDropZoneCommandSet`). GDI never had a Drop Zone build command.

| Question | Finding |
|---|---|
| Does any building, unit, upgrade or superweapon require it as a prerequisite? | No. No `GameObject`, `LogicCommand` or `UpgradeTemplate` in the authored source or the decompiled 1.12 base names it as a prerequisite. The only references are its own object, its two command sets, the build commands, the construction-yard/crane roster entries, the AI opening plans, two weapon filters (`GDIFireHawkBombWarhead`, `PVEGameModeTriggerWeapon`: object-type lists, harmless when the object is never built) and the PVE dummy spawner. |
| Does any unit or power only the Drop Zone provides? | No. The Warmech Facility (`NODWarmechFacility`, also `FS_WAR_FACTORY`) has a command set that contains **every** Drop Zone command (checked entry by entry, main and PVE; the Warmech set adds Redeemer and Dark Twilight). The Offensive/Support crawlers also build Nod vehicles. Nothing playable is lost. |
| AI tech plans / build lists | The 16 Nod `SkirmishOpeningMove` plans (the only AI build orders in the data) ordered the Drop Zone 42 times (for example for harvesters). Each such order now orders the Warmech Facility (`NODWarmechFacility`, PVE: `NODWarmechFacilityPVEGameMode`), which produces the same vehicles. Two plans (`NODSuperweaponAndMegaUnitRush*`) already ordered only a Warmech Facility. Stock AI scripts outside the data stream are not editable here; without the build command in the yard roster the AI cannot place a Drop Zone. |
| Campaign scripts / saves | The campaign maps are byte-identical to 055 (43 maps). The Drop Zone **object stays in the data** (and the the KW edition campaign alias `BlackHandDropZone` points at it), so any script or save that spawns one still works. It just cannot be built. |

## What changed

* `Command_NOD_BuildDropZone` / `...PVEGameMode` removed from `NODConstructionYardCommandSet`, `NODConstructionYardPVEGameModeCommandSet`, `FSC_Consumed_NODConstructionYardCommandSet`, `NODCraneCommandSet`, `NODCranePVEGameModeCommandSet`. In the crane and consumed sets the rest simply moves up one slot.
* Nod yards (main and PVE): `Command_FR_OpeningCrawlerNOD` (the AI-only crawler dispatch) now sits in the vacated slot 4; the empty last slot is gone. Every other entry keeps its order. GDI's yard keeps the dispatch last (GDI never had a Drop Zone).
* 42 Drop Zone orders in 14 AI opening plans became Warmech Facility orders. The AI's `FR_OpeningCrawlerDispatchNOD` order is untouched.
* Not changed: the dispatch command still shows the power plant portrait. No existing generic icon or text identifies it as a crawler dispatch (it has no button of its own) and no new art is allowed, so the portrait stays.

## Build, checks, deploy

Source: `_Build\source` (the five command-set files and `OpeningCrawler042.xml`). Two compiles (`compile-112-056-open` from `OpeningCrawler042.xml`, `compile-112-056` from `mod.xml`), then `tools\build_dropzone_056.py` merges only the intended assets into the deployed 055 stream (16 from the opening compile, 3 from the main compile; 26,279 assets byte-identical to 055) and regenerates `data\mod_l.*` with the 055 recipe. `package_dropzone_056.py` wrote `ai-candidates\compile-112-056.big` (round-trip entry hashes verified). `verify_dropzone_056.py` (`reports\revision-112-r9-dropzone-validation.json`): all 9 checks pass (only the 19 intended assets differ; none removed or added; Drop Zone objects intact; each command set loses exactly the Drop Zone command; yard slot 4 and order; 42 orders converted and none left; opening dispatch still ordered; every other archive entry, including the 43 maps, identical to 055). `verify_gameplay.py` passes. Two AI defensive-crawler objects differ between a fresh compile and the stream; they were deliberately not taken.

| File | SHA-256 |
|---|---|
| `Tiberium_Noon.big` | 5e1f89ab4c1209507b2c6292b100034b94224a1a4ffc5eeab73e5b6c73ac0c7b |
| `Firestorm_1.12.big`, `Tiberium_Noon.skudef` | unchanged |

Deployed with `deploy_dropzone_056.py` (project root and Documents, hashes verified; record in `reports\deployment-112.json`). **Rollback:** close the game and copy `_Build\ai-candidates\compile-112-055.big` over the installed `Tiberium_Noon.big` (SHA-256 a4da05eecb9f8136725d2f04887268396b91eae77f5cdc3097123feee24b5c1d). Superseded `compile-112-053.big` and `compile-112-053\` were deleted (2.79 GB freed, `reports\cleanup-dropzone-056.json`).

## KW (KW): source edited, NOT rebuilt

The same five command-set files and `OpeningCrawler042.xml` were edited in `KW\_Build\source`. The KW archive was not rebuilt or redeployed: its deployed build (compile-ai-056) sits on a core stream whose raw core build folder no longer exists (only compile-ai-050 to 054 cores remain), so a delta merge is impossible and a full `the KW rebuild script` run (core, modes, assembly, mission patching, validators; the frozen `tw-commandsets.json` reference also needs a reviewed update) is needed. Open item in `BACKLOG.md`.

## Needs the owner's live test

Nod yard shows the dispatch (power plant icon) in slot 4 and no Drop Zone anywhere; Nod vehicles from the Warmech Facility; Nod AI skirmish (all plans) builds a Warmech Facility instead and still dispatches its opening crawler; Nod crane and PVE yards.
