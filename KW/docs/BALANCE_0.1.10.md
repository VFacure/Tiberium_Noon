# Balance and roster changes, KW 0.1.10

Build `compile-noon-012` (Tiberium Noon KW **0.1.10**, which also carries the earlier crash fix, `docs/CRASH_C42.md`).
Source edits: `tools/author_c43.py` (record `reports/c43-authoring.json`). Proof: `tools/validate_c43.py`
(`reports/c43-validation.json`, decompile-and-diff against `compile-noon-011`), `tools/validate_queue_order.py`
(`docs/QUEUE_ORDER.md`) and the pipeline validators. The TW edition gets the same numbers from the TW maintainer
(`TW/docs/BALANCE_0.1.10.md`). Frozen TW golden inputs are never edited: the three weapons and four command sets that live
there got converted copies (`_Build/source/kw-converted/c43_*.xml`, registered in `_Build/reports/source-conversion-map.json`).
Subfaction objects (Steel Talons, ZOCOM, Black Hand, Marked of Kane, Reaper-17, Traveler-59) are regenerated from the main
objects on every build, so every change below reaches them.

## The calls made where the order left a detail open

- **Damage types (item 1).** Every weapon of each unit: the Lancer has one (`FSC_GDIZoneLancerLaserRefractor`); the Defender fires one projectile whose damage lives in its warhead (`GDIZoneDefenderSonicCannonWarhead`). The Zone Trooper's railgun is already CANNON (checked, unchanged).
- **Lancer vs Defender (item 3).** Compared **per squad as trained** (Defender squad 4 soldiers, Lancer squad 2), in damage per second. Firing cycle = PreAttackDelay (per shot) + FiringDuration + ClipReloadTime, averages: Defender 0.1 + 2.0 + 0.45 = **2.55 s**; Lancer 1.0 + 1.5 + 1.5 = **4.0 s**. Lancer damage 825 x 0.8 = **660**, so 2 x 660 / 4.0 = **330 DPS** per squad. Defender damage = 330 x 2.55 / 4 = **210.375** per shot. In the KW armour templates LASER and BLAST are both at the 100 % default on every generic armour class, so one number equalises infantry, vehicles and structures once the Defender's own target scalars are gone: its warhead's 35 % / 50 % vs structures and 150 % vs Tiberium-based infantry/vehicles were removed (the Lancer has none). Its 1200 % vs Tiberium crystals (clearing fields) stays. Direct-hit damage is equal; the Defender keeps its splash (radius 40 vs the Lancer's 15), so it stays better against clumps.
- **Aircraft:** equality is **impossible**. The Defender's cannon is `ANTI_GROUND` and cannot target aircraft; the Lancer can. Making Defenders anti-air was not asked, so it was not done.
- **Barracks (item 4):** already true in KW. The Zone Commando (`GDICommando`, shown "Zone Commando") and the Zone Defenders (`GDIZoneDefenderSquad`) are in `GDIBarracksCommandSet` (and its PVE copy), and both stay in the Defensive Crawler roster. No change.
- **"GDI Resonator" (item 5)** = the **Arbalest** (`FSC_GDIArbalest`): its model is `FSC_GSL_STRUCTUREG_RESONATOR_SKN` and its abilities are "Activate/De-Activate Resonator". No unit is named Resonator. All four of its weapons x1.2.
- **Falcon fire rate x1.5:** every firing delay of its two weapons (normal and Thermobaric) divided by 1.5 (ClipReloadTime 3-3.2 s -> 2-2.1333 s; they have no other delay).
- **Silos:** the GDI and Nod silos (`GDITiberiumSilo`, `NODTiberiumSilo`) are the objects the crawlers build and the AI gets free, and the subfaction silos alias them. Storage = `DistributedMoney Capacity`. The neutral map silo (`TiberiumSilo`) belongs to no faction and is unchanged. These values supersede the earlier silo health (`tools/validate_balance_c35.py` stays the historical proof of the earlier build pair).
- **Armadillo:** both forms (`GDIArmadillo`, `GDIArmadilloDeployed`). **Widow:** `FSC_NODWidow`.
- **Combat Support Airfields (item 6):** the stock KW objects `GDIAirSupport` ("Combat Support Airfield") and `NODAirSupport` ("Air Support Tower") already compile into the build (stock binaries: art, sounds, docking for the faction's aircraft, the vanilla prerequisite of the faction's airfield) but no queue offered them. Their stock build commands now sit next to the silos in both Support Crawlers' structure tab, player and AI copies. Subfaction crawlers use the same command sets.
- **Walls (item 7):** "the Crawler Defensive queues" read as the defence (structure) tab of **every** crawler, the tab item 6 calls the Support Crawler's DEFENCE queue. The faction wall hub (`Command_ConstructGDIWallHub`, `Command_NOD_BuildWallHub`) is next to the silos in all six crawlers and their six AI copies.
- **AI opening silos (item 8):** in KW the silos were seeded by a chain (the AI crawler's timed OCL -> a short-lived pattern object -> its own timed OCL -> the silos). The owner's test shows it does not deliver. The TW edition places them straight from the power-plant dispatch's object creation list, and the owner has seen that work. KW now does the same: `FR_OCL_SelectInitialCrawlerGDI/NOD` places the faction silo twice, at (-110, +75) and (-110, -75) from the crawler, gated like the crawler (skirmish AI only), and creates `FR_AIOpeningSilosMarker` so the old chain (kept for an AI whose first crawler arrives another way) cannot add two more. The failing link of the old chain is not proven offline; the replacement is the one proven live in TW. (The TW check is the TW maintainer's.)
- **Construction range (item 9):** `ProjectedBuildabilityInfo Radius` 500 -> 250 on the six deployed crawlers and their six AI copies.
- **Mission names (item 10):** KW needs no change: none of the 93 `MAP:` labels differs from stock KW, and no added label shadows one.
- **Mammoth Mk IV / Eiffel (A):** KW has no "Mammoth Mk IV" (`FSC_GDIMammothMKIV` is not compiled into KW); the KW counterpart with a delivery power is the **Mammoth Tank MK.II** (`FSC_GDIMammothTank_EP1`). The **Eiffel** is a **Nod** unit (`FSC_NODEiffel`), not GDI. Both left every queue (War Factory, Reclamator Hub, Drop Zone, Warmech Facility, Offensive Crawlers, PVE and AI copies). Delivery verified in data: the Mammoth Tank MK.II by **Raining Mammoths** (`FSC_SpecialPowerGDIRainingMammoths`, hosted on the Advanced Battle Lab, drop-pod chain to the unit); the Eiffel by the **Eiffel Tower** driller pod (`FSC_SpecialPowerNODDrillerPodSummonEiffel`, Temple of Nod and the player spell book). Their uplink prerequisite (`NeededUpgrade` of the vehicle uplink) was removed; the vehicle uplinks themselves stay (they unlock the rest of the vehicle roster). Their descriptions now name the power that delivers them.
- **Mantis (B):** the ground Mantis is `FSC_NODMantis` ("Mantis", light vehicle). New build command `Command_C43_ConstructFSC_NODMantis` in the Nod Defensive Crawler (player and AI) and so in the Nod Dropship Bay; it requires the Defensive uplink (`Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry`). The aerial Mantis `NODMantis` is **deleted**: the object, its build command and its four experience templates are left out of the compile (`tools/compile_core.py` `C43_REMOVED`); it left the Nod Defensive Crawler, both Dropship Bays and the debug list; its AI mix share, its Global Conquest strike-force element and the `NODIsolation_FS` preference now name the ground Mantis. Its labels stay in the CSF because the ground Mantis shares the "Mantis" text.
- **Epics to the hubs (C):** MARV, Mammoth Walker MK.II, Redeemer Warmech and Dark Twilight left the Offensive Crawlers (player and AI); none was in a War Factory or Drop Zone. The Reclamator Hub and the Warmech Facility ("Redeemer Engineering Facility" in KW) already build them, with their tech requirements unchanged.
- **Scrin (D):** the Mobile Warp Beacon (`AlienMobileWarpBeacon`, the Scrin mobile warp unit; it has an AIRCRAFT queue) builds the Planetary Assault Carrier and the Devastator Warship, with their stock prerequisites. The Scrin "Supply Requisition" spell now creates its own money object `FSC_C43_SupplyClickMoneyAlien` (+10,000); GDI and Nod keep +5,000; the Scrin text says $10,000.
- **Rhino and Thunderhead (E):** only in the Reclamator Hub (player and PVE); off the Defensive Crawlers and the Dropship Bay; prerequisite = the Advanced Battle Lab (`GDIAdvancedLab`) instead of the infantry uplink.
- **Dropship Bay (item 2):** the bay (`GDICDMTower*` / `NODCDMTower*`, INFANTRY and VEHICLE queues) builds exactly the faction's Defensive Crawler units in the same order: infantry, the crawler's light-vehicle pool (Harvester and MCV included), the roster units. Before, GDI lacked the Zone Defenders and all core infantry. Lists in `docs/QUEUE_ORDER.md` and `reports/queue-order-c43.json`.
- **AI tables:** the earlier unit mix (`tools/author_subfaction_ai.py` `MIX`) no longer lists the Mammoth Tank MK.II and the Eiffel, and names the ground Mantis; the AI looks the factory up per unit, so it finds the moved units (epics, Rhino, Thunderhead) at their new place. The Firestorm team states `FSC_GDIMammothTank_EP1` / `FSC_NODEiffel` exist but no personality uses them.
- **Texts:** the "Produces" lists of the War Factory, Reclamator Hub, Drop Zone, Warmech Facility and the Offensive/Defensive Crawlers were rebuilt from their new queues (alphabetical, eight shown, "and N more").

## Item 3 table (damage per second per squad, direct hit)

| Armour class | Template | Resistances | Lancer old | Lancer new | Defender old | Defender new | Result |
|---|---|---|---|---|---|---|---|
| Infantry (rifle squads) | `GenericInfantryArmor` | CANNON 15% / LASER 100% / BLAST 100% | 62 | 330 | 32 | 330 | equal |
| Infantry (light: militants) | `GenericLightInfantryArmor` | CANNON 20% / LASER 100% / BLAST 100% | 82 | 330 | 42 | 330 | equal |
| Infantry (heavy: Zone units) | `GenericHeavyTrooperArmor_TiberiumInfused` | CANNON 5% / LASER 100% / BLAST 100% | 21 | 330 | 11 | 330 | equal |
| Vehicles | `GenericVehicleArmor` | CANNON 100% / LASER 100% / BLAST 100% | 412 | 330 | 212 | 330 | equal |
| Structures (power plant class) | `GenericBuildingArmor` | CANNON 75% / LASER 100% / BLAST 100% | 309 | 330 | 56 | 330 | equal |
| Structures (barracks class) | `GenericMediumBuildingArmor` | CANNON 100% / LASER 100% / BLAST 100% | 412 | 330 | 74 | 330 | equal |
| Aircraft | `GenericAircraftArmor` | CANNON 100% / LASER 100% / BLAST 100% | 412 | 330 | 0 (cannot target air) | 0 (cannot target air) | **impossible**: the Defender cannon is ANTI_GROUND only |

Old Defender figures against Tiberium-based (Scrin) infantry and vehicles were 1.5x the table; the new ones equal the Lancer's.

**Watch in the live test:** the damage-type change of item 1 is the bigger change. Infantry armour resists CANNON to
5-20 % but takes LASER and BLAST at 100 %, so against infantry both squads now hit 4-30x harder than in 0.1.9 (Lancer
vs Zone troops 21 -> 330), while against vehicles the Lancer loses 20 % and the Defender gains 55 %. This is what the
owner's numbers produce; if the anti-infantry jump is too much, the knob is the damage type or the infantry armours'
LASER/BLAST percentages, not the per-shot damage.

## Every changed value (before -> after)

| Asset | Field | Before | After |
|---|---|---|---|
| `FSC_GDIZoneLancerLaserRefractor` | DamageNugget Damage | 825 | 660 |
| `FSC_GDIZoneLancerLaserRefractor` | DamageNugget DamageType | CANNON | LASER |
| `GDIZoneDefenderSonicCannonWarhead` | DamageNugget Damage | 135 | 210.375 |
| `GDIZoneDefenderSonicCannonWarhead` | DamageNugget DamageType | CANNON | BLAST |
| `GDIZoneDefenderSonicCannonWarhead` | DamageScalarDetails STRUCTURE (not TIBERIUM_BASED) | 35% | removed (100%) |
| `GDIZoneDefenderSonicCannonWarhead` | DamageScalarDetails STRUCTURE TIBERIUM_BASED () | 50% | removed (100%) |
| `GDIZoneDefenderSonicCannonWarhead` | DamageScalarDetails INFANTRY TIBERIUM_BASED () | 150% | removed (100%) |
| `GDIZoneDefenderSonicCannonWarhead` | DamageScalarDetails VEHICLE TIBERIUM_BASED () | 150% | removed (100%) |
| `GDIFalconRocketWeapon` | ClipReloadTime MinSeconds | 3s | 2s |
| `GDIFalconRocketWeapon` | ClipReloadTime MaxSeconds | 3.2s | 2.1333s |
| `GDIFalconThermobaricRocketWeapon` | ClipReloadTime MinSeconds | 3s | 2s |
| `GDIFalconThermobaricRocketWeapon` | ClipReloadTime MaxSeconds | 3.2s | 2.1333s |
| `FSC_GDIArbalestGravityLaserA` | DamageNugget Damage | 1500 | 1800 |
| `FSC_GDIArbalestGravityLaserB` | DamageNugget Damage | 1500 | 1800 |
| `FSC_GDIArbalestHeatRayA` | DamageNugget Damage | 200 | 240 |
| `FSC_GDIArbalestHeatRayB` | DamageNugget Damage | 200 | 240 |
| `GDITiberiumSilo` | DistributedMoney Capacity | 6000 | 12000 |
| `GDITiberiumSilo` | ActiveBody MaxHealth | 6000 | 24000 |
| `NODTiberiumSilo` | DistributedMoney Capacity | 6000 | 12000 |
| `NODTiberiumSilo` | ActiveBody MaxHealth | 6000 | 24000 |
| `GDIArmadillo` | ActiveBody MaxHealth | 3400 | 5100 |
| `GDIArmadilloDeployed` | ActiveBody MaxHealth | 3400 | 5100 |
| `FSC_NODWidow` | ActiveBody MaxHealth | 8000 | 16000 |
| `FSC_GDIDefensiveCrawler_Deployed` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FR_AI_FSC_GDIDefensiveCrawler_Deployed` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FSC_GDIOffensiveCrawler_Deployed` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FR_AI_FSC_GDIOffensiveCrawler_Deployed` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FSC_GDISupportCrawler_StructureAircraft` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FR_AI_FSC_GDISupportCrawler_StructureAircraft` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FSC_NODDefensiveCrawler_Deployed` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FR_AI_FSC_NODDefensiveCrawler_Deployed` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FSC_NODOffensiveCrawler_Deployed` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FR_AI_FSC_NODOffensiveCrawler_Deployed` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FSC_NODSupportCrawler_StructureAircraft` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FR_AI_FSC_NODSupportCrawler_StructureAircraft` | ProjectedBuildabilityInfo Radius | 500 | 250 |
| `FSC_GDIMammothTank_EP1` | GameDependency NeededUpgrade | Upgrade_FSC_GDIOrbitalCommandUplink_Vehicle | removed (not buildable; delivered by its support power) |
| `FSC_NODEiffel` | GameDependency NeededUpgrade | Upgrade_FSC_NODSubterraneanOperationsUplink_Vehicle | removed (not buildable; delivered by its support power) |
| `FSC_GDIRhino` | GameDependency | NeededUpgrade Upgrade_FSC_GDIOrbitalCommandUplink_Infantry | RequiredObject GDIAdvancedLab |
| `FSC_GDIThunderhead` | GameDependency | NeededUpgrade Upgrade_FSC_GDIOrbitalCommandUplink_Infantry | RequiredObject GDIAdvancedLab |
| `FSC_NODMantis` | GameDependency | (none) | NeededUpgrade Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry |
| `FSC_C43_SupplyClickMoneyAlien (copy of FSC_SupplyClickMoney)` | AutoDepositUpdate DepositAmount | 5000 | 10000 |

Queue changes (membership and order): `reports/command-queue-overrides-c43.json`; the order in `docs/QUEUE_ORDER.md`.

## Owner test (KW)

1. Skirmish against Hard/Brutal AIs, 5+ minutes (also the earlier crash test): no crash; each AI gets two silos beside its first crawler.
2. Zone Lancers vs Zone Defenders: similar damage on infantry, vehicles and buildings; Lancers hit aircraft, Defenders do not.
3. Dropship Bay (capture one): the same units as the Defensive Crawler, same order; Nod shows the ground Mantis after the Defensive uplink.
4. Crawlers: half the build radius; walls in every crawler's structure tab; Combat Support Airfield / Air Support Tower in the Support Crawler's.
5. Raining Mammoths and the Eiffel Tower power deliver their units; neither unit is in any queue; the epics only at the Reclamator Hub / Warmech Facility; Rhino and Thunderhead at the Reclamator Hub after the Advanced Battle Lab.
6. Scrin: carrier and warship from the Mobile Warp Beacon; Supply Requisition gives 10,000.
