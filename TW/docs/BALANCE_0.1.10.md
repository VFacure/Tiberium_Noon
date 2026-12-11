# Balance and queue changes, TW 0.1.9 (the owner's lists of 2026-11-21; file name follows the shared 0.1.10 doc name)

Data build `compile-112-072` on top of 0.1.8 (`compile-112-071`). Every edited asset is based on the SageRecover decompile of the shipped 0.1.8 stream
(or of stock for stock assets) and the edit applied; `_Build/tools/verify_b12_072.py` decompiles shipped and new and diffs them: only the lines below differ.
Authoring: `_Build/tools/author_b12_072.py` (+ `_queues`, `_misc`, `run_b12_072.py`), build `build_b12_072.py`, log `_Build/reports/author-b12-072.txt`.

## 1 and 3. Damage types, Lancer x0.8, Defender equalised
Effective damage per second per armour class (armour templates of every unit the player can build; Zone Lancer 2 members, 4 s cycle; Zone Defender 4 members, 2.55 s cycle):

| Armour class | mean resistance (units the player can build) | Lancer DPS before | Lancer DPS after (x0.8) | Defender DPS after | gap |
|---|---|---|---|---|---|
| INFANTRY | LASER 21.5% / BLAST 51.5% | 88.6 | 70.9 | 72.1 | 1.64% |
| VEHICLE | LASER 95.4% / BLAST 46.3% | 393.6 | 314.9 | 314.5 | -0.11% |
| AIRCRAFT | LASER 86.0% / BLAST 59.3% | 354.8 | 283.8 | cannot hit | impossible: the Zone Defender cannot attack aircraft (AntiMask ANTI_GROUND), the Lancer can |
| STRUCTURE | LASER 77.7% / BLAST 66.1% | 320.5 | 256.4 | 258.6 | 0.85% |

Per-class equality is reached with mutually exclusive `DamageScalarDetails` (one base damage, one scalar per class). The calls: Defender base damage is anchored on vehicles; infantry and
structures get their own scalars; Tiberium-based targets keep the shipped 1.5x (infantry, vehicles) and 50:35 (structures) ratios. Resistances apply on top, as in the table.
- Zone Lancer shot damage 825 -> 660 (x0.8), DamageType CANNON -> LASER (`FSC_GDIZoneLancerLaserRefractor`).
- Zone Defender shot damage 135 -> 393, DamageType CANNON -> BLAST (`GDIZoneDefenderSonicCannonWarhead`); scalars: STRUCTURE 35% -> 57%, STRUCTURE+TIBERIUM_BASED 50% -> 81%, INFANTRY (not TIBERIUM_BASED) new 18%, INFANTRY+TIBERIUM_BASED 150% -> 27%, VEHICLE+TIBERIUM_BASED 150% and TIBERIUM 1200% unchanged.

## 2. Dropship Bay = Defensive Crawler
- GDI Dropship Bay `GDIDropshipBayCommandSet` before: FSC_GDIRhino, FSC_GDIThunderhead, GDIJetpackTrooper, GDITitan, GDIArmadillo, GDIDisruptor, GDIOrcaBattleFortress, FSC_GDIZoneEnforcerSquad, FSC_GDIZoneLancerSquad. After (= the Defensive Crawler list, same order): GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIGrenadeSoldierSquad, GDISniperSquad, GDIZoneTrooperSquad, GDICommando, GDIPredator, GDIHarvester, GDIMCV, GDIMedicSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, GDIJetpackTrooper, GDICommando_EA, GDIFalcon, GDIMRT, GDITitan, GDIArmadillo, GDIDisruptor, GDIOrcaBattleFortress.
- NOD Dropship Bay `NODDropshipBayCommandSet` before: FSC_NODIndra, FSC_NODUnderminer, NODTerrorDrone, NODAvengerTank, NODToxinTank, NODSpiderDrone, NODMantis, FSC_NODTemplarSquad. After (= the Defensive Crawler list, same order): NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, NODCommando, NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator, NODSpiderDrone, NODTerrorDrone, NODAvengerTank, NODToxinTank, FSC_NODIndra, FSC_NODUnderminer, FSC_NODMantis.

## 4. GDI Barracks
`GDIBarracksCommandSet` already carried the Zone Defender and Zone Commando buttons (the Zone Commando also works: it needs the Space Command Uplink structure). The Zone Defender
was dead there because it needed a crawler-only research. Call: it now needs the Space Command Uplink structure like the Zone Commando; the crawler roster still lists it
(a crawler-only player now needs the structure too, as for the Commando). TW has no subfactions, so there are no aliases.
- `GDIZoneDefenderSquad`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` (a crawler-only research, so the Barracks button was dead) -> RequiredObject `GDISpaceCommandUplink`, the same requirement as the Zone Commando (`GDICommando`).

*Superseded in 1.0.2: the Zone Defender needs the Orbital Command Uplink (Defensive) again, like the Zone Lancer and Enforcer (`ZONE_DEFENDER_GATE.md`).*

## 5. Numbers
- GDI Falcon (`GDIFalcon`, weapons `GDIFalconRocketWeapon` and `GDIFalconThermobaricRocketWeapon`): `ClipReloadTime` 3 s / 3.2 s -> 2 s / 2.1333 s (rate of fire x1.5; clip size 1, no other delay).
- GDI Resonator = the Thunderhead's laser resonator weapon (`FSC_GDIThunderhead_LaserResonatorWeapon`, `..._Deployed`): every DamageNugget `Damage` x1.2 (FSC_GDIThunderhead_LaserResonatorWeapon: 2400 -> 2880; FSC_GDIThunderhead_LaserResonatorWeapon_Deployed: 2400 -> 2880).
- `GDITiberiumSilo`: `DistributedMoney Capacity` (stored Tiberium) 6000 -> 12000; `ActiveBody MaxHealth` 6000 -> 24000.
- `NODTiberiumSilo`: `DistributedMoney Capacity` (stored Tiberium) 6000 -> 12000; `ActiveBody MaxHealth` 6000 -> 24000.
- `AlienSporePod` (Scrin Growth Accelerator, the Scrin silo equivalent of earlier work): `MaxHealth` 3000 -> 12000; it has no stored-Tiberium capacity.
- Silos: no other object is a faction silo (no crawler-deployed or AI copy exists in TW; the opening dispatch spawns the same `GDITiberiumSilo` / `NODTiberiumSilo`). The neutral capturable `TiberiumSilo` is a tech building and is untouched.
- `GDIArmadillo`: `ActiveBody MaxHealth` 3400 -> 5100 (x1.5).
- `GDIArmadilloDeployed`: `ActiveBody MaxHealth` 3400 -> 5100 (x1.5).
- `FSC_NODWidow`: `ActiveBody MaxHealth` 8000 -> 16000 (x2).
- Armadillo: the two GameObjects are the moving and the deployed form; `GDIArmadilloDeployedHusk*` are dead hulks (2000) and untouched. TW has no subfaction aliases.

Call: "GDI Resonator" is the Thunderhead's laser resonator weapon, the only GDI weapon the game calls a resonator.

## 6. Combat Support Airfields
Not in 0.1.9; done in 0.1.10 (section at the end of this file).

## 7. Walls
- Wall Hub (`Command_ConstructGDIWallHub` / `Command_NOD_BuildWallHub`) added after the Tiberium Silo in all six GDI and Nod crawler command sets and their AI copies.

## 8. Power Plant AI prop-up silos
Checked in TW: both opening OCLs (`FR_OCL_SelectInitialCrawlerGDI`, `FR_OCL_SelectInitialCrawlerNOD`, fired by the Power Plant dispatch `FR_OpeningCrawlerDispatch*` and by `FR_AIController*`) create two
silos (`GDITiberiumSilo` / `NODTiberiumSilo`) next to the crawlers. No defect in TW; nothing changed.

## 9. Construction range of the crawlers (halved)
- `FR_AI_FSC_GDIDefensiveCrawler_Deployed`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FR_AI_FSC_GDIOffensiveCrawler_Deployed`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FR_AI_FSC_GDISupportCrawler_StructureAircraft`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FR_AI_FSC_NODDefensiveCrawler_Deployed`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FR_AI_FSC_NODOffensiveCrawler_Deployed`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FR_AI_FSC_NODSupportCrawler_StructureAircraft`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FSC_GDIDefensiveCrawler_Deployed`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FSC_GDIOffensiveCrawler_Deployed`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FSC_GDISupportCrawler_StructureAircraft`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FSC_NODDefensiveCrawler_Deployed`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FSC_NODOffensiveCrawler_Deployed`: `ProjectedBuildabilityInfo Radius` 500 -> 250.
- `FSC_NODSupportCrawler_StructureAircraft`: `ProjectedBuildabilityInfo Radius` 500 -> 250.

## 10. Mission names back to stock
- `MAP:MAP_SP_Alien_1_1_London`: "Scrin - Diversion Tactics" -> "Scrin - London"
- `MAP:MAP_SP_Alien_1_2_Munich`: "Scrin - Indigenous Resistance" -> "Scrin - Munich"
- `MAP:MAP_SP_Alien_1_3_Croatia`: "Scrin - Confiscate Information" -> "Scrin - Croatia"
- `MAP:MAP_SP_Alien_1_5_Italy`: "Scrin - Order Dismissed" -> "Scrin - Threshold 19"
- `MAP:MAP_SP_GDI_0_1_Prologue`: "GDI - Secrets Unfold" -> "GDI - North Carolina"
- `MAP:MAP_SP_GDI_1_1_Pentagon`: "GDI - Unexpected Events" -> "GDI - The Pentagon"
- `MAP:MAP_SP_GDI_1_2_Langley`: "GDI - Downed Airbase" -> "GDI - Langley AFB"
- `MAP:MAP_SP_GDI_1_3_Hampton`: "GDI - Reinforcements Depleted" -> "GDI - Hampton Roads"
- `MAP:MAP_SP_GDI_1_4_White_House`: "GDI - Take Back the White House" -> "GDI - The White House"
- `MAP:MAP_SP_GDI_2_1_Weapons_Factory`: "GDI - Chemical Incident" -> "GDI - Casabad"
- `MAP:MAP_SP_GDI_2_2_NOD_Port`: "GDI - Seizing the Shipment" -> "GDI - Alexandria"
- `MAP:MAP_SP_GDI_2_4_Nuke_Facility`: "GDI - Facility of Terror" -> "GDI - Cairo"
- `MAP:MAP_SP_GDI_3_1_Albania`: "GDI - Establishing a Foothold" -> "GDI - Croatia"
- `MAP:MAP_SP_GDI_3_3_Croatia`: "GDI - Intercepting Supplies" -> "GDI - Albania"
- `MAP:MAP_SP_GDI_3_4_Sarajevo`: "GDI - Crucible of the Holy Temple" -> "GDI - Sarajevo"
- `MAP:MAP_SP_GDI_4_1_Munich_Outskirts`: "GDI - Chaos Unfolds" -> "GDI - Munich"
- `MAP:MAP_SP_GDI_4_2_Stuttgart`: "GDI - City of Ruin" -> "GDI - Stuttgart"
- `MAP:MAP_SP_GDI_4_3_Cologne`: "GDI - On the Run" -> "GDI - Cologne"
- `MAP:MAP_SP_GDI_4_4_Berne`: "GDI - Turning the Tide" -> "GDI - Berne"
- `MAP:MAP_SP_GDI_5_1_Tower`: "GDI - The Beginning of the End" -> "GDI - Rome"
- `MAP:MAP_SP_GDI_5_2_Relay_Node`: "GDI - Dead in their Tracks" -> "GDI - Ground Zero"
- `MAP:MAP_SP_NOD_0_1_Prologue`: "Nod - A New Beginning" -> "Nod - Goddard Space Center"
- `MAP:MAP_SP_NOD_1_1_White_House`: "Nod - Monument of Vanity" -> "Nod - The White House"
- `MAP:MAP_SP_NOD_1_2_Andrews_AFB`: "Nod - Clearing the Skies" -> "Nod - Andrews AFB"
- `MAP:MAP_SP_NOD_1_3_Hampton`: "Nod - Silent and Deadly" -> "Nod - Hampton Roads"
- `MAP:MAP_SP_NOD_1_4_DCCity`: "Nod - City of Infidels" -> "Nod - Washington DC"
- `MAP:MAP_SP_NOD_2_1_BrazilianJungle`: "Nod - Our Secrets Exposed" -> "Nod - Amazon Desert"
- `MAP:MAP_SP_NOD_2_3_Coastal_Brazil`: "Nod - Guns of Hindrance" -> "Nod - Atlantic Coast"
- `MAP:MAP_SP_NOD_3_1_Slovenia`: "Nod - The Components of Salvation" -> "Nod - Slovenia"
- `MAP:MAP_SP_NOD_3_2_Sarajevo`: "Nod - Infidels on Holy Ground" -> "Nod - Sarajevo"
- `MAP:MAP_SP_NOD_4_1_Broken_Hill`: "Nod - Fallout" -> "Nod - Outback"
- `MAP:MAP_SP_NOD_4_2_Sydney_West`: "Nod - Unholy Alliance" -> "Nod - Sydney City Wall"
- `MAP:MAP_SP_NOD_4_4_Sydney_Interior`: "Nod - Evacuation Protocols" -> "Nod - Downtown Sydney"
- `MAP:MAP_SP_NOD_4_5_Ayers_Rock`: "Nod - A Traitor's Reward" -> "Nod - Ayers Rock"
- `MAP:MAP_SP_NOD_5_1_Nuke_Recovery`: "Nod - The Catalyst" -> "Nod - Northern Italy"
- `MAP:MAP_SP_NOD_5_2_Mapkey`: "Nod - The Keys of Ascension" -> "Nod - Italian Hills"
- `MAP:MAP_SP_NOD_5_5_The_Tower`: "Nod - Divine Grounds" -> "Nod - Kane's Tower"
- `MissionName:ALIEN_1_1`: "Diversion Tactics" -> "London"
- `MissionName:ALIEN_1_2`: "Indigenous Resistance" -> "Munich"
- `MissionName:ALIEN_1_3`: "Confiscate Information" -> "Croatia"
- `MissionName:ALIEN_1_4`: "Order Dismissed" -> "Threshold 19"
- `MissionName:GDI_1_1`: "Unexpected Events" -> "The Pentagon"
- `MissionName:GDI_1_2`: "Downed Airbase" -> "Langley AFB"
- `MissionName:GDI_1_3`: "Reinforcements Depleted" -> "Hampton Roads"
- `MissionName:GDI_1_4`: "Take Back the White House" -> "The White House"
- `MissionName:GDI_2_1`: "Chemical Incident" -> "Casabad"
- `MissionName:GDI_2_2`: "Seizing the Shipment" -> "Alexandria"
- `MissionName:GDI_2_3`: "Facility of Terror" -> "Cairo"
- `MissionName:GDI_3_1`: "Establishing a Foothold" -> "Croatia"
- `MissionName:GDI_3_2`: "Intercepting Supplies" -> "Albania"
- `MissionName:GDI_3_3`: "Crucible of the Holy Temple" -> "Sarajevo"
- `MissionName:GDI_4_1`: "Chaos Unfolds" -> "Munich"
- `MissionName:GDI_4_2`: "City of Ruin" -> "Stuttgart"
- `MissionName:GDI_4_3`: "On the Run" -> "Cologne"
- `MissionName:GDI_4_4`: "Turning the Tide" -> "Berne"
- `MissionName:GDI_5_1`: "The Beginning of the End" -> "Rome"
- `MissionName:GDI_5_2`: "Dead in their Tracks" -> "Ground Zero"
- `MissionName:GDI_Prologue`: "Secrets Unfold" -> "North Carolina Badlands"
- `MissionName:NOD_1_1`: "Monument of Vanity" -> "The White House"
- `MissionName:NOD_1_2`: "Clearing the Skies" -> "Andrews Air Force Base"
- `MissionName:NOD_1_3`: "Silent and Deadly" -> "Hampton Roads"
- `MissionName:NOD_1_4`: "City of Infidels" -> "Washington DC"
- `MissionName:NOD_2_1`: "Our Secrets Exposed" -> "Amazon Desert"
- `MissionName:NOD_2_2`: "Guns of Hindrance" -> "Atlantic Coast"
- `MissionName:NOD_3_1`: "The Components of Salvation" -> "Slovenia"
- `MissionName:NOD_3_2`: "Infidels on Holy Ground" -> "Sarajevo"
- `MissionName:NOD_4_1`: "Fallout" -> "Outback"
- `MissionName:NOD_4_2`: "Unholy Alliance" -> "Sydney City Wall"
- `MissionName:NOD_4_3`: "Evacuation Protocols" -> "Downtown Sydney"
- `MissionName:NOD_4_5`: "A Traitor's Reward" -> "Ayers Rock"
- `MissionName:NOD_5_1`: "The Catalyst" -> "Northern Italy"
- `MissionName:NOD_5_2`: "The Keys of Ascension" -> "Italian Hills"
- `MissionName:NOD_5_4`: "Divine Grounds" -> "Kane's Tower"
- `MissionName:NOD_Prologue`: "A New Beginning" -> "Goddard Space Center"

## 11. Loading screen (TW only)
`Rebuild_Tiberium_Noon.py` no longer ships the base's `data/aptui/loadscreen.*` (bin, imp, manifest, relo, version) and `data/aptui/aptsource/loadscreen.swf`, so the stock loading screen
(1.0 Apt.big, patch5 `loadscreen_5`) takes over. `loadscreencampaign.*` and `loadscreenimage.*` are untouched.

## Second list
### A. Mammoth Tank MK.II and the Eiffel
`FSC_GDIMammothTank_EP1` ("Mammoth Tank MK.II") and `FSC_NODEiffel` ("Eiffel"; there is no unit named Mammoth Mk IV or another Eiffel). Powers that deliver them: `FSC_SpecialPowerGDIRainingMammoths`
(Advanced Battle Lab) and `FSC_SpecialPowerNODDrillerPodSummonEiffel` (Temple): both wired (command, special power, OCL, object) in the data. The Uplink techs stay: other units still need each of them.
- `FSC_GDIMammothTank_EP1` removed from: `FR_AI_FSC_GDIOffensiveCrawler_DeployedCommandSet`, `FSC_GDIOffensiveCrawler_DeployedCommandSet`, `GDIReclamatorHubCommandSet`, `GDIReclamatorHubPVEGameModeCommandSet`, `GDIWarFactoryCommandSet`, `GDIWarFactoryPVEGameModeCommandSet`
- `FSC_NODEiffel` removed from: `FR_AI_FSC_NODOffensiveCrawler_DeployedCommandSet`, `FSC_NODOffensiveCrawler_DeployedCommandSet`, `NODDropZoneCommandSet`, `NODDropZonePVEGameModeCommandSet`, `NODWarmechFacilityCommandSet`, `NODWarmechFacilityPVEGameModeCommandSet`
- `FSC_GDIMammothTank_EP1`: `GameDependency` (Uplink tech prerequisite) removed.
- `FSC_NODEiffel`: `GameDependency` (Uplink tech prerequisite) removed.

### B. Mantis
- aerial `NODMantis` removed from: `AllUnitsConstruct_CommandSet`, `FR_AI_FSC_NODDefensiveCrawler_DeployedCommandSet`, `FSC_NODDefensiveCrawler_DeployedCommandSet`, `NeutralDropshipBayCommandSet`, `NODDropshipBayCommandSet`
- `FSC_NODMantis` (ground Mantis): new `GameDependency` NeededUpgrade `Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry` (the Defensive Uplink).
- Aerial `NODMantis` deleted: GameObject, `Command_ConstructNODMantis`, the four `NODMantisExperienceLevel_*`, the strings `Name/Desc/Type:NODMantis`; the `UnitModifierByName` for it was removed from the AI state `NODIsolation_FS` (an aircraft-preference list). No prerequisite or other asset referenced it.

### C. Epics in the hubs
- GDI: `GDIMARV`, `GDIMammothMK2` removed from `FSC_GDIOffensiveCrawler_DeployedCommandSet`, `FR_AI_FSC_GDIOffensiveCrawler_DeployedCommandSet`; they stay in the hub (`GDIReclamatorHubCommandSet` and its PVE copy).
- NOD: `NODRedeemer`, `NODDarkTwilight` removed from `FSC_NODOffensiveCrawler_DeployedCommandSet`, `FR_AI_FSC_NODOffensiveCrawler_DeployedCommandSet`; they stay in the hub (`NODWarmechFacilityCommandSet` and its PVE copy).

### D. Scrin
- `AlienMobileWarpBeaconCommandSet` (+ PVE copy): `AlienDevastatorWarship`, `AlienPlanetaryAssaultCarrier` added (they stay in the Warp Beacon).
- Scrin starting-money power (`FSC_EmergencyRequisitionsProviderAlien` -> `OCL_FSC_EmergencyRequisitionsAlien`, text "Ichor Allocation"): the OCL now creates the new `FSC_SupplyClickMoneyAlien` (a copy of `FSC_SupplyClickMoney` with `AutoDepositUpdate DepositAmount` 10000, the GDI and Nod power keep the 5000 one); `Desc:FSC_EmergencyRequisitionsAlien` now reads "Provides $10,000 in starting funds."

### E. Rhino and Thunderhead
- `FSC_GDIRhino`, `FSC_GDIThunderhead` removed from the GDI Defensive Crawler (+ AI copy) and the GDI Dropship Bay; added to `GDIReclamatorHubCommandSet`.
- `FSC_GDIRhino`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).
- `FSC_GDIRhino_Veteran`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).
- `FSC_GDIRhino_Elite`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).
- `FSC_GDIRhino_Heroic`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).
- `FSC_GDIThunderhead`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).
- `FSC_GDIThunderhead_Veteran`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).
- `FSC_GDIThunderhead_Elite`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).
- `FSC_GDIThunderhead_Heroic`: `GameDependency` NeededUpgrade `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` -> RequiredObject `GDIAdvancedLab` (Advanced Battle Lab).

### Text
- `Desc:GDIReclamatorHub` (Produces list of `GDIReclamatorHubCommandSet`): regenerated from the new queue.
- `Desc:NODWarmechFacility` (Produces list of `NODWarmechFacilityCommandSet`): regenerated from the new queue.
- `Desc:NODDropZone` (Produces list of `NODDropZoneCommandSet`): regenerated from the new queue.
- `Desc:FSC_GDIDefensiveCrawler_Deployed` (Produces list of `FSC_GDIDefensiveCrawler_DeployedCommandSet`): regenerated from the new queue.
- `Desc:FSC_NODDefensiveCrawler_Deployed` (Produces list of `FSC_NODDefensiveCrawler_DeployedCommandSet`): regenerated from the new queue.
- `Desc:FSC_GDIOffensiveCrawler_Deployed` (Produces list of `FSC_GDIOffensiveCrawler_DeployedCommandSet`): regenerated from the new queue.
- `Desc:FSC_NODOffensiveCrawler_Deployed` (Produces list of `FSC_NODOffensiveCrawler_DeployedCommandSet`): regenerated from the new queue.
- `Desc:FSC_GDISupportCrawler_StructureAircraft` (Produces list of `FSC_GDISupportCrawler_StructureAircraftCommandSet`): regenerated from the new queue.
- `Desc:FSC_NODSupportCrawler_StructureAircraft` (Produces list of `FSC_NODSupportCrawler_StructureAircraftCommandSet`): regenerated from the new queue.
- `Desc:GDIAdvancedLab`: Unlocks now also lists Rhino and Thunderhead (their requirement is the Advanced Battle Lab).


## 0.1.10: the Combat Support Airfields, ported from vanilla Kane's Wrath (item 6)

The vanilla KW objects `GDIAirSupport` ("Combat Support Airfield") and `NODAirSupport` ("Air Support Tower") are in the TW stream. Like in KW they repair and rearm
the faction's aircraft on four pads (2 x 2 `ParkingPlaceBehavior`, same player, no transports or summoned units) and cannot build them (vanilla KW text:
"Repairs and rearms, but cannot build, GDI/Nod aircraft"); their command set is the stock recall-all-aircraft command; vanilla prerequisite the faction airfield
(`GDIAirTower` / `NODHangar`), cost 500, power -5, the KW model, damage states, build-up animation, sounds and portrait.

**Where they are built:** the Support Crawler structure tab (`FSC_GDISupportCrawler_StructureAircraftCommandSet`, `FSC_NODSupportCrawler_StructureAircraftCommandSet`
and the AI copies `FR_AI_*`), right after the Tiberium Silo and the Wall Hub of earlier work. TW has no subfactions, so there are no aliases; the KW experience levels'
subfaction targets (ZOCOM, Steel Talons, Marked of Kane) were dropped. The queue order rules are untouched (structures are not units).

**How (`_Build/tools/port_kw_airfield_073.py`, reproducible from the owner's KW 1.2 install):**
1. Closure: every asset the two objects, their construct commands, command sets, experience levels and portraits reference, stopping at what TW stock or the
   0.1.9 stream already holds (38 references). KW-only: 320 assets.
2. Each KW-only asset was classified by its schema type hash. Same hash as TW = the compiled bytes are the TW layout: byte copies
   (Texture 9, W3DAnimation 7, W3DCollisionBox 30, W3DContainer 8, W3DHierarchy 9). Different hash = recompiled for TW from the KW decompile (KW SageRecover + KW game definition):
   AudioEvent 2, AudioFile 1, ExperienceLevelTemplate 2, GameObject 2, LogicCommand 2, LogicCommandSet 2, PackedTextureImage 3, W3DMesh 243.
3. TW conversions: draw model names get their `W3DContainer:` type (the decompile leaves it out); the KW portrait atlases `PackedImages_028/029/210` exist in TW
   with other images, so the KW ones are copied as `KWAF_PackedImages_028/029/210` and the three portraits point at them; the Air Support Tower's KW-only select
   sound (`NOD_AirSupportTower_Select`, its audio data is in no TW stream) is substituted by the TW Hangar's `NOD_HangarSelect` (the one substitute); the GDI
   select sound's audio file is already in the stream, so its event was recompiled.
4. The KW files stay in the local, git-ignored asset library `_assets/kw-airfield` (decompile, TW XML, the byte-copy reference stream `bin/kw_airfield.manifest`);
   nothing of KW is committed or published.

**Build `compile-112-073`:** one compile; 4 changed assets (the four command sets), 255 compiled and 66 byte-copied assets appended,
26,284 byte-identical; every reference of every ported asset resolves. Proof `_Build/tools/verify_b13_073.py` (`_Build/reports/verify-b13-073.json`).
Strings: `Name/Type/Desc:GDIAirSupport` and `:NODAirSupport` (KW names). **Owner test:** build both from a deployed Support Crawler after an Airfield / Air Tower; aircraft land, repair and rearm on them; the model and portrait show.
