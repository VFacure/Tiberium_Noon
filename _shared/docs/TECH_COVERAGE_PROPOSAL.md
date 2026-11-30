# Tech coverage proposal (both editions)

**Status: proposal, waiting for the owner's approval. Nothing here is implemented, and no game data was changed to write it.**

The owner's rule: every unit should be affected by at least **two** techs or upgrades. When a unit has fewer, give it one
more existing tech that fits. Add a new tech only when no existing one fits. Do not touch units that already have two.
Every change is made in both games.

This document gives the current coverage of every skirmish unit in both editions, a proposal for each unit below two, the
mirrored TW/KW plan, and the balance risks. It ends with what the analysis could not see.

## Summary

- **134 skirmish units** across the three main factions, and **80 buyable techs**, counted from the real data of both
  editions (method below).
- **TW and KW are identical.** All 134 units have the same counted techs in both editions. The one difference is a
  cosmetic-only reference on the KW Phantom. In KW the six subfactions (Steel Talons, ZOCOM, Black Hand, Marked of
  Kane, Reaper-17, Traveler-59) play their family's roster with its techs, and no unit reads a subfaction upgrade, so
  their coverage is their family's. TW has no subfactions.
- **22 units are below two**: 5 GDI, 14 Nod, 3 Scrin. Nod is short because two of its broad techs stop at the addon
  units: Electromagnetic Plating covers only the addon vehicles and aircraft, and Cybernetic Augmentation skips the
  Shrine and addon infantry. GDI's equivalent, Adaptive Armor, already reaches every GDI combat vehicle and the
  Harvester.
- **Every proposal uses an existing tech. No new tech is needed.** Three techs cover 15 of the 22 units: Electromagnetic
  Plating (10 Nod vehicles), Cybernetic Augmentation (4 Nod infantry) and Railgun Accelerator (the Zone Trooper).
- **The owner's example, the GDI Support Crawler and Thermobaric Missiles**, is a real mirror gap, though the crawler
  already counts two techs. Its upgraded rockets are unlocked by Weaponized Support Crawlers itself. The Nod Support
  Crawler's upgraded rockets come from Nod's three missile techs. Proposal G6 moves the GDI upgrade onto Thermobaric
  Missiles.

## How this was measured

The analyzer is in `_shared/tools/tech_coverage/`. It reads the source; it does not use the compiled `.big`.

- **TW data:** the decompiled Firestorm 1.12 base (`TW/_Build/decompiled/base112.zip`) overlaid with the edition's
  authored assets (`TW/_Build/source/assets`).
- **KW data:** `KW/_Build/recovered-native`, then `source/kw-converted`, `source/kw-generated` and `source/assets`.
  KW keeps most weapons, upgrades and command sets only in compiled inputs, so those come from TW. 133 of the 134 KW unit
  objects are KW's own files (75 `kw-converted`, 58 `source/assets`). The 134th is the Warp Sphere's Razorback spawner,
  read from TW. `KW/docs/PARITY_AUDIT.md` records that the compiled KW gameplay matches TW.
- **Units:** what the skirmish producers can build: Barracks, War Factory, Airfield, Reclamator Hub, Hand of Nod, War
  Factory and Air Tower of Nod, Secret Shrine, Drop Zone, Portal, Warp Chasm, Gateway, Warp Sphere, Mobile Warp Beacon,
  and the deployed crawlers. The six crawlers themselves are included too. Campaign-only (`PVEGameMode`) and
  Reinforcement Bay objects are left out.
- **Techs:** every upgrade with a cost, bought from a command on a structure or on a unit. Seven stock Tiberium Wars
  purchase commands are missing from the decompiled data because Firestorm never overrode them, so they are mapped by
  their stock names: Railgun Tech, Blink Pack, the Reactor Forcefield Generator, Dozer Blades, EMP Burst, Tiberium
  Infusion and the Stratofighter Booster.
- **A tech counts for a unit** when the unit or anything it is made of reacts to it: its squad members, deployed and
  transforming forms, weapons, projectiles and spawned drones. The tech must be bought by the unit's own faction, and the
  reacting module must change gameplay:
  - **Counted:** attribute modifiers, armor sets, max health, auto-heal, stealth, status bits (these switch the weapon),
    and death or banner effects.
  - **Not counted, listed as cosmetic-only:** sound loops, sub-object (mesh) switches, upgrade icons, Global Conquest
    armory lists, and model-condition flags that no weapon, armor or locomotor reads.
  - **Not counted at all:** prerequisite blocks (the Uplink upgrades are build unlocks, not effects) and target filters.
- **Ability unlocks:** seven unit/tech pairs are counted as abilities: EMP Grenades (Grenadier), Stratofighter Booster
  (Firehawk), Blink Pack (Shock Trooper), Disruption Modules (Terror Drone, Nod Harvester) and EMP Burst (Scorpion Buggy,
  Pummeler). The repository shows the unit side of each (the model condition, sub-object or stealth module). The gate
  itself sits in stock Tiberium Wars data that the repository does not contain.
- **A unit's own purchases** count too, marked separately: the Avatar's four upgrades, the Behemoth's three weapons and
  the Venom's stealth.
- **MCV counts** for GDI and Nod include the techs of the crawler forms the MCV references. They are listed but are not
  a target.

To re-run it from any working folder (it writes its JSON there):

```powershell
python <repo>\_shared\tools\tech_coverage\analyze.py TW
python <repo>\_shared\tools\tech_coverage\analyze.py KW
python <repo>\_shared\tools\tech_coverage\finalize.py TW
python <repo>\_shared\tools\tech_coverage\finalize.py KW
python <repo>\_shared\tools\tech_coverage\tables.py      # writes tables.md, the tables below
```

After an implementation, the same run must show every proposed unit at two or more in both editions.

## The techs

What each faction can buy, where it is bought, and its price. The data is identical in both editions. The *Uplink*
upgrades unlock crawler production and are not counted as effects. `GDIJuggernaught`, `NODAvatar`, `NODVenom` and
`NODObelisk` sell their own upgrades.

| Faction | Tech (internal id) | Bought at | Cost | Time |
|---|---|---|---|---|
| GDI | Adaptive Armor (`Upgrade_AdaptiveArmor`) | `GDIAdvancedLab` | $3500 | 105s |
| GDI | Behemoth Grenade Launcher (`Upgrade_BehemothGrenadeLauncher`) | `GDIJuggernaught` | $900 | 10s |
| GDI | Behemoth Railguns (`Upgrade_BehemothRailguns`) | `GDIJuggernaught` | $1300 | 10s |
| GDI | Behemoth Rocket Pod (`Upgrade_BehemothRocketPod`) | `GDIJuggernaught` | $400 | 10s |
| GDI | Ceramic Armor (`Upgrade_CeramicArmor`) | `GDIArmory` | $1500 | 45s |
| GDI | EMP Grenades (`Upgrade_EMPGrenades`) | `GDICommandPost` | $1000 | 30s |
| GDI | Orbital Command Uplink Aircraft (`Upgrade_FSC_GDIOrbitalCommandUplink_Aircraft`) | `FSC_GDISupportCrawler_StructureAircraft` | $2000 | 5s |
| GDI | Orbital Command Uplink Infantry (`Upgrade_FSC_GDIOrbitalCommandUplink_Infantry`) | `FSC_GDIDefensiveCrawler_Deployed` | $2000 | 5s |
| GDI | Orbital Command Uplink Vehicle (`Upgrade_FSC_GDIOrbitalCommandUplink_Vehicle`) | `FSC_GDIOffensiveCrawler_Deployed` | $2000 | 5s |
| GDI | Weaponized Defensive Crawlers (`Upgrade_FSC_GDIWeaponizedDefensiveCrawlers`) | `FSC_GDIDefensiveCrawler_Deployed` | $2000 | 20s |
| GDI | Weaponized Offensive Crawlers (`Upgrade_FSC_GDIWeaponizedOffensiveCrawlers`) | `FSC_GDIOffensiveCrawler_Deployed` | $2000 | 20s |
| GDI | Weaponized Support Crawlers (`Upgrade_FSC_GDIWeaponizedSupportCrawlers`) | `FSC_GDISupportCrawler_StructureAircraft` | $2000 | 20s |
| GDI | Firehawk Stratofighter Booster (`Upgrade_FirehawkStratofighterBooster`) | `GDIAirTower` | $1500 | 45s |
| GDI | Air Supremacy (`Upgrade_GDIAirSupremacy`) | `GDIAirTower` | $2000 | 60s |
| GDI | GDI Armory Railgun Tech (`Upgrade_GDIArmoryRailgunTech`) | `GDIArmory` | $4000 | 120s |
| GDI | GDI Armory Railgun Tech Accelerator (`Upgrade_GDIArmoryRailgunTechAccelerator`) | `GDIAdvancedLab` | $2500 | 75s |
| GDI | GDI Armory Sonic Weaponry (`Upgrade_GDIArmorySonicWeaponry`) | `GDISpaceCommandUplink` | $3000 | 90s |
| GDI | Battle Drone (`Upgrade_GDIBattleDrone`) | `GDICommandPost` | $1500 | 45s |
| GDI | Composite Packs (`Upgrade_GDICompositePacks`) | `GDICommandPost` | $1500 | 45s |
| GDI | Enhanced Resonance Tech (`Upgrade_GDIEnhancedResonanceTech`) | `GDISpaceCommandUplink` | $2500 | 75s |
| GDI | Field Suits (`Upgrade_GDIFieldSuits`) | `GDICommandPost` | $1000 | 30s |
| GDI | HE Ammo (`Upgrade_GDIHEAmmo`) | `GDIMedicalBay` | $2000 | 60s |
| GDI | Laser Range Finder Upgrade (`Upgrade_GDILaserRangeFinderUpgrade`) | `GDIMedicalBay` | $2500 | 75s |
| GDI | Overkill (`Upgrade_GDIOverkill`) | `GDIAdvancedLab` | $2500 | 35s |
| GDI | Self Repair (`Upgrade_SelfRepair`) | `GDIMedicalBay` | $2500 | 75s |
| GDI | Sonic Repulsion Field (`Upgrade_SonicRepulsionField`) | `GDIArmory` | $2500 | 75s |
| GDI | Thermobaric Missiles (`Upgrade_ThermobaricMissiles`) | `GDIArmory` | $3500 | 105s |
| NOD | Activate Venom Stealth (`Upgrade_ActivateVenomStealth`) | `NODVenom` | $100 | 5s |
| NOD | Avatar Beam Cannon (`Upgrade_AvatarBeamCannon`) | `NODAvatar` | $1400 | 10s |
| NOD | Avatar Commandeer (`Upgrade_AvatarCommandeer`) | `NODTemple` | $2000 | 60s |
| NOD | Avatar Energy Shield (`Upgrade_AvatarEnergyShield`) | `NODAvatar` | $1200 | 10s |
| NOD | Avatar Invisibility (`Upgrade_AvatarInvisibility`) | `NODAvatar` | $800 | 10s |
| NOD | Avatar Web Launcher (`Upgrade_AvatarWebLauncher`) | `NODAvatar` | $1000 | 10s |
| NOD | Black Hand Black Templars Upgrade (`Upgrade_BlackHandBlackTemplarsUpgrade`) | `NODSecretShrine` | $1500 | 45s |
| NOD | Black Hand Secret Shrine Purifying Flame (`Upgrade_BlackHandSecretShrinePurifyingFlame`) | `NODSecretShrine` | $2500 | 75s |
| NOD | Blue Tiberium Catalyst (`Upgrade_BlueTiberiumCatalyst`) | `NODTiberiumLiquidationFacility` | $2500 | 75s |
| NOD | Contamination Field (`Upgrade_ContaminationField`) | `NODTiberiumLiquidationFacility` | $2000 | 60s |
| NOD | Cybernetic Augmentation (`Upgrade_CyberneticAugmentation`) | `NODHandOfNOD` | $3000 | 90s |
| NOD | Electromagnetic Plating (`Upgrade_FSC_NODElectromagneticPlating`) | `NODTemple` | $3000 | 90s |
| NOD | Red Tiberium Core (`Upgrade_FSC_NODRedTiberiumCore`) | `NODTiberiumLiquidationFacility` | $1500 | 45s |
| NOD | Subterranean Operations Uplink Aircraft (`Upgrade_FSC_NODSubterraneanOperationsUplink_Aircraft`) | `FSC_NODSupportCrawler_StructureAircraft` | $2000 | 5s |
| NOD | Subterranean Operations Uplink Infantry (`Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry`) | `FSC_NODDefensiveCrawler_Deployed` | $2000 | 5s |
| NOD | Subterranean Operations Uplink Vehicle (`Upgrade_FSC_NODSubterraneanOperationsUplink_Vehicle`) | `FSC_NODOffensiveCrawler_Deployed` | $2000 | 5s |
| NOD | Weaponized Defensive Crawlers (`Upgrade_FSC_NODWeaponizedDefensiveCrawlers`) | `FSC_NODDefensiveCrawler_Deployed` | $2000 | 20s |
| NOD | Weaponized Offensive Crawlers (`Upgrade_FSC_NODWeaponizedOffensiveCrawlers`) | `FSC_NODOffensiveCrawler_Deployed` | $2000 | 20s |
| NOD | Weaponized Support Crawlers (`Upgrade_FSC_NODWeaponizedSupportCrawlers`) | `FSC_NODSupportCrawler_StructureAircraft` | $2000 | 20s |
| NOD | Firestorm Ignition (`Upgrade_FirestormIgnition`) | `NODTechAssemblyPlant` | $3500 | 105s |
| NOD | Laser Fencing (`Upgrade_LaserFencing`) | `NODTechAssemblyPlant` | $2500 | 75s |
| NOD | Banshee Explosive Mixture (`Upgrade_NODBansheeExplosiveMixture`) | `NODHangar` | $2000 | 60s |
| NOD | Chemical Plant Blue Tib Core (`Upgrade_NODChemicalPlantBlueTibCore`) | `NODTiberiumLiquidationFacility` | $3500 | 105s |
| NOD | Disruption Modules (`Upgrade_NODDisruptionModules`) | `NODTemple` | $1500 | 45s |
| NOD | Dozer Blades (`Upgrade_NODDozerBlades`) | `NODOperationsCenter` | $2000 | 60s |
| NOD | Emp Burst (`Upgrade_NODEmpBurst`) | `NODOperationsCenter` | $1000 | 30s |
| NOD | Quad Turrets (`Upgrade_NODQuadTurrets`) | `NODOperationsCenter` | $2000 | 60s |
| NOD | Stealth Generator (`Upgrade_NODStealthGenerator`) | `NODHangar` | $1500 | 45s |
| NOD | NOD Tech Center Tib Core Missiles (`Upgrade_NODTechCenterTibCoreMissiles`) | `NODTechAssemblyPlant` | $2500 | 75s |
| NOD | Tech Center Charged Particle Beam (`Upgrade_NodTechCenterChargedParticleBeam`) | `NODSecretShrine` | $1500 | 45s |
| NOD | Obelisk Dark Crystal (`Upgrade_ObeliskDarkCrystal`) | `NODObelisk` | $300 | 30s |
| NOD | Propaganda Buff (`Upgrade_PropagandaBuff`) | `NODOperationsCenter` | $1000 | 30s |
| NOD | Purifying Laser (`Upgrade_PurifyingLaser`) | `NODTemple` | $2500 | 35s |
| NOD | Tiberium Infusion (`Upgrade_TiberiumInfusion`) | `NODSecretShrine` | $1500 | 45s |
| Scrin | Advanced Production (`Upgrade_AdvancedProduction`) | `AlienSignalTransmitter` | $3000 | 90s |
| Scrin | Advanced Articulators (`Upgrade_AlienAdvancedArticulators`) | `AlienStatisChamber` | $1500 | 45s |
| Scrin | Ion Atmosphere (`Upgrade_AlienIonAtmosphere`) | `AlienStormObelisk` | $2000 | 60s |
| Scrin | Minor Forcefield Generator (`Upgrade_AlienMinorForcefieldGenerator`) | `AlienControlCenter` | $1500 | 45s |
| Scrin | Reactor Forcefield Generator (`Upgrade_AlienReactorForcefieldGenerator`) | `AlienReactor` | $3000 | 90s |
| Scrin | Shock Trooper Blink Pack (`Upgrade_AlienShockTrooperBlinkPack`) | `AlienStatisChamber` | $1500 | 45s |
| Scrin | Shock Trooper Shock Pods (`Upgrade_AlienShockTrooperShockPods`) | `AlienControlCenter` | $1500 | 45s |
| Scrin | Blue Ichor Infusion (`Upgrade_BlueIchorInfusion`) | `AlienReactor` | $4000 | 120s |
| Scrin | Channeling Network (`Upgrade_ChannelingNetwork`) | `AlienControlCenter` | $1500 | 45s |
| Scrin | Corrosive Ichor (`Upgrade_CorrosiveIchor`) | `AlienReactor` | $3000 | 90s |
| Scrin | Ichor Plating (`Upgrade_IchorPlating`) | `AlienStatisChamber` | $1500 | 45s |
| Scrin | Ion EMP Storm (`Upgrade_IonEMPStorm`) | `AlienStormObelisk` | $1000 | 30s |
| Scrin | Ion Retribution (`Upgrade_IonRetribution`) | `AlienStormObelisk` | $1500 | 45s |
| Scrin | Ion Shields (`Upgrade_IonShields`) | `AlienReactor` | $2500 | 75s |
| Scrin | Ion Storm Armor (`Upgrade_IonStormArmor`) | `AlienStormObelisk` | $3000 | 90s |
| Scrin | Overlords Blessing (`Upgrade_OverlordsBlessing`) | `AlienSignalTransmitter` | $2000 | 60s |
| Scrin | Overlords Calling (`Upgrade_OverlordsCalling`) | `AlienStatisChamber` | $3000 | 90s |
| Scrin | Planetary Devastation (`Upgrade_PlanetaryDevastation`) | `AlienSignalTransmitter` | $4000 | 120s |
| Scrin | Traveler Engines (`Upgrade_TravelerEngines`) | `AlienWarpBeacon` | $2000 | 60s |

## Proposals

Each line names the unit, its current count, the tech to add, why it fits, and what the unit gets in numbers. The numbers
copy what the same tech already does to similar units. TW and KW get the same change. **Approve, change or strike each
line.** The IDs (G1 and so on) are for the reply.

### GDI (5 units, plus the owner's example)

| ID | Unit (now) | Add | Why it fits | Effect on the unit |
|---|---|---|---|---|
| G1 | Zone Trooper Squad (1: Composite Packs) | **Railgun Accelerator** (`Upgrade_GDIArmoryRailgunTechAccelerator`, Advanced Lab, $2500) | The Zone Trooper already fires a railgun (`GDIZoneTrooperRailgun`, 210 damage), and the accelerator is GDI's railgun follow-up tech. | A firing cycle about 18% faster, the same relative gain the accelerator gives the Predator railgun (reload 2.6â€“2.8 s â†’ 2.1â€“2.3 s). Firing duration 1.8â€“2.2 s â†’ 1.5â€“1.8 s, damage unchanged. Needs one accelerated copy of the weapon, switched by `WEAPON_UPGRADED_02` as on the Predator. |
| G2 | Zone Defender Squad (1: Composite Packs) | **Enhanced Resonance Tech** (`Upgrade_GDIEnhancedResonanceTech`, Space Command Uplink, $2500) | Its weapon is a sonic cannon (`GDIZoneDefenderSonicCannon`). This tech is GDI's sonic upgrade, already on the Sonic Tank, Shockwave, Mastodon and Zone Raider. | +25% damage (`AttributeModifier_ImprovedResonanceTech`, `DAMAGE_MULT` 125%), the same modifier those units get. No new weapon needed. |
| G3 | Zone Lancer Squad (1: Composite Packs) | **Laser Range Finder** (`Upgrade_GDILaserRangeFinderUpgrade`, $2500) | A laser weapon (`FSC_GDIZoneLancerLaserRefractor`, 825 damage, range 325). The range finder is GDI's targeting tech. | +10% range, vision and shroud clearing (`AttributeModifier_LaserRangeFinderMech`, as on the Titan): range 325 â†’ 357. |
| G4 | Commando (`GDICommando`, the ion-strike commando) (1: Composite Packs) | **Laser Range Finder** (as G3) | Its only weapon is an ion-strike *targeting laser* (range 450). HE Ammo, which the other commando (`GDICommando_EA`) gets, does nothing for a designator. | +10% range and vision (`AttributeModifier_LaserRangeFinderMech`): designator range 450 â†’ 495. *Alternative if a longer strike reach worries you:* Field Suits (`Upgrade_GDIFieldSuits`, $1000), 25% less damage taken (`ARMOR` 75%). |
| G5 | Paladin (`FSC_GDIPaladin`, aircraft) (1: Adaptive Armor) | **Overkill** (`Upgrade_GDIOverkill`, Advanced Lab, $2500) | Overkill is the addon units' weapon tech: on the Orca (EP1), Arcus and Hammerhead (EP1) in the air, and the Bulldog, Hunter Tank, Mammoth (EP1) and Mastodon on the ground. The Paladin is the only addon aircraft without it. | On the Orca EP1, Overkill switches to a variant with +16% damage and a wider blast (625 â†’ 725, radius 15 â†’ 20). The same ratio on the Paladin's laser (`FSC_GDIPaladinLaserEmitter`, 1000 damage, radius 8) gives **1150 damage, radius 10**. Needs one variant weapon, switched by `WEAPON_UPGRADED_01`. |
| G6 | Support Crawler (2: Weaponized Support Crawlers, Self-Repair). *Owner's example; already at two.* | **Thermobaric Missiles** (`Upgrade_ThermobaricMissiles`, Tech Center/Armory, $3500) | It fires rockets (anti-ground and anti-air pods). Thermobaric is GDI's missile tech (Missile Squad, Predator, Orca and others). See the mirror note below the table. | **Option A (recommended, no new asset):** move the upgraded `_HEATFS` rockets from Weaponized onto Thermobaric. Weaponized alone fires the base rockets (350 ground, 400 air); with Thermobaric they become 650 ground, 600 air (today's Weaponized numbers). **Option B (additive):** keep today's behaviour and let Thermobaric add another +15% (650 â†’ 750 ground, 600 â†’ 690 air), which needs a new warhead pair. |

**Mirror note for G6.** The GDI Support Crawler's `RIDER1` status, which selects its `_HEATFS` rockets, is set by
Weaponized Support Crawlers itself. The Nod Support Crawler's matching statuses come from Nod's three missile techs
(Tiberium Core Missiles, Blue Tiberium Core, Red Tiberium Core). Option A gives GDI the same pattern. The Nod Defensive
and Offensive Crawlers show the same shortcut: their Millennium Lasers variant (1500 â†’ 2000) comes with Weaponized
(`RIDERLESS`), not with Purifying Laser as on the Templar. See N3.

### Nod (14 units)

Two existing techs cover 14 of Nod's units: the Temple's **Electromagnetic Plating** and the Hand of Nod's **Cybernetic
Augmentation**. Both already exist and work. They just stop at the addon units. Extending them gives Nod's armor tech the
reach GDI's Adaptive Armor already has (every GDI combat vehicle, the Harvester included).

| ID | Unit (now) | Add | Why it fits | Effect on the unit |
|---|---|---|---|---|
| N1 | Avenger (1: Firestorm Ignition), Beam Cannon (1: Purifying Laser), Flame Tank (1: Purifying Flame), Specter Artillery (1: Firestorm Ignition), Spider Drone (1: Purifying Laser), Vertigo (1: Firestorm Ignition) | **Electromagnetic Plating** (`Upgrade_FSC_NODElectromagneticPlating`, Temple of Nod, $3000) | Nod's vehicle and aircraft armor tech, already on every addon Nod vehicle and aircraft: Scorpion EP1, Flame Tank EP1, Stealth Tank EP1, Centurion, Eiffel, Montauk, Widow, Indra, Underminer, Basilisk, Cobra, Harpy, Viper, Siren, Salamander. The Flame Tank EP1 already has exactly *Purifying Flame + Electromagnetic Plating*. | 20% less damage taken and immune to EMP (`FSC_AttributeModifier_NODEPPlatingArmorEffect`: `ARMOR` 80%, `RESIST_EMP` 100%), the same modifier. Each unit gets one `AttributeModifierUpgrade` module. |
| N2 | Nod Harvester (1: Disruption Modules), Terror Drone (1: Disruption Modules) | **Electromagnetic Plating** (as N1) | Mirrors the GDI Harvester (Adaptive Armor, Self-Repair) and the Scrin Harvester (Minor Forcefield Generator, Ion Retribution). EMP immunity suits a drone. | As N1. |
| N3 | Nod Defensive Crawler (1: Weaponized Defensive Crawlers) | **Electromagnetic Plating** (as N1) | It mirrors the GDI Defensive Crawler, whose second tech is Self-Repair, a durability tech. The Nod Offensive and Support Crawlers already have Nod weapon techs. | As N1, on the mobile and deployed forms. *Alternative:* gate its Millennium Lasers on Purifying Laser instead of Weaponized (1500 â†’ 2000 damage, +33%, the Templar's ratio 30 â†’ 40). That makes Weaponized alone weaker, so it is not the recommendation. |
| N4 | Phantom (0) | **Electromagnetic Plating** (as N1) **and Disruption Modules** (`Upgrade_NODDisruptionModules`, Temple of Nod, $1500) | The Phantom is a weaponless vehicle that captures buildings, so no weapon tech applies. Plating gives it what the other Nod vehicles get. Disruption Modules is the utility tech the Terror Drone and Harvester already use, and the KW Phantom already carries a (cosmetic) reference to it. | Plating as N1. Disruption Modules adds the same stealth module as on the Terror Drone (`StealthUpgrade` triggered by `Upgrade_ActivateDisruptionModule`). *Check at implementation:* the Phantom already has an `InvisibilityUpdate` (opacity 40â€“100%) and a Cloaking Field `StealthUpgrade`, so the two must not conflict. If they do, use Dozer Blades (`Upgrade_NODDozerBlades`, $2000: 20% less damage taken and better crushing) as the second tech instead. |
| N5 | Cyborg Squad (1: Charged Particle Beam), Reaper (1: Purifying Laser), Obliterator (1: Blue Tiberium Core), Templar Squad (1: Purifying Laser) | **Cybernetic Augmentation** (`Upgrade_CyberneticAugmentation`, Hand of Nod, $3000) | Nod's infantry tech, already on Militants, Rocket Militants, Fanatics, the Saboteur, Black Hand, Shadow, the Commando and Tiberium Troopers. The four left out are the Shrine and addon infantry, and the cyborgs (Cyborg, Reaper) are the most fitting of all. | +15% speed, 15% less damage taken (`AttributeModifier_CyberneticAugmentation`: `SPEED` 115%, `ARMOR` 85%), the same modifier, on the squad and member objects as on the Militant Squad. |

### Scrin (3 units)

| ID | Unit (now) | Add | Why it fits | Effect on the unit |
|---|---|---|---|---|
| S1 | Buzzers (1: Ichor Plating) | **Advanced Articulators** (`Upgrade_AlienAdvancedArticulators`, Stasis Chamber, $1500) | Every other Portal infantry has it (Assimilator, Mastermind, Razor Drones, Ravager, Shock Trooper). The Buzzers are the one Portal unit without it. | +50% speed (`AttributeModifier_AdvancedArticulators`, `SPEED` 150%). *Alternative:* make Blue Ichor Infusion actually work on the Buzzers. Today it only switches a model flag (see the cosmetic findings). That would need a blue weapon variant. |
| S2 | Mechapede (1: Reactor Forcefield Generator) | **Ion Storm Armor** (`Upgrade_IonStormArmor`, Storm Obelisk, $3000) | Its weapon is a manipulator device on the segments, so no Scrin weapon tech fits without new weapons. Ion Storm Armor is the Scrin armor tech already on the Mobile Warp Beacon, Wraith, Stormrider, Hive Stalker and the warships. | 15% less damage taken (`AttributeModifier_IonStormArmor`, `ARMOR` 85%), the same modifier, applied to the head and its segments. |
| S3 | Scrin MCV (1: Ion Shields) | **No change proposed** | It is an MCV. The GDI and Nod MCVs only look covered because they reference their crawler forms, and Scrin has no crawlers. | If you want it covered anyway: Minor Forcefield Generator (`Upgrade_AlienMinorForcefieldGenerator`, Control Center, $1500), the shield the Scrin Harvester already gets. |

After N1â€“N5, G1â€“G5 and S1â€“S2, every unit below two reaches two in both editions. The Phantom reaches two with N4. The
Scrin MCV stays at one unless you ask for S3.

## The mirrored TW/KW plan

The two editions carry the same unit data, so each change is the same module copied into both. One table, two homes:

| Units | TW file (`TW/_Build/source/assets/`) | KW file (`KW/_Build/source/`) |
|---|---|---|
| Paladin, Zone Lancer, Zone Defender, Support Crawler, Nod Defensive Crawler, Templar, Avenger, Obliterator, Spider Drone, Terror Drone, Scrin MCV | the edition's existing `GameObject_<unit>.xml` | `assets/GameObject_<unit>.xml` |
| Zone Trooper, Commando, Phantom, Beam Cannon, Cyborg Squad, Flame Tank, Nod Harvester, Reaper, Specter, Vertigo, Buzzers, Mechapede | **no TW source file yet**: the unit comes from the decompiled base, so the change needs a new override `GameObject_<unit>.xml` built from `base112.zip` (and the squad's member object where the modifier sits on the member) | `kw-converted/render_GameObject_<unit>.xml` |
| New weapon variants (G1 Zone Trooper railgun, G5 Paladin, G6 Option B only) | `WeaponTemplate_<name>.xml` | `assets/WeaponTemplate_<name>.xml` |

- **No new UpgradeTemplate, command or building is needed.** Every tech already exists and is already sold in both
  editions. The AI already buys these techs.
- **Tooltips:** each extended tech's description should name its new units (Electromagnetic Plating, Cybernetic
  Augmentation, Railgun Accelerator, Enhanced Resonance Tech, Laser Range Finder, Overkill, Thermobaric Missiles,
  Advanced Articulators, Ion Storm Armor). In KW that goes through `balance-strings.json`. TW uses its own string path.
- **KW gate:** `tools/validate_gameplay_source_parity.py` only accepts reviewed field changes, so the KW implementation
  adds the changed fields to the approved list, as an earlier change did for the silo change.
- **Subfactions (KW):** nothing extra. They use the family's unit objects.
- **Where the two games differ:** in the gameplay this touches, nowhere. The KW Phantom's extra Disruption Modules
  reference is cosmetic today and becomes real in both editions with N4. The editions differ only in file location
  (table above) and in KW's parity gate.

## Risk notes (balance)

- **Nod gets broader armor (N1â€“N4).** Ten more Nod vehicles take 20% less damage once the Temple's $3000 tech is bought.
  This is the same reach GDI's Adaptive Armor ($3500) already has, so it narrows a gap rather than opening one. The stock
  Nod vehicles already at two (Scorpion Buggy, Raider, Stealth Tank, Attack Bike, Reckoner, Toxin Tank, Mantis, Venom,
  Banshee, Avatar, Redeemer, Dark Twilight) stay without plating under your rule. Say if you want plating to be
  faction-wide anyway.
- **Late-game Nod infantry (N5).** The Reaper ($2200), Obliterator ($2000) and Templar Squad ($900) get +15% speed and
  15% less damage taken. These are expensive, late units, so watch Reaper and Templar pushes in testing.
- **GDI Zone units (G1â€“G3).** The Zone Trooper gains about 18% damage per second and the Zone Defender 25% damage. Both
  already have Composite Packs (+30% health, +20% range). Zone infantry gets noticeably stronger late. G1 is the one to
  watch.
- **Commando (G4).** A 495 designator range lets the ion strike be called from further out. If that is unwelcome, take
  the Field Suits alternative.
- **Support Crawler (G6).** Option A makes Weaponized Support Crawlers weaker on its own (350/400 rockets instead of
  650/600) until Thermobaric is bought. Option B keeps it and adds power. Nod's crawlers already work the Option A way.
- **Phantom (N4).** Stealth on a building-capture vehicle is strong. Live-test it against base defences.
- **Not a balance risk, but needs a live test:** every proposal reuses an existing modifier or weapon pattern, so the
  engine side is known-good. The new override files on the TW side (stock units) need the usual TW build validators.

## Findings outside the rule (for your information, nothing proposed)

These references exist in the data, but the unit does not react in gameplay: they only switch a model flag, a mesh, a
sound or an icon. Each one is either intended decoration or a tech that does less than its tooltip says. Worth a look in
the game:

- **Blue Ichor Infusion** on the Buzzers, Assimilator, Mastermind, Shock Trooper and Scrin Harvester: model flag only,
  no weapon switch. It does work on the Devourer, Annihilator Tripod, Eradicator Hexapod, Planetary Annihilator, Corrupter,
  Contaminator, Shard Walker, Razor Drones, Razorback, Wraith, Ravager, the warships and the Mobile Warp Beacon.
- **Blue Tiberium Core** on Militants, Rocket Militants, Fanatics, the Saboteur, Black Hand and Shadow: model flag only.
  It works on the Obliterator, Toxin Tank, Banshee, Cyborg Commando, Commando, Tiberium Troopers, Dark Twilight, the
  Nod Support Crawler and the addon missile units (Harpy, Salamander, Siren, Stealth Tank EP1, Underminer).
- **Stealth Generator** on the Venom: upgrade icon only. The Venom's stealth is its own purchase (Activate Venom Stealth).
- **EMP Burst** on the Cyborg Commando, and **Blink Pack** on the Mastermind and Eradicator: icon, sound or mesh only.
- **Railgun Tech, Railgun Accelerator, HE Ammo and Thermobaric** on the Rig (mobile form): model flag or mesh only. The
  Rig deploys into the Battle Base, which this analysis does not walk, so they may work there.
- **Air Supremacy** on the Orca, Hammerhead and Firehawk: the unit side waits for `Upgrade_AirSupremacyLevelup`, but
  nothing in the repository grants that upgrade. Either stock data grants it, or the $2000 tech currently does nothing.
  A quick live test settles it.
- **Thermobaric Missiles** is listed in the Global Conquest armory field of four Nod addon units (Harpy, Salamander, Siren,
  Stealth Tank EP1). It is harmless, but it is a GDI tech on Nod units.

## What the analysis could not see

- Stock Tiberium Wars assets that Firestorm never overrode are not in the repository: seven purchase commands (mapped by
  their stock names, listed above) and the gates of the seven ability unlocks. Those are counted from their unit-side
  evidence.
- KW weapons, upgrades and most command sets come from TW (the parity audit says they match). KW's own unit objects were
  read directly.
- Deployed forms are walked when they belong to the unit (crawlers, Armadillo, Reckoner). Separate structures a unit
  turns into (the Rig into the Battle Base, the MCV into the Construction Yard) are not.
- Live behaviour is the owner's to test. This is a data reading.

## Current coverage per game

The *TW* and *KW* columns are the counted techs (gameplay modules, ability unlocks and the unit's own purchases).
**<2** marks a unit below the rule. The cosmetic-only column is not counted.

### GDI

| Unit (internal id) | Type | Cost | TW | KW | Techs counted | Cosmetic-only references (not counted) |
|---|---|---|---|---|---|---|
| Paladin (`FSC_GDIPaladin`) **<2** | Aircraft/Vehicle | $1800 | 1 | 1 | Adaptive Armor | - |
| Zone Lancer Squad (`FSC_GDIZoneLancerSquad`) **<2** | Infantry | $1600 | 1 | 1 | Composite Packs | - |
| Commando (`GDICommando`) **<2** | Infantry | $2500 | 1 | 1 | Composite Packs | - |
| Zone Defender Squad (`GDIZoneDefenderSquad`) **<2** | Infantry | $1600 | 1 | 1 | Composite Packs | - |
| Zone Trooper Squad (`GDIZoneTrooperSquad`) **<2** | Infantry | $1300 | 1 | 1 | Composite Packs | - |
| Arcus (`FSC_GDIArcus`) | Aircraft | $5000 | 2 | 2 | Adaptive Armor, Overkill | - |
| Defensive Crawler (`FSC_GDIDefensiveCrawler`) | Mcv/Vehicle | $4500 | 2 | 2 | Weaponized Defensive Crawlers, Self Repair | - |
| Hurricane (`FSC_GDIHurricane`) | Aircraft/Vehicle | $1500 | 2 | 2 | Adaptive Armor, HE Ammo | - |
| Orca (EP1) (`FSC_GDIOrca_EP1`) | Aircraft/Vehicle | $1300 | 2 | 2 | Adaptive Armor, Overkill | - |
| Support Crawler (`FSC_GDISupportCrawler`) | Aircraft/Mcv/Vehicle | $4500 | 2 | 2 | Weaponized Support Crawlers, Self Repair | - |
| Zone Enforcer Squad (`FSC_GDIZoneEnforcerSquad`) | Infantry | $900 | 2 | 2 | Composite Packs, HE Ammo | - |
| Commando EA (`GDICommando_EA`) | Infantry | $2000 | 2 | 2 | Composite Packs, HE Ammo | - |
| Disruptor (`GDIDisruptor`) | Vehicle | $2200 | 2 | 2 | Adaptive Armor, Self Repair | - |
| Hammerhead (`GDIHammerhead`) | Aircraft | $1500 | 2 | 2 | Ceramic Armor, HE Ammo | Air Supremacy |
| Harvester (`GDIHarvester`) | Harvester/Vehicle | $1500 | 2 | 2 | Adaptive Armor, Self Repair | - |
| Medic Squad (`GDIMedicSquad`) | Infantry | $800 | 2 | 2 | Field Suits, HE Ammo | - |
| Missile Soldier Squad (`GDIMissileSoldierSquad`) | Infantry | $400 | 2 | 2 | Field Suits, Thermobaric Missiles | - |
| Mobile EMP (`GDIMobileEMP`) | Vehicle | $2000 | 2 | 2 | Adaptive Armor, Self Repair | - |
| Orca (`GDIOrca`) | Aircraft | $1200 | 2 | 2 | Ceramic Armor, Thermobaric Missiles | Air Supremacy |
| Rifle Soldier Squad (`GDIRifleSoldierSquad`) | Infantry | $300 | 2 | 2 | Field Suits, HE Ammo | - |
| Rig (`GDIRig`) | Vehicle | $2000 | 2 | 2 | Adaptive Armor, Self Repair | GDI Armory Railgun Tech, GDI Armory Railgun Tech Accelerator, HE Ammo, Thermobaric Missiles |
| Sniper Squad (`GDISniperSquad`) | Infantry | $1200 | 2 | 2 | Field Suits, HE Ammo | GDI Armory Railgun Tech |
| Bulldog (`FSC_GDIBulldog`) | Vehicle | $800 | 3 | 3 | Adaptive Armor, Overkill, Self Repair | - |
| Hammerhead (EP1) (`FSC_GDIHammerhead_EP1`) | Aircraft/Vehicle | $3000 | 3 | 3 | Adaptive Armor, HE Ammo, Overkill | - |
| Hunter Tank (`FSC_GDIHunterTank`) | Vehicle | $1300 | 3 | 3 | Adaptive Armor, Overkill, Self Repair | - |
| Offensive Crawler (`FSC_GDIOffensiveCrawler`) | Mcv/Vehicle | $4500 | 3 | 3 | Weaponized Offensive Crawlers, GDI Armory Sonic Weaponry, Self Repair | - |
| Rhino (`FSC_GDIRhino`) | Vehicle | $3000 | 3 | 3 | Adaptive Armor, GDI Armory Sonic Weaponry, Self Repair | - |
| Shockwave (`FSC_GDIShockwave`) | Vehicle | $1800 | 3 | 3 | Adaptive Armor, Enhanced Resonance Tech, Self Repair | - |
| Thunderhead (`FSC_GDIThunderhead`) | Vehicle | $2200 | 3 | 3 | Adaptive Armor, Self Repair, Thermobaric Missiles | - |
| Armadillo (`GDIArmadillo`) | Vehicle | $1100 | 3 | 3 | Adaptive Armor, HE Ammo, Self Repair | - |
| Engineer (`GDIEngineer`) | Infantry | $500 | 3 | 3 | Battle Drone, Field Suits, HE Ammo | - |
| Falcon (`GDIFalcon`) | Vehicle | $800 | 3 | 3 | Adaptive Armor, Self Repair, Thermobaric Missiles | - |
| Fire Hawk (`GDIFireHawk`) | Aircraft | $1800 | 3 | 3 | Ceramic Armor, Thermobaric Missiles; ability: Firehawk Stratofighter Booster | Air Supremacy |
| Grenade Soldier Squad (`GDIGrenadeSoldierSquad`) | Infantry | $900 | 3 | 3 | GDI Armory Sonic Weaponry, Field Suits; ability: EMP Grenades | - |
| Jetpack Trooper (`GDIJetpackTrooper`) | Aircraft/Infantry | $600 | 3 | 3 | Composite Packs, Field Suits, HE Ammo | - |
| Sandstorm (`GDISandstorm`) | Vehicle | $1500 | 3 | 3 | Adaptive Armor, Self Repair, Thermobaric Missiles | - |
| Sonic Tank (`GDISonicTank`) | Vehicle | $1500 | 3 | 3 | Adaptive Armor, Enhanced Resonance Tech, Self Repair | - |
| Wolverine (`GDIWolverine`) | Vehicle | $800 | 3 | 3 | Adaptive Armor, HE Ammo, Self Repair | - |
| Zone Raider Squad (`GDIZoneRaiderSquad`) | Infantry | $1500 | 3 | 3 | Composite Packs, Enhanced Resonance Tech, Thermobaric Missiles | - |
| Sheppard Tank (`FSC_GDISheppardTank`) | Vehicle | $1300 | 4 | 4 | Adaptive Armor, GDI Armory Railgun Tech, GDI Armory Railgun Tech Accelerator, Self Repair | - |
| Wolf (`FSC_GDIWolf`) | Vehicle | $900 | 4 | 4 | Adaptive Armor, GDI Armory Sonic Weaponry, HE Ammo, Self Repair | - |
| MARV (`GDIMARV`) | Vehicle | $5000 | 4 | 4 | Adaptive Armor, Laser Range Finder Upgrade, Self Repair, Thermobaric Missiles | - |
| MRT (`GDIMRT`) | Vehicle | $800 | 4 | 4 | Adaptive Armor, Battle Drone, HE Ammo, Self Repair | - |
| Orca Battle Fortress (`GDIOrcaBattleFortress`) | Aircraft | $2000 | 4 | 4 | Ceramic Armor, Battle Drone, HE Ammo, Thermobaric Missiles | - |
| Mammoth Tank (EP1) (`FSC_GDIMammothTank_EP1`) | Vehicle | $3000 | 5 | 5 | Adaptive Armor, GDI Armory Railgun Tech, GDI Armory Railgun Tech Accelerator, Overkill, Self Repair | - |
| Mastodon (`FSC_GDIMastodon`) | Vehicle | $3500 | 5 | 5 | Adaptive Armor, Enhanced Resonance Tech, HE Ammo, Overkill, Self Repair | - |
| MCV (`GDIMCV`) | Mcv/Vehicle | $5000 | 5 | 5 | Weaponized Defensive Crawlers, Weaponized Offensive Crawlers, Weaponized Support Crawlers, GDI Armory Sonic Weaponry, Self Repair | - |
| Mammoth MK2 (`GDIMammothMK2`) | Vehicle | $5000 | 5 | 5 | Adaptive Armor, GDI Armory Railgun Tech Accelerator, HE Ammo, Self Repair, Thermobaric Missiles | - |
| Titan (`GDITitan`) | Vehicle | $1600 | 5 | 5 | Adaptive Armor, GDI Armory Railgun Tech, GDI Armory Railgun Tech Accelerator, Laser Range Finder Upgrade, Self Repair | - |
| Mammoth (`GDIMammoth`) | Vehicle | $2700 | 6 | 6 | Adaptive Armor, GDI Armory Railgun Tech, GDI Armory Railgun Tech Accelerator, Laser Range Finder Upgrade, Self Repair, Thermobaric Missiles | - |
| Predator (`GDIPredator`) | Vehicle | $1200 | 6 | 6 | Adaptive Armor, GDI Armory Railgun Tech, GDI Armory Railgun Tech Accelerator, Laser Range Finder Upgrade, Self Repair, Thermobaric Missiles | - |
| Juggernaught (`GDIJuggernaught`) | Vehicle | $2500 | 8 | 8 | Adaptive Armor, Composite Packs, Overkill, Self Repair, Thermobaric Missiles; unit's own purchase: Behemoth Grenade Launcher, Behemoth Railguns, Behemoth Rocket Pod | - |

### Nod

| Unit (internal id) | Type | Cost | TW | KW | Techs counted | Cosmetic-only references (not counted) |
|---|---|---|---|---|---|---|
| Phantom (`NODPhantom`) **<2** | Vehicle | $1600 | 0 | 0 | - | Disruption Modules (KW only) |
| Defensive Crawler (`FSC_NODDefensiveCrawler`) **<2** | Mcv/Vehicle | $4500 | 1 | 1 | Weaponized Defensive Crawlers | - |
| Templar Squad (`FSC_NODTemplarSquad`) **<2** | Infantry | $900 | 1 | 1 | Purifying Laser | - |
| Avenger Tank (`NODAvengerTank`) **<2** | Vehicle | $1100 | 1 | 1 | Firestorm Ignition | - |
| Beam Cannon (`NODBeamCannon`) **<2** | Vehicle | $1200 | 1 | 1 | Purifying Laser | - |
| Cyborg Infantry Squad (`NODCyborgInfantrySquad`) **<2** | Infantry | $700 | 1 | 1 | Tech Center Charged Particle Beam | - |
| Flame Tank (`NODFlameTank`) **<2** | Vehicle | $1200 | 1 | 1 | Black Hand Secret Shrine Purifying Flame | - |
| Harvester (`NODHarvester`) **<2** | Harvester/Vehicle | $1500 | 1 | 1 | ability: Disruption Modules | - |
| Obliterator (`NODObliterator`) **<2** | Infantry | $2000 | 1 | 1 | Chemical Plant Blue Tib Core | - |
| Reaper (`NODReaper`) **<2** | Infantry | $2200 | 1 | 1 | Purifying Laser | - |
| Specter Artillery (`NODSpecterArtillery`) **<2** | Vehicle | $1500 | 1 | 1 | Firestorm Ignition | - |
| Spider Drone (`NODSpiderDrone`) **<2** | Vehicle | $1800 | 1 | 1 | Purifying Laser | - |
| Terror Drone (`NODTerrorDrone`) **<2** | Vehicle | $500 | 1 | 1 | ability: Disruption Modules | - |
| Vertigo (`NODVertigo`) **<2** | Aircraft | $1600 | 1 | 1 | Firestorm Ignition | - |
| Basilisk (`FSC_NODBasilisk`) | Aircraft | $3300 | 2 | 2 | Electromagnetic Plating, Purifying Laser | - |
| Centurion (`FSC_NODCenturion`) | Vehicle | $2400 | 2 | 2 | Electromagnetic Plating, Tech Center Charged Particle Beam | - |
| Cobra (`FSC_NODCobra`) | Aircraft/Vehicle | $1600 | 2 | 2 | Electromagnetic Plating, Firestorm Ignition | - |
| Flame Tank (EP1) (`FSC_NODFlameTank_EP1`) | Vehicle | $1600 | 2 | 2 | Black Hand Secret Shrine Purifying Flame, Electromagnetic Plating | - |
| Indra (`FSC_NODIndra`) | Vehicle | $3000 | 2 | 2 | Electromagnetic Plating, Firestorm Ignition | - |
| Offensive Crawler (`FSC_NODOffensiveCrawler`) | Mcv/Vehicle | $4500 | 2 | 2 | Weaponized Offensive Crawlers, Firestorm Ignition | - |
| Scorpion Tank (EP1) (`FSC_NODScorpionTank_EP1`) | Vehicle | $1200 | 2 | 2 | Electromagnetic Plating, Purifying Laser | - |
| Widow (`FSC_NODWidow`) | Vehicle | $1800 | 2 | 2 | Electromagnetic Plating, Purifying Laser | - |
| Attack Bike (`NODAttackBike`) | Vehicle | $600 | 2 | 2 | Blue Tiberium Catalyst, NOD Tech Center Tib Core Missiles | - |
| Banshee (`NODBanshee`) | Aircraft | $2000 | 2 | 2 | Banshee Explosive Mixture, Chemical Plant Blue Tib Core | - |
| Cyborg Commando (`NODCyborgCommando`) | Infantry | $2700 | 2 | 2 | Black Hand Secret Shrine Purifying Flame, Chemical Plant Blue Tib Core | Emp Burst |
| Dark Twilight (`NODDarkTwilight`) | Vehicle | $5000 | 2 | 2 | Chemical Plant Blue Tib Core, Propaganda Buff | - |
| Decimator Squad (`NODDecimatorSquad`) | Infantry | $1000 | 2 | 2 | Blue Tiberium Catalyst, NOD Tech Center Tib Core Missiles | - |
| Fanatic Squad (`NODFanaticSquad`) | Infantry | $700 | 2 | 2 | Cybernetic Augmentation, Tiberium Infusion | Chemical Plant Blue Tib Core |
| Mantis (`NODMantis`) | Aircraft | $1500 | 2 | 2 | Blue Tiberium Catalyst, NOD Tech Center Tib Core Missiles | - |
| Pummeler Squad (`NODPummelerSquad`) | Infantry | $1200 | 2 | 2 | Firestorm Ignition; ability: Emp Burst | - |
| Reckoner (`NODReckoner`) | Vehicle | $900 | 2 | 2 | Dozer Blades, Propaganda Buff | - |
| Saboteur (`NODSaboteur`) | Infantry | $500 | 2 | 2 | Cybernetic Augmentation, Tiberium Infusion | Chemical Plant Blue Tib Core |
| Scorpion Buggy (`NODScorpionBuggy`) | Vehicle | $600 | 2 | 2 | Tech Center Charged Particle Beam; ability: Emp Burst | - |
| Stealth Tank (`NODStealthTank`) | Vehicle | $1600 | 2 | 2 | Blue Tiberium Catalyst, NOD Tech Center Tib Core Missiles | - |
| Toxin Tank (`NODToxinTank`) | Vehicle | $1400 | 2 | 2 | Contamination Field, Chemical Plant Blue Tib Core | - |
| Venom (`NODVenom`) | Aircraft | $800 | 2 | 2 | Tech Center Charged Particle Beam; unit's own purchase: Activate Venom Stealth | Stealth Generator |
| Eiffel (`FSC_NODEiffel`) | Vehicle | $3000 | 3 | 3 | Blue Tiberium Catalyst, Electromagnetic Plating, Purifying Laser | - |
| Montauk (`FSC_NODMontauk`) | Vehicle | $5500 | 3 | 3 | Black Hand Secret Shrine Purifying Flame, Electromagnetic Plating, Purifying Laser | - |
| Viper (`FSC_NODViper`) | Aircraft/Vehicle | $1300 | 3 | 3 | Electromagnetic Plating, Firestorm Ignition, Purifying Laser | - |
| Black Hand Squad (`NODBlackHandSquad`) | Infantry | $800 | 3 | 3 | Black Hand Secret Shrine Purifying Flame, Cybernetic Augmentation, Tiberium Infusion | Chemical Plant Blue Tib Core |
| Raider Tank (`NODRaiderTank`) | Vehicle | $1000 | 3 | 3 | Firestorm Ignition, Dozer Blades, Purifying Laser | - |
| Shadow Squad (`NODShadowSquad`) | Infantry | $1000 | 3 | 3 | Cybernetic Augmentation, Purifying Laser, Tiberium Infusion | Chemical Plant Blue Tib Core |
| Harpy (`FSC_NODHarpy`) | Aircraft/Vehicle | $1000 | 4 | 4 | Electromagnetic Plating, Red Tiberium Core, Chemical Plant Blue Tib Core, NOD Tech Center Tib Core Missiles | - |
| Salamander (`FSC_NODSalamander`) | Aircraft/Vehicle | $3000 | 4 | 4 | Electromagnetic Plating, Red Tiberium Core, Chemical Plant Blue Tib Core, NOD Tech Center Tib Core Missiles | - |
| Stealth Tank (EP1) (`FSC_NODStealthTank_EP1`) | Vehicle | $2200 | 4 | 4 | Electromagnetic Plating, Red Tiberium Core, Chemical Plant Blue Tib Core, NOD Tech Center Tib Core Missiles | - |
| Support Crawler (`FSC_NODSupportCrawler`) | Aircraft/Mcv/Vehicle | $4500 | 4 | 4 | Red Tiberium Core, Weaponized Support Crawlers, Chemical Plant Blue Tib Core, NOD Tech Center Tib Core Missiles | - |
| Commando (`NODCommando`) | Infantry | $2000 | 4 | 4 | Contamination Field, Cybernetic Augmentation, Chemical Plant Blue Tib Core, Tiberium Infusion | - |
| Militant Squad (`NODMilitantSquad`) | Infantry | $300 | 4 | 4 | Black Hand Black Templars Upgrade, Black Hand Secret Shrine Purifying Flame, Cybernetic Augmentation, Tiberium Infusion | Chemical Plant Blue Tib Core |
| Redeemer (`NODRedeemer`) | Vehicle | $5000 | 4 | 4 | Black Hand Secret Shrine Purifying Flame, Blue Tiberium Catalyst, NOD Tech Center Tib Core Missiles, Purifying Laser | - |
| Tiberium Trooper Squad (`NODTiberiumTrooperSquad`) | Infantry | $1000 | 4 | 4 | Contamination Field, Cybernetic Augmentation, Chemical Plant Blue Tib Core, Tiberium Infusion | - |
| Siren (`FSC_NODSiren`) | Aircraft/Vehicle | $1800 | 5 | 5 | Electromagnetic Plating, Red Tiberium Core, Chemical Plant Blue Tib Core, NOD Tech Center Tib Core Missiles, Purifying Laser | - |
| Underminer (`FSC_NODUnderminer`) | Vehicle | $2200 | 5 | 5 | Electromagnetic Plating, Red Tiberium Core, Chemical Plant Blue Tib Core, NOD Tech Center Tib Core Missiles, Purifying Laser | - |
| Militant Rocket Squad (`NODMilitantRocketSquad`) | Infantry | $400 | 6 | 6 | Black Hand Black Templars Upgrade, Black Hand Secret Shrine Purifying Flame, Blue Tiberium Catalyst, Cybernetic Augmentation, NOD Tech Center Tib Core Missiles, Tiberium Infusion | Chemical Plant Blue Tib Core |
| Avatar (`NODAvatar`) | Vehicle | $2500 | 7 | 7 | Black Hand Secret Shrine Purifying Flame, Propaganda Buff, Purifying Laser; unit's own purchase: Avatar Beam Cannon, Avatar Energy Shield, Avatar Invisibility, Avatar Web Launcher | - |
| MCV (`NODMCV`) | Mcv/Vehicle | $5000 | 7 | 7 | Red Tiberium Core, Weaponized Defensive Crawlers, Weaponized Offensive Crawlers, Weaponized Support Crawlers, Firestorm Ignition, Chemical Plant Blue Tib Core, NOD Tech Center Tib Core Missiles | - |

### Scrin

| Unit (internal id) | Type | Cost | TW | KW | Techs counted | Cosmetic-only references (not counted) |
|---|---|---|---|---|---|---|
| Buzzers (`AlienBuzzers`) **<2** | Infantry | $200 | 1 | 1 | Ichor Plating | Blue Ichor Infusion |
| MCV (`AlienMCV`) **<2** | Aircraft/Mcv | $5000 | 1 | 1 | Ion Shields | - |
| Mechapede (`AlienMechapede`) **<2** | Vehicle | $1800 | 1 | 1 | Reactor Forcefield Generator | - |
| Annihilator Tripod (`AlienAnnihilatorTripod`) | Vehicle | $3000 | 2 | 2 | Reactor Forcefield Generator, Blue Ichor Infusion | - |
| Assimilator (`AlienAssimilator`) | Infantry | $500 | 2 | 2 | Advanced Articulators, Ichor Plating | Blue Ichor Infusion |
| Devourer Tank (`AlienDevourerTank`) | Vehicle | $1500 | 2 | 2 | Reactor Forcefield Generator, Blue Ichor Infusion | - |
| Eradicator Hexapod (`AlienEradicatorHexapod`) | Vehicle | $5000 | 2 | 2 | Reactor Forcefield Generator, Blue Ichor Infusion | Shock Trooper Blink Pack |
| Harvester (`AlienHarvester`) | Harvester/Vehicle | $1500 | 2 | 2 | Minor Forcefield Generator, Ion Retribution | Blue Ichor Infusion |
| Hive Stalker Squad (`AlienHiveStalkerSquad`) | Aircraft/Infantry | $600 | 2 | 2 | Minor Forcefield Generator, Ion Storm Armor | - |
| Mastermind (`AlienMastermind`) | Infantry | $2500 | 2 | 2 | Advanced Articulators, Ichor Plating | Shock Trooper Blink Pack, Blue Ichor Infusion |
| Planetary Annihilator (`AlienPlanetaryAnnihilator`) | Vehicle | $5000 | 2 | 2 | Reactor Forcefield Generator, Blue Ichor Infusion | - |
| Stingray (`AlienStingray`) | Vehicle | $1200 | 2 | 2 | Minor Forcefield Generator, Ion Retribution | - |
| Shard Walker (`FSC_AlienShardWalker`) | Vehicle | $900 | 2 | 2 | Minor Forcefield Generator, Blue Ichor Infusion | - |
| Contaminator (`AlienContaminator`) | Vehicle | $1200 | 3 | 3 | Minor Forcefield Generator, Blue Ichor Infusion, Corrosive Ichor | - |
| Corrupter (`AlienCorrupter`) | Vehicle | $1000 | 3 | 3 | Reactor Forcefield Generator, Blue Ichor Infusion, Corrosive Ichor | - |
| Razor Drone Squad (`AlienRazorDroneSquad`) | Infantry | $300 | 3 | 3 | Advanced Articulators, Blue Ichor Infusion, Ichor Plating | - |
| Razorback (`AlienRazorback`) | Vehicle | $900 | 3 | 3 | Minor Forcefield Generator, Blue Ichor Infusion, Planetary Devastation | - |
| Wraith (`AlienWraith`) | Aircraft | $1500 | 3 | 3 | Minor Forcefield Generator, Blue Ichor Infusion, Ion Storm Armor | - |
| Phantasm (`FSC_AlienPhantasm`) | Vehicle | $2400 | 3 | 3 | Reactor Forcefield Generator, Ion EMP Storm, Planetary Devastation | - |
| Mobile Warp Beacon (`AlienMobileWarpBeacon`) | Vehicle | $2000 | 4 | 4 | Reactor Forcefield Generator, Blue Ichor Infusion, Ion Storm Armor, Planetary Devastation | Advanced Production |
| Ravager Squad (`AlienRavagerSquad`) | Infantry | $900 | 4 | 4 | Advanced Articulators, Blue Ichor Infusion, Ichor Plating, Overlords Calling | - |
| Conqueror Battleship (`AlienConquerorBattleship`) | Aircraft | $4000 | 5 | 5 | Reactor Forcefield Generator, Blue Ichor Infusion, Ion Storm Armor, Planetary Devastation, Traveler Engines | - |
| Devastator Warship (`AlienDevastatorWarship`) | Aircraft | $2500 | 5 | 5 | Reactor Forcefield Generator, Blue Ichor Infusion, Ion Storm Armor, Planetary Devastation, Traveler Engines | - |
| Planetary Assault Carrier (`AlienPlanetaryAssaultCarrier`) | Aircraft | $3000 | 5 | 5 | Reactor Forcefield Generator, Blue Ichor Infusion, Ion Storm Armor, Planetary Devastation, Traveler Engines | - |
| Shock Trooper Squad (`AlienShockTrooperSquad`) | Infantry | $800 | 5 | 5 | Advanced Articulators, Shock Trooper Shock Pods, Ichor Plating, Overlords Calling; ability: Shock Trooper Blink Pack | Blue Ichor Infusion |
| Stormrider (`AlienStormrider`) | Aircraft | $1500 | 5 | 5 | Minor Forcefield Generator, Shock Trooper Shock Pods, Ion EMP Storm, Ion Retribution, Ion Storm Armor | - |

*Razorback* also appears in the data as `AlienRazorbackDummySpawnerObject`, the airborne Razorback the Warp Sphere builds. It has the same three techs and is not listed twice.
