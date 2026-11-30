# R11 - Construction roster check

> **Correction:** the slot-4 `DropZone` below is the Nod **War Factory** (EA id `NODDropZone`, shown in game as "War Factory"), not a Drop Zone. See `NOD_WAR_FACTORY.md`.

Question (owner, 2026-11-13): is the last slot of the GDI construction roster a redundant power plant, and is a discontinued Drop Zone still occupying a slot? Same for Nod and Scrin. Build checked: compile-112-055 source (`_Build\source`, `main` at e2af07b). Nothing was changed.

## Answer

1. **The last slot is not a second power plant. It is `Command_FR_OpeningCrawlerGDI` / `Command_FR_OpeningCrawlerNOD`, an intentional AI helper.** It builds `FR_OpeningCrawlerDispatchGDI/NOD`, a clone of the power plant (same name, icon and model, 20 power, 700 cost). The AI's opening orders (`SkirmishOpeningMove`, "Build=FR_OpeningCrawlerDispatchGDI") build it with the first power plant, and it runs `OCLUpdate FR_OCL_SelectInitialCrawlerGDI`, which spawns one randomly chosen deployed crawler. README (Restore AI crawler openings, commit 26e42de): "GDI and Nod AI opening plans dispatch one randomly selected deployed crawler alongside their first power plant". The AI needs the command in the yard's command set to build it, so removing it would break the AI crawler opening.
2. **No Drop Zone was removed.** GDI never had a Drop Zone construct command. Nod's `Command_NOD_BuildDropZone` is still present at slot 4. GDI's `GDIDropshipBayCommandSet` is unrelated and is not in the yard roster. No git history or report mentions a removed Drop Zone, so there is no empty or leftover Drop Zone slot.
3. **Scrin:** `AlienFoundryCommandSet` (and PVE) has 22 entries and no dispatch command. Last slot is `Command_ConstructAlienMoneyCrate`, which is stock. Nothing to fix.

## Slot order

| # | GDI Construction Yard (`LogicCommandSet_GDIConstructionYardCommandSet.xml`) | Nod Construction Yard | Scrin Foundry |
|---|---|---|---|
| 1 | ConstructGDIPowerPlant | NOD_BuildPowerPlant | ConstructAlienPowerProjector |
| 2 | Refinery | Refinery | TiberiumTower |
| 3 | Barracks | Barracks | Portal |
| 4 | Warfactory | **DropZone** | Gateway |
| 5 | CommandPost | OperationsCenter | ControlCenter |
| 6 | AirTower | Hangar | WarpBeacon |
| 7 | MedicalCenter | SecretShrine | StatisChamber |
| 8 | Armory | TechAssemblyPlant | Reactor |
| 9 | SpaceCommandUplink | TiberiumLiquidationFacility | SignalTransmitter |
| 10 | Crane | Crane | WarpChasm |
| 11 | ReclamatorHub | WarmechFacility | StormObelisk |
| 12 | AdvancedLab | RedemptionTemple | BuzzerHive |
| 13 | WatchTower | ShredderTurretHub | PhotonCannon |
| 14 | GolumCannon | LaserCannon | PlasmaMissileBattery |
| 15 | MissileBattery | RocketBunker | TogglePower |
| 16 | TiberiumSilo | TiberiumSilo | SelfRepair |
| 17 | TerraformingStation | DisruptionTower | Sell |
| 18 | RippleRocketBattery | PropagandaTower | SporePod |
| 19 | TiberiumProcessingPlant | ObeliskOfLight | StormColumn |
| 20 | IonCannonControl | IncineratorTower | PhaseGenerator |
| 21 | ASATDefence | TempleOfNOD | WallHub |
| 22 | Surveyor | ConstructNODEmissary | MoneyCrate |
| 23 | WallHub | WallHub | |
| 24 | PackGDIMCV | SpySatellite | |
| 25 | SelfRepair | PackNODMCV | |
| 26 | Sell | SelfRepair | |
| 27 | FSC_Construct_GDIArbalest | Sell | |
| 28 | FSC_Construct_GDIArbiter | FSC_Construct_NODFlameColumn | |
| 29 | FSC_Construct_GDIAvalanche | FSC_Construct_NODIgnitor | |
| 30 | **FR_OpeningCrawlerGDI** | FSC_Construct_NODObeliskOfRevelation | |
| 31 | | FSC_Construct_NODTrebuchetBattery | |
| 32 | | **FR_OpeningCrawlerNOD** | |

The PVE yard sets mirror these. The MCV sets (`GDIMCVCommandSet`, `NODMCVCommandSet`) only unpack, stop and free-crawler choices; the Crane sets do not carry the dispatch command.

## Real wart (not fixed)

The dispatch command has no UI button of its own, so the yard draws it with the power plant portrait. A human player sees a second power plant button in the last slot. It is not gated for humans: clicking it should give a 20-power plant and, if no free crawler was chosen (`Upgrade_FSC_FreeCrawlerChosen`), a random crawler. I found no human-side prerequisite. This cannot be hidden safely without a live test, because the AI builds the same command, so no change was made. The owner's decision is logged in `DECISIONS.md`.

## KW

Same command in `_Build\source\assets\LogicCommandSet_GDI/NODConstructionYard*.xml`; same AI-only design (README line 25). Nothing changed; no rebuild, deploy or push for it.

## Changes

Docs only (this file, `DECISIONS.md`). No game assets changed, so no rebuild, deploy or hash check was needed; deployed build 055 is untouched.
