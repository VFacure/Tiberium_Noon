# Tech audit (TW edition; the earlier audit, refreshed by earlier work for 0.1.5)

Every tech and upgrade of GDI, Nod and Scrin (and the Forgotten/Mutant units the TW data carries) was checked three ways:
does the **icon** match the tech, does the **text** match, and do the **units the text and the icon list** match the units that
really get the upgrade's modules in the data. The data is the truth: an upgrade "really affects" a unit only when a module on that
unit (or on its squad members, its deployed/veteran variants, its repair drone, or the repair drone it spawns) is triggered
by it and changes a stat, a weapon, armour, health, a behaviour or an ability. A module that only sets a model state or plays a
sound counts as cosmetic.

- Source: the decompiled `compile-112-068` stream (the data shipped in 0.1.5) over the decompiled stock TW 1.9 static streams,
  and the stock TW 1.9 strings. Raw result: `reports/b08/tech-audit.json`, findings list `reports/b08/tech-audit-findings.txt`
  (an earlier change's: `reports/b07/tech-audit.json`).
- Re-run: `python tools/tech_audit/run_audit.py <work folder>` (decompiles the mod stream and the stock streams, read-only from the
  game install, then `extract.py`, `audit.py`, `report.py`); `tables.py` renders the two tables below.
- Earlier work (0.1.4) fixed the pure icon/text mismatches. Earlier work (0.1.5) carried out the owner's decisions and the approved tech-coverage
  proposal (`docs/TECH_COVERAGE_IMPLEMENTED.md`); proof `_Build/reports/verify-b08-068.json` (56 checks).

## The three faults the owner reported

| Fault | What the data says | Fix in 0.1.4 |
|---|---|---|
| (a) Nod Centurion shows two Charged Particle Beams icons | `FSC_NODCenturion` listed `Upgrade_NodTechCenterChargedParticleBeam` in both `DisplayUpgrade` slots. The unit really gets CPB (weapon status bits) and Electromagnetic Plating (armour modifier). | The second `DisplayUpgrade` is now `Upgrade_FSC_NODElectromagneticPlating`. Nothing else in the object changed. |
| (b) The Railgun tech shows the Sniper icon | In TW, `Button_UpgradeRailGun` points at the stock Rail Guns art (a slug with spiral trails, stock sheet `PackedImages_012`); the mod's copy differs from stock only by a one-pixel offset. None of the TW rail icons resembles the Sniper (`reports/b07/railgun-icons.png`). | **Does not reproduce in TW**; nothing changed. KW fixed its own icon reference, so the two editions differ here only because the fault was KW-only. |
| (c) Mammoth Mk IV: Tech Center Railguns or Advanced Battle Lab Rail Accelerator? | Both are real. `FSC_GDIMammothTank_EP1` gets **Rail Guns** (Tech Center, `Upgrade_GDIArmoryRailgunTech`): sets `WEAPON_UPGRADED_01`, which swaps in the railgun weapon. **Rail Accelerators** (Advanced Battle Lab, `Upgrade_GDIArmoryRailgunTechAccelerator`) sets `RIDER_IS_PILOT`, and the weapon set `RIDER_IS_PILOT WEAPON_UPGRADED_01` selects `FSC_GDIMammothTank_EP1Railgun_InductorAmplifiers`; so the Accelerator works only after Rail Guns. The icon showed Rail Guns; the text listed only the Accelerator. | The text now lists "Rail Guns (Tech Center)" before "Rail Accelerators (Advanced Battle Lab)". Icon and data unchanged (they already agreed). The same missing line was added to the other seven units that really get Rail Guns. |

## Every fix made (text and display only, no balance change)

| Fix | Where |
|---|---|
| Centurion's second tech icon: Charged Particle Beams -> Electromagnetic Plating | `GameObject:FSC_NODCenturion` |
| "Rail Guns (Tech Center)" added to the Upgrades list | Mammoth Tank, Mammoth Mk IV, Predator, Titan (both string copies), Paladin, Sheppard, Colossus, Golum Cannon |
| "Rail Guns" added to the Researches list | Tech Center |
| "Thermobaric Missiles", "Ceramic Plating", "Sonic Repulsion Field" said "(Tank Armory)"; they are researched at the Tech Center | 42 string lines corrected |
| "Thermobaric Missiles (Tech Center)" added | Orca Rig |
| "HE Ammo (Tank Armory)" added | MRT |
| "Tiberium Infusion (Secret Shrine)" added | Black Hand, Commando, Confessor, Fanatic, Militant, Rocket Militant, Saboteur, Shadow, Tiberium Trooper |
| "Tiberium Infusion" added to the Researches list | Secret Shrine |
| "Black Templars (Secret Shrine)" added | Militant, Rocket Militant, Confessor |
| "Dozer Blade (Operations Center)" added | Raider Tank (`NODScorpionTank`), Reckoner |
| "Dozer Blade" and "EMP Retrofitting" added to the Researches list | Operations Center |
| "Stratofighter Booster" added to the Researches list | Airfield |

## Owner decisions: none left open

| Tech | Decision | Result in 0.1.5 |
|---|---|---|
| Electromagnetic Plating (Nod) | keep the shared icon | unchanged |
| Red Tiberium Core (Nod) | keep the shared icon | unchanged |
| Overlord's Blessing / Calling (Scrin) | keep the icons | unchanged |
| Air Supremacy (GDI) | remove the tech entirely | removed: button, upgrades, modules, Lua, strings (it did work, through Lua, which an earlier change missed) |
| Disruption Modules (Nod) | make it real | real on the Harvester, Terror Drone (and the Phantom, proposal N4). **Disruption Tower blocked**: Firestorm's tower cannot be decompiled, so it is not edited and its text no longer claims the tech (`DECISIONS.md`) |
| Blue Tiberium Core (Nod) | remove the text from the Power Plant and Saboteur | removed (also from the campaign Power Plant copy) |
| Battle Drones (GDI) | make the Combat Engineer's text true | already true: the Engineer spawns the MRT repair drone, which carries the Battle Drones gun; the audit now walks spawned repair drones |
| HE Ammo (GDI) | remove the text from the Kodiak | removed |

Also under the owner's rule "text claims, data does not: remove the text": "Sonic Weaponry" from the Guardian Cannon and the Ripple
Rocket Battery, "Tiberium Field Suits" from the Barracks. Added where the data is real but the text missed it: HE Ammo on the Zone
Commando.

**Proposal units: zero mismatches.** For every unit the tech-coverage proposal touched, the techs in its text are exactly the techs
with a real effect (`reports/b08/tech-audit.json`), and every one reaches two techs (`reports/b08/tech-coverage-TW-0.1.5.txt`; the
Scrin MCV stays at one, proposal S3 "no change").

**Remaining findings, outside the owner's rule (not text claims):** the Grenadier's "EMP Grenades" is an ability unlock gated in
stock data (the audit sees only its icon state); the Missile Battery and Ripple Rocket Battery still show a Sonic Weaponry icon and
the Nod Power Plant a Blue Tiberium Core icon (icons were not in scope); some texts omit a real tech (HE Ammo through the repair
drones on the War Factory, Reclamator Hub, Orca Battle Fortress and Mutant Humvee). `reports/b08/tech-audit-findings.txt` lists all.

## Live check

**PENDING LIVE TEST** (owner's no-live-testing order, 2026-11-19): the earlier icons and tooltips, and every the earlier effect
(`docs/TESTING.md`).

## Every tech

| Tech | Researched at | Icon | Text (upgrade description) | Real effect (modules) | Units really affected | Verdict | Fix |
|---|---|---|---|---|---|---|---|
| Adaptive Armor (`Upgrade_AdaptiveArmor`) | Advanced Battle Lab | `Button_AbilityAdaptiveArmor` | Improves the durability of affected vehicles and aircraft. | ArmorUpgrade, AttributeModifierUpgrade, MaxHealthUpgrade, StatusBits | 36: FSC_GDIArcus, FSC_GDIBulldog, FSC_GDIHammerhead_EP1, FSC_GDIHunterTank, FSC_GDIHurricane, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDIOrca_EP1, FSC_GDIPaladin, FSC_GDIRhino, FSC_GDISheppardTank, FSC_GDIShockwave ... | ok | - |
| Advanced Articulators (`Upgrade_AlienAdvancedArticulators`) | - | `Button_Upgrade_AdvArticulators` | Increases Movement Speed | AttributeModifierUpgrade | 2: MutantFiendSquad, MutantViceroidSquad | ok | - |
| Advanced Wormhole Production (`Upgrade_AdvancedProduction`) | - | `Button_PlayerPower_TempWormhole` | Allows faster and cheaper production of units | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Attenuated Forcefields (`Upgrade_AlienMinorForcefieldGenerator`) | - | `Button_Upgrade_AttForcefields` | Generates a shield that absorbs a portion of damage and one EMP blast | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Battle Drones (`Upgrade_GDIBattleDrone`) | Command Post | `Button_UpgradeGDIBattleDrone` | Upgrades Autonomous Repair Drones with a Machine Gun | StatusBits | 10: GDIEngineer, GDIEngineerPVEGameMode, GDIMRT, GDIMedicalBay, GDIOrcaBattleFortress, GDIReclamatorHub, GDIReclamatorHubPVEGameMode, GDIWarFactory, GDIWarFactoryPVEGameMode, MutantHumvee | ok | Real through the repair drones; the Combat Engineer spawns the MRT drone, so its text is true (the audit now walks spawned drones). |
| Black Templars (`Upgrade_BlackHandBlackTemplarsUpgrade`) | Secret Shrine | `Button_Upgrade_BlackTemplars` | Adds a Black Hand Templar to the unit's squad | BannerCarrierUpgrade | 5: MutantMarauderSquad, MutantSkirmisherSquad, NODConfessorSquad, NODMilitantRocketSquad, NODMilitantSquad | ok | Added to the Militant, Rocket Militant and Confessor texts. |
| Blink Packs (`Upgrade_AlienShockTrooperBlinkPack`) | - | `Button_AbilityBlinkPack` | Allows the unit to teleport to a location on the battlefield | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Blue Ichor Agglutination (`Upgrade_BlueIchorInfusion`) | - | `Button_BlueIchorInfusion` | Increases Attack Damage | AttributeModifierUpgrade, StatusBits | 6: MutantDevilsTongue, MutantHumvee, MutantMLRS, MutantMammoth, MutantPitbull, MutantSkirmisherSquad | ok | - |
| Blue Tiberium Catalyst (`Upgrade_BlueTiberiumCatalyst`) | Tiberium Chemical Plant | `Button_BlueTibCatalyst` | Improves Tiberium weapon damage. | StatusBits | 8: FSC_NODEiffel, NODAttackBike, NODDecimatorSquad, NODMantis, NODMilitantRocketSquad, NODRedeemer, NODRocketBunker, NODStealthTank | ok | - |
| Blue Tiberium Core (`Upgrade_NODChemicalPlantBlueTibCore`) | Tiberium Chemical Plant | `Button_Upgrade_BlueTibCore` | Improves Tiberium weapons and support powers. Increases Liquid Tiberium Core power output. | StatusBits | 13: FSC_NODHarpy, FSC_NODSalamander, FSC_NODSiren, FSC_NODStealthTank_EP1, FSC_NODTrebuchetBattery, FSC_NODUnderminer, NODBanshee, NODCommando, NODCyborgCommando, NODDarkTwilight, NODObliterator, NODTiberiumTrooperSquad... | ok | Earlier work: removed from the Power Plant and Saboteur texts (owner decision); the Power Plant still shows the icon (icons were not in scope). |
| Ceramic Plating (`Upgrade_CeramicArmor`) | Tech Center | `Button_Upgrade_CeramicArmor` | Increases Armor | ArmorUpgrade, AttributeModifierUpgrade, StatusBits | 4: GDIFireHawk, GDIHammerhead, GDIOrca, GDIOrcaBattleFortress | ok | Texts said "(Tank Armory)"; it is researched at the Tech Center. Corrected everywhere. |
| Charged Particle Beams (`Upgrade_NodTechCenterChargedParticleBeam`) | Secret Shrine | `Button_Upgrade_ChargedPartBeam` | Improves particle beam weapons. | StatusBits | 6: FSC_NODCenturion, MutantHumvee, NODCyborgInfantrySquad, NODScorpionBuggy, NODShredderTurretHub, NODVenom | ok | - |
| Commandeer Technology (`Upgrade_AvatarCommandeer`) | Temple of Redemption | `Button_AbilityCommandeerWeapon` | Allows the Purifier Warmech to upgrade itself | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Composite Armor (`Upgrade_GDICompositeArmor`) | - | `Button_UpgradeCompositeArmor` | Increases armor and hit points | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Composite Packs (`Upgrade_GDICompositePacks`) | Command Post | `Button_UpgradeGDICompositePacks` | Improves affected infantry with enhanced sensors and automatic healing. | AttributeModifierUpgrade, AutoHealBehavior, StatusBits, StealthDetectorUpdate | 15: FSC_GDIZoneEnforcerSquad, FSC_GDIZoneLancerSquad, GDICommando, GDICommando_EA, GDIJetpackTrooper, GDIJuggernaught, GDIZoneDefenderSquad, GDIZoneRaiderSquad, GDIZoneTrooperSquad, MutantFiendSquad, MutantGhostStalker, MutantSalvager ... | ok | - |
| Confessor (`Upgrade_NODConfessorUpgrade`) | - | `Button_UpgradeConfessor` | Increases the squad's combat effectiveness   Throws Hallucinogenic Grenades | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Corrosive Ichor Mix (`Upgrade_CorrosiveIchor`) | - | `Button_AbilityCorrosiveField` | Upgrades the weapon to spawn a Corrosive Ichor Field | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Cybernetic Augmentation (`Upgrade_CyberneticAugmentation`) | Hand of Nod | `Button_Upgrade_CyberneticAugmentation` | Improves infantry and cyborg armor and movement speed. Affects: Black Hand, Cobra Commando, Confessor Cabal, Cyborg Gunners, Cyborg Obliterator, Cyborg Reaper,  | AttributeModifierUpgrade | 19: FSC_NODTemplarSquad, MutantFiendSquad, MutantGhostStalker, MutantSalvager, MutantSalvagerPVEGameMode, MutantViceroidSquad, NODBlackHandSquad, NODCommando, NODConfessorSquad, NODCyborgInfantrySquad, NODFanaticSquad, NODMilitantRocketSquad ... | ok | - |
| Disruption Modules (`Upgrade_NODDisruptionModules`) | Temple of Redemption | `Button_Upgrade_DisruptionModules` | Advanced stealth modules that allows the unit or structure to cloak itself bypassing certain restrictions | StealthUpgrade | 4: NODHarvester, NODHarvesterPVEGameMode, NODPhantom, NODTerrorDrone | ok (tower blocked) | Earlier work: real on the Harvester, Terror Drone and Phantom (stealth). The Firestorm Disruption Tower cannot be decompiled, so it is not edited and its text no longer claims the tech (DECISIONS.md). |
| Dozer Blade (`Upgrade_NODDozerBlades`) | Operations Center | `Button_UpgradeDozerBlades` | Increases Armor and allows the vehicle to crush heavy Infantry Reduces damage taken from Mines, crush weapons, and negates the slow-down effect of Tiberium Crys | ArmorUpgrade, AttributeModifierUpgrade | 2: NODRaiderTank, NODReckoner | ok | Added to the Raider Tank and Reckoner texts and to the Operations Center research list. |
| Electromagnetic Plating (`Upgrade_FSC_NODElectromagneticPlating`) | Temple of Redemption | `Button_AbilityAdaptiveArmor` | Improves vehicle and aircraft armor and resistance to EMP. Affects: Avenger Tank, Basilisk, Beam Cannon, Centurion, Cobra, Eiffel, Flame Tank, Flame Tank MK.II, | AttributeModifierUpgrade, StatusBits | 25: FSC_NODBasilisk, FSC_NODCenturion, FSC_NODCobra, FSC_NODEiffel, FSC_NODFlameTank_EP1, FSC_NODHarpy, FSC_NODIndra, FSC_NODMontauk, FSC_NODSalamander, FSC_NODScorpionTank_EP1, FSC_NODSiren, FSC_NODStealthTank_EP1 ... | icon shared (kept) | Centurion now shows its icon (was a second Charged Particle Beams). |
| EMP Grenades (`Upgrade_EMPGrenades`) | Command Post | `Button_Ability_FireEMPGrenades` | Allows Grenadiers to fire EMP Grenades | - | 0:  | no unit effect (structure/power/ability tech) | - |
| EMP Retrofitting (`Upgrade_NODEmpBurst`) | Operations Center | `Button_AbilityEMPBurst` | Upgrades the unit with EMP Coils | - | 0:  | no unit effect (structure/power/ability tech) | Added to the Operations Center research list. |
| EMP Storm (`Upgrade_IonEMPStorm`) | - | `Button_Upgrade_EMPStorm` | Unit or Structure's Ion weapon has a chance to EMP targets | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Explosive Tiberium Mixture (`Upgrade_NODBansheeExplosiveMixture`) | Air Tower | `Button_Upgrade_ExplosiveMixture` | Splits Banshee Bomber's shells into smaller bomblets upon contact | StatusBits | 1: NODBanshee | ok | - |
| Firestorm Ignition (`Upgrade_FirestormIgnition`) | Tech Lab | `Button_Upgrade_FirestormIgnition` | Adds burning damage to affected weapons. | StatusBits | 10: FSC_NODCobra, FSC_NODFlameColumn, FSC_NODIndra, FSC_NODViper, NODAvengerTank, NODLeviathan, NODPummelerSquad, NODRaiderTank, NODSpecterArtillery, NODVertigo | ok | - |
| Forcefield Generators (`Upgrade_AlienReactorForcefieldGenerator`) | - | `Button_UpgradeForcefieldGenerator` | Generates a shield that absorbs a portion of damage and one EMP blast | - | 0:  | no unit effect (structure/power/ability tech) | - |
| HE Ammo (`Upgrade_GDIHEAmmo`) | Tank Armory | `Button_Upgrade_HEAmmo` | Improves minigun damage and adds splash damage. | StatusBits | 30: FSC_GDIHammerhead_EP1, FSC_GDIHurricane, FSC_GDIMastodon, FSC_GDIWolf, FSC_GDIZoneEnforcerSquad, GDIAPC, GDIArmadillo, GDIColossus, GDICommando, GDICommando_EA, GDIEngineer, GDIEngineerPVEGameMode... | ok | Earlier work: removed from the Kodiak text (owner decision); added to the Zone Commando text, where it is real. |
| Ichor Channeling Network (`Upgrade_ChannelingNetwork`) | - | `Button_AbilityTunnelDown` | Allows the unit to tunnel underground and move between 2 Ichor Fields | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Ichor Plating (`Upgrade_IchorPlating`) | - | `Button_Upgrade_IchorPlating` | Increases Armor | AttributeModifierUpgrade | 4: MutantGhostStalker, MutantMarauderSquad, MutantSalvager, MutantSalvagerPVEGameMode | ok | - |
| Ion Shields (`Upgrade_IonShields`) | - | `Button_AlienIonSuperStorm` | Increases Armor | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Ionizing Atmosphere (`Upgrade_AlienIonAtmosphere`) | - | `Button_Upgrade_IonAtmosphere` | Spawns an Ion Storm above the structure | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Ionizing Hulls (`Upgrade_IonStormArmor`) | - | `Button_UpgradeIonStormArmor` | Increases Armor | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Laser Capacitor (`Upgrade_NODTechCenterLaserCapacitor`) | - | `Button_UpgradeLaserCannon` | Increases attack damage | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Laser Fencing (`Upgrade_LaserFencing`) | Tech Lab | `Button_PlayerPower_LaserFencing` | Increases Armor | AttributeModifierUpgrade | 22: FR_OpeningCrawlerDispatchNOD, NODCrane, NODCranePVEGameMode, NODDropZone, NODDropZonePVEGameMode, NODHandOfNOD, NODHandOfNODPVEGameMode, NODHangar, NODOperationsCenter, NODPowerPlant, NODPowerPlantPVEGameMode, NODRefinery ... | ok | - |
| Laser Range-Finder (`Upgrade_GDILaserRangeFinderUpgrade`) | Tank Armory | `Button_UpgradeLaserRangeFinder` | Increases vision radius and attack range | AttributeModifierUpgrade | 9: FSC_GDIZoneLancerSquad, GDIColossus, GDICommando, GDIMARV, GDIMammoth, GDIPaladinTank, GDIPredator, GDITitan, MutantMammoth | ok | - |
| Liquefied Contamination Mix (`Upgrade_ContaminationField`) | Tiberium Chemical Plant | `Button_Upgrade_ContaminationField` | Upgrades the weapon to spawn a Contamination Zone | StatusBits | 5: MutantDevilsTongue, MutantMLRS, NODCommando, NODTiberiumTrooperSquad, NODToxinTank | ok | - |
| Mortar (`Upgrade_GDIArmoryPitbullMortar`) | - | `Button_UpgradeMortar` | Equips the Pitbull with long range Mortars | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Nano-Repair Systems (`Upgrade_SelfRepair`) | Tank Armory | `Button_UpgradeSelfRepair` | Automatically repairs affected vehicles and crawlers outside combat. | AutoHealBehavior | 39: FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDIRhino, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIThunderhead, FSC_GDIWolf, GDIAPC, GDIArmadillo, GDIColossus ... | ok | - |
| Orbital Command Uplink (Defensive) (`Upgrade_FSC_GDIOrbitalCommandUplink_Infantry`) | - | `Portrait_GDISpaceCommandUplink` | Unlocks defensive infantry, specialized vehicles and Dropship Bay units. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Orbital Command Uplink (Offensive) (`Upgrade_FSC_GDIOrbitalCommandUplink_Vehicle`) | - | `Portrait_GDISpaceCommandUplink` | Unlocks the imported offensive vehicle roster. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Orbital Command Uplink (Support) (`Upgrade_FSC_GDIOrbitalCommandUplink_Aircraft`) | - | `Portrait_GDISpaceCommandUplink` | Unlocks the imported support aircraft roster. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Overkill (`Upgrade_GDIOverkill`) | Advanced Battle Lab | `Button_Upgrade_Overkill` | Increases the damage and blast radius of affected weapons. Affects: Arcus, Behemoth Walker, Bulldog, Hammerhead MK.II, Hunter Tank, Kodiak Battlecruiser, Mammot | StatusBits | 10: FSC_GDIArcus, FSC_GDIBulldog, FSC_GDIHammerhead_EP1, FSC_GDIHunterTank, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDIOrca_EP1, FSC_GDIPaladin, GDIJuggernaught, GDIKodiak | ok | - |
| Overlord's Blessing (`Upgrade_OverlordsBlessing`) | - | `Button_BlueTibCatalyst` | Enhances Ichor Seed into a Blue Ichor Seed Increases the amount of passive income generated by Terraforming Nexuses | - | 0: | icon kept | Uses `Button_BlueTibCatalyst`; the owner chose to keep it. |
| Overlord's Calling (`Upgrade_OverlordsCalling`) | - | `Button_Upgrade_OverlordsBlessing` | Adds an additional member to the squad | - | 0: | icon kept | Uses `Button_Upgrade_OverlordsBlessing`; the owner chose to keep it. |
| Planetary Devastation (`Upgrade_PlanetaryDevastation`) | - | `Button_Upgrade_AlienDevastation` | Increases Attack Damage | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Plasma Disc Launchers (`Upgrade_AlienShockTrooperPlasmaDiskLauncher`) | - | `Button_UpgradePlasmaDiscLauncher` | Increases attack damage | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Power Packs (`Upgrade_ZoneTrooperAutoInjectors`) | - | `Button_UpgradeAutoInjectors` | Increases hit points   Heals the squad while idle | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Propaganda Speakers (`Upgrade_PropagandaBuff`) | Operations Center | `Button_PlayerPowerMediaBlitz` | Heals and increases the combat effectiveness of nearby allied Infantry | AttributeModifierAuraUpdate | 6: MutantAPC, MutantMammoth, NODAvatar, NODDarkTwilight, NODLeviathan, NODReckoner | ok | - |
| Purifying Flame (`Upgrade_BlackHandSecretShrinePurifyingFlame`) | Secret Shrine | `Button_Upgrade_PurifyingFlame` | Improves flame weapon damage. | StatusBits | 6: FSC_NODFlameTank_EP1, NODAvatar, NODBlackHandSquad, NODCyborgCommando, NODFlameTank, NODRedeemer | ok | - |
| Purifying Laser (`Upgrade_PurifyingLaser`) | Temple of Redemption | `Button_Upgrade_PurifyingLaser` | Adds burning damage to affected laser weapons. | StatusBits | 19: FSC_NODBasilisk, FSC_NODEiffel, FSC_NODMontauk, FSC_NODObeliskOfRevelation, FSC_NODScorpionTank_EP1, FSC_NODSiren, FSC_NODTemplarSquad, FSC_NODUnderminer, FSC_NODViper, FSC_NODWidow, NODAvatar, NODBeamCannon ... | ok | - |
| Quad Turrets (`Upgrade_NODQuadTurrets`) | Operations Center | `Button_Upgrade_QuadTurrets` | Upgrades the Turret Hub with an additional Turret | StatusBits | 3: NODLaserCannon, NODRocketBunker, NODShredderTurretHub | ok | - |
| Rail Accelerators (`Upgrade_GDIArmoryRailgunTechAccelerator`) | Advanced Battle Lab | `Button_UpgradeRailAccelerator` | Increases railgun rate of fire. Affects: Colossus Walker, Guardian Cannon, Mammoth Tank, Mammoth Tank MK.II, Mammoth Walker MK.II, Paladin Tank, Predator Tank,  | StatusBits | 10: FSC_GDIMammothTank_EP1, FSC_GDISheppardTank, GDIColossus, GDIGolumCannon, GDIMammoth, GDIMammothMK2, GDIPaladinTank, GDIPredator, GDITitan, GDIZoneTrooperSquad | ok | - |
| Rail Guns (`Upgrade_GDIArmoryRailgunTech`) | Tech Center | `Button_UpgradeRailGun` | Equips affected tanks and walkers with railguns. | StatusBits | 8: FSC_GDIMammothTank_EP1, FSC_GDISheppardTank, GDIColossus, GDIGolumCannon, GDIMammoth, GDIPaladinTank, GDIPredator, GDITitan | icon ok | Added "Rail Guns (Tech Center)" to 8 unit texts and to the Tech Center research list. |
| Red Tiberium Core (`Upgrade_FSC_NODRedTiberiumCore`) | Tiberium Chemical Plant | `Button_Upgrade_TibCoreMissiles` | Further improves Tiberium-core missiles. | StatusBits | 6: FSC_NODHarpy, FSC_NODSalamander, FSC_NODSiren, FSC_NODStealthTank_EP1, FSC_NODTrebuchetBattery, FSC_NODUnderminer | icon shared (kept) | Uses the Tiberium Core Missiles icon; the owner chose to keep it. |
| Resonance Amplifiers (`Upgrade_GDIEnhancedResonanceTech`) | Space Command Uplink | `Button_AbilityOverloadBeam` | Improves sonic weapon damage. Affects: Mastodon, Shockwave, Sonic Emitter, Zone Defenders, Zone Raiders, Zone Shatterer. | AttributeModifierUpgrade, Override, StatusBits | 6: FSC_GDIMastodon, FSC_GDIShockwave, GDISonicTank, GDITerraformingStation, GDIZoneDefenderSquad, GDIZoneRaiderSquad | ok | - |
| Retribution Storm (`Upgrade_IonRetribution`) | - | `Button_AbilityIonStorm` | Spawns an Ion storm above the unit when killed | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Scanner Packs (`Upgrade_ZoneTrooperScannerPack`) | - | `Button_UpgradeScannerPack` | Increases sight range   Detects stealth in a small radius | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Sensor Pod (`Upgrade_OrcaSensorPod`) | - | `Button_UpgradeSensorPod` | Allows the Orca to launch a sensor that reveals the nearby shroud and stealth | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Shock Pods (`Upgrade_AlienShockTrooperShockPods`) | - | `Button_PlayerPowerLightningSpike` | Increases Attack Damage | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Signature Generator (`Upgrade_NODSignatureGenerator`) | - | `Button_AbilitySignatureGenerator` | Allows the Venom to appear as multiple units on the enemy's radar | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Sonic Repulsion Field (`Upgrade_SonicRepulsionField`) | Tech Center | `Button_PlayerPower_SonicField` | Increases Armor | AttributeModifierUpgrade | 23: FR_OpeningCrawlerDispatchGDI, GDIAdvancedLab, GDIAirTower, GDIArmory, GDIBarracks, GDIBarracksPVEGameMode, GDICommandPost, GDICrane, GDICranePVEGameMode, GDIIonCannonControl, GDIIonCannonControlPVEGameMode, GDIMedicalBay ... | ok | Texts said "(Tank Armory)"; it is researched at the Tech Center. Corrected everywhere. |
| Sonic Weaponry (`Upgrade_GDIArmorySonicWeaponry`) | Space Command Uplink | `Button_Upgrade_SonicWeaponry` | Improves sonic weapons and equips affected cannons with seismic ammunition. | StatusBits | 3: FSC_GDIRhino, FSC_GDIWolf, GDIGrenadeSoldierSquad | ok | - |
| Stealth Generators (`Upgrade_NODStealthGenerator`) | Air Tower | `Button_PlayerPowerCloakingField` | Provides Stealth | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Stratofighter Booster (`Upgrade_FirehawkStratofighterBooster`) | Airfield | `Button_AbilityStratofighter` | Allows the Firehawk to move quickly around the battlefield | - | 0:  | no unit effect (structure/power/ability tech) | Added to the Airfield research list. |
| Subterranean Operations Uplink (Defensive) (`Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry`) | - | `FSC_Portrait_NODMontauk` | Unlocks defensive infantry, specialized vehicles and Dropship Bay units. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Subterranean Operations Uplink (Offensive) (`Upgrade_FSC_NODSubterraneanOperationsUplink_Vehicle`) | - | `FSC_Portrait_NODMontauk` | Unlocks the imported offensive vehicle roster. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Subterranean Operations Uplink (Support) (`Upgrade_FSC_NODSubterraneanOperationsUplink_Aircraft`) | - | `FSC_Portrait_NODMontauk` | Unlocks the imported support aircraft roster. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Thermobaric Missiles (`Upgrade_ThermobaricMissiles`) | Tech Center | `Button_Upgrade_ThermobaricMissiles` | Increases Attack Damage | StatusBits | 17: FSC_GDIThunderhead, GDIColossus, GDIFalcon, GDIFireHawk, GDIJuggernaught, GDIMARV, GDIMammoth, GDIMammothMK2, GDIMissileBattery, GDIMissileSoldierSquad, GDIOrca, GDIOrcaBattleFortress ... | ok | Texts said "(Tank Armory)"; it is researched at the Tech Center. Corrected everywhere. |
| Tiberium Core Missiles (`Upgrade_NODTechCenterTibCoreMissiles`) | Tech Lab | `Button_Upgrade_TibCoreMissiles` | Improves missile damage. | StatusBits | 13: FSC_NODHarpy, FSC_NODSalamander, FSC_NODSiren, FSC_NODStealthTank_EP1, FSC_NODTrebuchetBattery, FSC_NODUnderminer, NODAttackBike, NODDecimatorSquad, NODMantis, NODMilitantRocketSquad, NODRedeemer, NODRocketBunker ... | ok | - |
| Tiberium Field Suits (`Upgrade_GDIFieldSuits`) | Command Post | `Button_Upgrade_FieldSuits` | Increases Armor Provides immunity to Tiberium radiation | ArmorUpgrade, AttributeModifierUpgrade | 8: GDIEngineer, GDIEngineerPVEGameMode, GDIGrenadeSoldierSquad, GDIJetpackTrooper, GDIMedicSquad, GDIMissileSoldierSquad, GDIRifleSoldierSquad, GDISniperSquad | ok | - |
| Tiberium Infusion (`Upgrade_TiberiumInfusion`) | Secret Shrine | `Button_UpgradeTiberiumInfusion` | Improves affected infantry armor and resistance to Tiberium radiation. | ArmorUpgrade, AttributeModifierUpgrade | 10: NODBlackHandSquad, NODCommando, NODConfessorSquad, NODFanaticSquad, NODMilitantRocketSquad, NODMilitantSquad, NODSaboteur, NODSaboteurPVEGameMode, NODShadowSquad, NODTiberiumTrooperSquad | ok | Added to 9 Nod infantry texts and to the Secret Shrine research list. |
| Traveler Engines (`Upgrade_TravelerEngines`) | - | `Button_Upgrade_TravelerEngines` | Increases Movement Speed | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Weaponized Crawlers (Defensive) (`Upgrade_FSC_GDIWeaponizedDefensiveCrawlers`) | - | `FSC_Portrait_GDIDefensiveCrawler` | Arms defensive crawlers and improves their armor and mobility. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Weaponized Crawlers (Defensive) (`Upgrade_FSC_NODWeaponizedDefensiveCrawlers`) | - | `FSC_Portrait_NODDefensiveCrawler` | Arms defensive crawlers and improves their armor and mobility. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Weaponized Crawlers (Offensive) (`Upgrade_FSC_GDIWeaponizedOffensiveCrawlers`) | - | `FSC_Portrait_GDIOffensiveCrawler` | Arms offensive crawlers and improves their armor and mobility. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Weaponized Crawlers (Offensive) (`Upgrade_FSC_NODWeaponizedOffensiveCrawlers`) | - | `FSC_Portrait_NODOffensiveCrawler` | Arms offensive crawlers and improves their armor and mobility. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Weaponized Crawlers (Support) (`Upgrade_FSC_GDIWeaponizedSupportCrawlers`) | - | `FSC_Portrait_GDISupportCrawler` | Arms support crawlers and improves their armor and mobility. | - | 0:  | no unit effect (structure/power/ability tech) | - |
| Weaponized Crawlers (Support) (`Upgrade_FSC_NODWeaponizedSupportCrawlers`) | - | `FSC_Portrait_NODSupportCrawler` | Arms support crawlers and improves their armor and mobility. | - | 0:  | no unit effect (structure/power/ability tech) | - |

## Every unit

A unit row reads: the tech icons it shows, the techs its text lists, and the techs whose modules really reach it.

| Unit | Side | Tech icons shown | Techs in its text | Techs with a real effect | Verdict |
|---|---|---|---|---|---|
| `FR_OpeningCrawlerDispatchGDI` | GDI | Sonic Repulsion Field | Advanced Turbines, Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `FR_OpeningCrawlerDispatchNOD` | Nod | Laser Fencing, Blue Tiberium Core | Laser Fencing | Laser Fencing | icon without effect on the unit: Blue Tiberium Core |
| `FSC_GDIArbalest` | GDI | - | - | - | ok |
| `FSC_GDIArbiter` | GDI | - | - | - | ok |
| `FSC_GDIArcus` | GDI | Adaptive Armor, Overkill | Adaptive Armor, Overkill | Adaptive Armor, Overkill | ok |
| `FSC_GDIAvalanche` | GDI | - | - | - | ok |
| `FSC_GDIBulldog` | GDI | Nano-Repair Systems, Overkill | Nano-Repair Systems, Adaptive Armor, Overkill | Adaptive Armor, Nano-Repair Systems, Overkill | ok |
| `FSC_GDIHammerhead_EP1` | GDI | HE Ammo, Overkill | HE Ammo, Adaptive Armor, Overkill | Adaptive Armor, HE Ammo, Overkill | ok |
| `FSC_GDIHunterTank` | GDI | Nano-Repair Systems, Overkill | Nano-Repair Systems, Adaptive Armor, Overkill | Adaptive Armor, Nano-Repair Systems, Overkill | ok |
| `FSC_GDIHurricane` | GDI | HE Ammo, Adaptive Armor | HE Ammo, Adaptive Armor | Adaptive Armor, HE Ammo | ok |
| `FSC_GDIMammothTank_EP1` | GDI | Rail Guns, Adaptive Armor | Nano-Repair Systems, Adaptive Armor, Overkill, Rail Guns, Rail Accelerators | Adaptive Armor, Nano-Repair Systems, Overkill, Rail Accelerators, Rail Guns | ok |
| `FSC_GDIMastodon` | GDI | Resonance Amplifiers, Overkill | HE Ammo, Nano-Repair Systems, Adaptive Armor, Overkill, Resonance Amplifiers | Adaptive Armor, HE Ammo, Nano-Repair Systems, Overkill, Resonance Amplifiers | ok |
| `FSC_GDIOrca_EP1` | GDI | Overkill, Adaptive Armor | Adaptive Armor, Overkill | Adaptive Armor, Overkill | ok |
| `FSC_GDIPaladin` | GDI | Adaptive Armor, Overkill | Adaptive Armor, Overkill | Adaptive Armor, Overkill | ok |
| `FSC_GDIRhino` | GDI | Adaptive Armor, Sonic Weaponry | Nano-Repair Systems, Adaptive Armor, Sonic Weaponry | Adaptive Armor, Nano-Repair Systems, Sonic Weaponry | ok |
| `FSC_GDISheppardTank` | GDI | Rail Accelerators, Rail Guns | Nano-Repair Systems, Adaptive Armor, Rail Guns, Rail Accelerators | Adaptive Armor, Nano-Repair Systems, Rail Accelerators, Rail Guns | ok |
| `FSC_GDIShockwave` | GDI | Nano-Repair Systems, Resonance Amplifiers | Nano-Repair Systems, Adaptive Armor, Resonance Amplifiers | Adaptive Armor, Nano-Repair Systems, Resonance Amplifiers | ok |
| `FSC_GDIThunderhead` | GDI | Adaptive Armor, Thermobaric Missiles | Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor | Adaptive Armor, Nano-Repair Systems, Thermobaric Missiles | ok |
| `FSC_GDIWolf` | GDI | Nano-Repair Systems, HE Ammo | HE Ammo, Nano-Repair Systems, Adaptive Armor, Sonic Weaponry | Adaptive Armor, HE Ammo, Nano-Repair Systems, Sonic Weaponry | ok |
| `FSC_GDIZoneEnforcerSquad` | GDI | HE Ammo, Composite Packs | Composite Packs, HE Ammo | Composite Packs, HE Ammo | ok |
| `FSC_GDIZoneLancerSquad` | GDI | Composite Packs, Laser Range-Finder | Composite Packs, Laser Range-Finder | Composite Packs, Laser Range-Finder | ok |
| `FSC_NODBasilisk` | Nod | Purifying Laser, Electromagnetic Plating | Purifying Laser, Electromagnetic Plating | Electromagnetic Plating, Purifying Laser | ok |
| `FSC_NODCenturion` | Nod | Charged Particle Beams, Electromagnetic Plating | Charged Particle Beams, Electromagnetic Plating | Charged Particle Beams, Electromagnetic Plating | ok |
| `FSC_NODCobra` | Nod | Firestorm Ignition | Firestorm Ignition, Electromagnetic Plating | Electromagnetic Plating, Firestorm Ignition | ok |
| `FSC_NODEiffel` | Nod | Blue Tiberium Catalyst, Purifying Laser | Purifying Laser, Blue Tiberium Catalyst, Electromagnetic Plating | Blue Tiberium Catalyst, Electromagnetic Plating, Purifying Laser | ok |
| `FSC_NODFlameColumn` | Nod | Firestorm Ignition | Firestorm Ignition | Firestorm Ignition | ok |
| `FSC_NODFlameTank_EP1` | Nod | Purifying Flame, Electromagnetic Plating | Electromagnetic Plating, Purifying Flame | Electromagnetic Plating, Purifying Flame | ok |
| `FSC_NODHarpy` | Nod | Tiberium Core Missiles, Blue Tiberium Core | Tiberium Core Missiles, Blue Tiberium Core, Red Tiberium Core, Electromagnetic Plating | Blue Tiberium Core, Electromagnetic Plating, Red Tiberium Core, Tiberium Core Missiles | ok |
| `FSC_NODIgnitor` | Nod | - | - | - | ok |
| `FSC_NODIndra` | Nod | Firestorm Ignition, Electromagnetic Plating | Firestorm Ignition, Electromagnetic Plating | Electromagnetic Plating, Firestorm Ignition | ok |
| `FSC_NODMontauk` | Nod | Purifying Laser, Electromagnetic Plating | Purifying Laser, Electromagnetic Plating | Electromagnetic Plating, Purifying Laser | ok |
| `FSC_NODObeliskOfRevelation` | Nod | Purifying Laser | Purifying Laser | Purifying Laser | ok |
| `FSC_NODSalamander` | Nod | Tiberium Core Missiles, Blue Tiberium Core | Tiberium Core Missiles, Blue Tiberium Core, Red Tiberium Core, Electromagnetic Plating | Blue Tiberium Core, Electromagnetic Plating, Red Tiberium Core, Tiberium Core Missiles | ok |
| `FSC_NODScorpionTank_EP1` | Nod | Purifying Laser, Electromagnetic Plating | Purifying Laser, Electromagnetic Plating | Electromagnetic Plating, Purifying Laser | ok |
| `FSC_NODSiren` | Nod | Tiberium Core Missiles, Purifying Laser | Tiberium Core Missiles, Blue Tiberium Core, Red Tiberium Core, Purifying Laser, Electromagnetic Plating | Blue Tiberium Core, Electromagnetic Plating, Purifying Laser, Red Tiberium Core, Tiberium Core Missiles | ok |
| `FSC_NODStealthTank_EP1` | Nod | Tiberium Core Missiles, Blue Tiberium Core | Tiberium Core Missiles, Blue Tiberium Core, Red Tiberium Core, Electromagnetic Plating | Blue Tiberium Core, Electromagnetic Plating, Red Tiberium Core, Tiberium Core Missiles | ok |
| `FSC_NODTemplarSquad` | Nod | Purifying Laser, Cybernetic Augmentation | Purifying Laser, Cybernetic Augmentation | Cybernetic Augmentation, Purifying Laser | ok |
| `FSC_NODTrebuchetBattery` | Nod | Tiberium Core Missiles, Blue Tiberium Core | Tiberium Core Missiles, Blue Tiberium Core, Red Tiberium Core | Blue Tiberium Core, Red Tiberium Core, Tiberium Core Missiles | ok |
| `FSC_NODUnderminer` | Nod | Purifying Laser, Electromagnetic Plating | Purifying Laser, Electromagnetic Plating, Tiberium Core Missiles, Blue Tiberium Core, Red Tiberium Core | Blue Tiberium Core, Electromagnetic Plating, Purifying Laser, Red Tiberium Core, Tiberium Core Missiles | ok |
| `FSC_NODViper` | Nod | Purifying Laser, Electromagnetic Plating | Firestorm Ignition, Purifying Laser, Electromagnetic Plating | Electromagnetic Plating, Firestorm Ignition, Purifying Laser | ok |
| `FSC_NODWidow` | Nod | Purifying Laser, Electromagnetic Plating | Purifying Laser, Electromagnetic Plating | Electromagnetic Plating, Purifying Laser | ok |
| `GDIAPC` | GDI | HE Ammo, Adaptive Armor | HE Ammo, Nano-Repair Systems, Adaptive Armor | Adaptive Armor, HE Ammo, Nano-Repair Systems | ok |
| `GDIAdvancedLab` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIAirTower` | GDI | Battle Drones, Sonic Repulsion Field | Battle Drones, Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIArmadillo` | GDI | HE Ammo, Adaptive Armor | HE Ammo, Nano-Repair Systems, Adaptive Armor | Adaptive Armor, HE Ammo, Nano-Repair Systems | ok |
| `GDIArmory` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIBarracks` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIBarracksPVEGameMode` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIColossus` | GDI | Rail Guns, Adaptive Armor | HE Ammo, Laser Range-Finder, Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor, Rail Guns, Rail Accelerators | Adaptive Armor, HE Ammo, Laser Range-Finder, Nano-Repair Systems, Rail Accelerators, Rail Guns, Thermobaric Missiles | ok |
| `GDICommandPost` | GDI | Sonic Repulsion Field | Composite Packs, EMP Grenades, Tiberium Field Suits, Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDICommando` | GDI | Composite Packs, Laser Range-Finder | Composite Packs, Laser Range-Finder, HE Ammo | Composite Packs, HE Ammo, Laser Range-Finder | ok |
| `GDICommando_EA` | GDI | Composite Packs, HE Ammo | Composite Packs, HE Ammo | Composite Packs, HE Ammo | ok |
| `GDICrane` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDICranePVEGameMode` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIDisruptor` | GDI | Nano-Repair Systems, Adaptive Armor | Nano-Repair Systems, Adaptive Armor | Adaptive Armor, Nano-Repair Systems | ok |
| `GDIEngineer` | GDI | Tiberium Field Suits, HE Ammo | Battle Drones, Tiberium Field Suits, HE Ammo | Battle Drones, HE Ammo, Tiberium Field Suits | ok |
| `GDIEngineerPVEGameMode` | GDI | Tiberium Field Suits, HE Ammo | Battle Drones, Tiberium Field Suits, HE Ammo | Battle Drones, HE Ammo, Tiberium Field Suits | ok |
| `GDIFalcon` | GDI | Thermobaric Missiles, Adaptive Armor | Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor | Adaptive Armor, Nano-Repair Systems, Thermobaric Missiles | ok |
| `GDIFireHawk` | GDI | Stratofighter Booster, Thermobaric Missiles | Ceramic Plating, Thermobaric Missiles | Ceramic Plating, Thermobaric Missiles | icon without effect on the unit: Stratofighter Booster |
| `GDIGolumCannon` | GDI | Rail Guns, Rail Accelerators | Rail Guns, Rail Accelerators | Rail Accelerators, Rail Guns | ok |
| `GDIGrenadeSoldierSquad` | GDI | Tiberium Field Suits, EMP Grenades | EMP Grenades, Tiberium Field Suits, Sonic Weaponry | Sonic Weaponry, Tiberium Field Suits | icon without effect on the unit: EMP Grenades |
| `GDIHammerhead` | GDI | Ceramic Plating, HE Ammo | Ceramic Plating, HE Ammo | Ceramic Plating, HE Ammo | ok |
| `GDIHarvester` | GDI | Nano-Repair Systems, Adaptive Armor | Nano-Repair Systems, Adaptive Armor | Adaptive Armor, Nano-Repair Systems | ok |
| `GDIHarvesterPVEGameMode` | GDI | Nano-Repair Systems, Adaptive Armor | Nano-Repair Systems, Adaptive Armor | Adaptive Armor, Nano-Repair Systems | ok |
| `GDIIonCannonControl` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIIonCannonControlPVEGameMode` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIJetpackTrooper` | GDI | Tiberium Field Suits, HE Ammo | Composite Packs, Tiberium Field Suits, HE Ammo | Composite Packs, HE Ammo, Tiberium Field Suits | ok |
| `GDIJuggernaught` | GDI | Overkill, Adaptive Armor | Composite Packs, Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor, Overkill | Adaptive Armor, Composite Packs, Nano-Repair Systems, Overkill, Thermobaric Missiles | ok |
| `GDIKodiak` | GDI | Overkill, Adaptive Armor | Adaptive Armor, Overkill | Adaptive Armor, Overkill | ok |
| `GDIMARV` | GDI | Thermobaric Missiles, Adaptive Armor | Laser Range-Finder, Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor | Adaptive Armor, Laser Range-Finder, Nano-Repair Systems, Thermobaric Missiles | ok |
| `GDIMCV` | GDI | Nano-Repair Systems | Nano-Repair Systems | Nano-Repair Systems | ok |
| `GDIMCVPVEGameMode` | GDI | Nano-Repair Systems | Nano-Repair Systems | Nano-Repair Systems | ok |
| `GDIMRT` | GDI | Nano-Repair Systems, Adaptive Armor | Battle Drones, Nano-Repair Systems, Adaptive Armor, HE Ammo | Adaptive Armor, Battle Drones, HE Ammo, Nano-Repair Systems | ok |
| `GDIMammoth` | GDI | Rail Guns, Thermobaric Missiles | Laser Range-Finder, Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor, Rail Guns, Rail Accelerators | Adaptive Armor, Laser Range-Finder, Nano-Repair Systems, Rail Accelerators, Rail Guns, Thermobaric Missiles | ok |
| `GDIMammothMK2` | GDI | Thermobaric Missiles, Adaptive Armor | HE Ammo, Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor, Rail Accelerators | Adaptive Armor, HE Ammo, Nano-Repair Systems, Rail Accelerators, Thermobaric Missiles | ok |
| `GDIMedicSquad` | GDI | Tiberium Field Suits, HE Ammo | Tiberium Field Suits, HE Ammo | HE Ammo, Tiberium Field Suits | ok |
| `GDIMedicalBay` | GDI | Battle Drones, Sonic Repulsion Field | Battle Drones, Sonic Repulsion Field | Battle Drones, HE Ammo, Sonic Repulsion Field | ok |
| `GDIMissileBattery` | GDI | Thermobaric Missiles, Sonic Weaponry | Thermobaric Missiles | Thermobaric Missiles | icon without effect on the unit: Sonic Weaponry |
| `GDIMissileSoldierSquad` | GDI | Tiberium Field Suits, Thermobaric Missiles | Tiberium Field Suits, Thermobaric Missiles | Thermobaric Missiles, Tiberium Field Suits | ok |
| `GDIMobileEMP` | GDI | Nano-Repair Systems, Adaptive Armor | Nano-Repair Systems, Adaptive Armor | Adaptive Armor, Nano-Repair Systems | ok |
| `GDIMoneyCrate` | GDI | - | - | - | ok |
| `GDIOrca` | GDI | Ceramic Plating, Thermobaric Missiles | Ceramic Plating, Thermobaric Missiles | Ceramic Plating, Thermobaric Missiles | ok |
| `GDIOrcaBattleFortress` | GDI | Ceramic Plating | Ceramic Plating, Thermobaric Missiles | Battle Drones, Ceramic Plating, HE Ammo, Thermobaric Missiles | ok |
| `GDIPaladinTank` | GDI | HE Ammo, Rail Guns | HE Ammo, Laser Range-Finder, Nano-Repair Systems, Adaptive Armor, Rail Guns, Rail Accelerators | Adaptive Armor, HE Ammo, Laser Range-Finder, Nano-Repair Systems, Rail Accelerators, Rail Guns | ok |
| `GDIPitbull` | GDI | Thermobaric Missiles, Adaptive Armor | Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor | Adaptive Armor, Nano-Repair Systems, Thermobaric Missiles | ok |
| `GDIPowerPlant` | GDI | Sonic Repulsion Field | Advanced Turbines, Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIPowerPlantPVEGameMode` | GDI | Sonic Repulsion Field | Advanced Turbines, Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIPredator` | GDI | Rail Guns, Thermobaric Missiles | Laser Range-Finder, Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor, Rail Guns, Rail Accelerators | Adaptive Armor, Laser Range-Finder, Nano-Repair Systems, Rail Accelerators, Rail Guns, Thermobaric Missiles | ok |
| `GDIReclamatorHub` | GDI | Battle Drones, Sonic Repulsion Field | Battle Drones, Sonic Repulsion Field | Battle Drones, HE Ammo, Sonic Repulsion Field | ok |
| `GDIReclamatorHubPVEGameMode` | GDI | Battle Drones, Sonic Repulsion Field | Battle Drones, Sonic Repulsion Field | Battle Drones, HE Ammo, Sonic Repulsion Field | ok |
| `GDIRefinery` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIRefineryPVEGameMode` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDIRifleSoldierSquad` | GDI | Tiberium Field Suits, HE Ammo | Tiberium Field Suits, HE Ammo | HE Ammo, Tiberium Field Suits | ok |
| `GDIRig` | GDI | Nano-Repair Systems, Adaptive Armor | Nano-Repair Systems, Adaptive Armor | Adaptive Armor, Nano-Repair Systems | ok |
| `GDIRippleRocketBattery` | GDI | Thermobaric Missiles, Sonic Weaponry | Thermobaric Missiles | Thermobaric Missiles | icon without effect on the unit: Sonic Weaponry |
| `GDISandstorm` | GDI | Thermobaric Missiles, Adaptive Armor | Nano-Repair Systems, Thermobaric Missiles, Adaptive Armor | Adaptive Armor, Nano-Repair Systems, Thermobaric Missiles | ok |
| `GDISniperSquad` | GDI | Tiberium Field Suits, HE Ammo | Tiberium Field Suits, HE Ammo | HE Ammo, Tiberium Field Suits | ok |
| `GDISonicTank` | GDI | Resonance Amplifiers, Adaptive Armor | Nano-Repair Systems, Adaptive Armor, Resonance Amplifiers | Adaptive Armor, Nano-Repair Systems, Resonance Amplifiers | ok |
| `GDISpaceCommandUplink` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDISurveyor` | GDI | Nano-Repair Systems | Nano-Repair Systems | Nano-Repair Systems | ok |
| `GDISurveyorPVEGameMode` | GDI | Nano-Repair Systems | Nano-Repair Systems | Nano-Repair Systems | ok |
| `GDITerraformingStation` | GDI | Resonance Amplifiers | Resonance Amplifiers | Resonance Amplifiers | ok |
| `GDITiberiumProcessingPlant` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `GDITiberiumSilo` | GDI | - | - | - | ok |
| `GDITitan` | GDI | Rail Guns, Adaptive Armor | Laser Range-Finder, Nano-Repair Systems, Adaptive Armor, Rail Guns, Rail Accelerators | Adaptive Armor, Laser Range-Finder, Nano-Repair Systems, Rail Accelerators, Rail Guns | ok |
| `GDIWallHub` | GDI | - | - | - | ok |
| `GDIWarFactory` | GDI | Battle Drones, Sonic Repulsion Field | Battle Drones, Sonic Repulsion Field | Battle Drones, HE Ammo, Sonic Repulsion Field | ok |
| `GDIWarFactoryPVEGameMode` | GDI | Battle Drones, Sonic Repulsion Field | Battle Drones, Sonic Repulsion Field | Battle Drones, HE Ammo, Sonic Repulsion Field | ok |
| `GDIWatchTower` | GDI | HE Ammo | HE Ammo | HE Ammo | ok |
| `GDIWolverine` | GDI | HE Ammo, Adaptive Armor | HE Ammo, Nano-Repair Systems, Adaptive Armor | Adaptive Armor, HE Ammo, Nano-Repair Systems | ok |
| `GDIZoneDefenderSquad` | GDI | Composite Packs, Resonance Amplifiers | Composite Packs, Resonance Amplifiers | Composite Packs, Resonance Amplifiers | ok |
| `GDIZoneRaiderSquad` | GDI | Composite Packs, Resonance Amplifiers | Composite Packs, Thermobaric Missiles, Resonance Amplifiers | Composite Packs, Resonance Amplifiers, Thermobaric Missiles | ok |
| `GDIZoneTrooperSquad` | GDI | Composite Packs, Rail Accelerators | Composite Packs, Rail Accelerators | Composite Packs, Rail Accelerators | ok |
| `GDI_ASATDefense` | GDI | Sonic Repulsion Field | Sonic Repulsion Field | Sonic Repulsion Field | ok |
| `MutantAPC` | GDI | Nano-Repair Systems, Propaganda Speakers | Nano-Repair Systems, Propaganda Speakers | Nano-Repair Systems, Propaganda Speakers | ok |
| `MutantDevilsTongue` | GDI | Liquefied Contamination Mix, Blue Ichor Agglutination | Nano-Repair Systems, Liquefied Contamination Mix, Blue Ichor Agglutination | Blue Ichor Agglutination, Liquefied Contamination Mix, Nano-Repair Systems | ok |
| `MutantFiendSquad` | GDI | Composite Packs, Advanced Articulators | Composite Packs, Cybernetic Augmentation, Advanced Articulators | Advanced Articulators, Composite Packs, Cybernetic Augmentation | ok |
| `MutantGhostStalker` | GDI | Ichor Plating, Cybernetic Augmentation | Composite Packs, Cybernetic Augmentation, Ichor Plating | Composite Packs, Cybernetic Augmentation, Ichor Plating | ok |
| `MutantHumvee` | GDI | Charged Particle Beams, Blue Ichor Agglutination | Nano-Repair Systems, Charged Particle Beams, Blue Ichor Agglutination | Battle Drones, Blue Ichor Agglutination, Charged Particle Beams, HE Ammo, Nano-Repair Systems | ok |
| `MutantMLRS` | GDI | Liquefied Contamination Mix, Blue Ichor Agglutination | Nano-Repair Systems, Liquefied Contamination Mix, Blue Ichor Agglutination | Blue Ichor Agglutination, Liquefied Contamination Mix, Nano-Repair Systems | ok |
| `MutantMammoth` | GDI | Laser Range-Finder, Propaganda Speakers | Laser Range-Finder, Propaganda Speakers, Blue Ichor Agglutination | Blue Ichor Agglutination, Laser Range-Finder, Propaganda Speakers | ok |
| `MutantMarauderSquad` | GDI | HE Ammo, Black Templars | HE Ammo, Black Templars, Ichor Plating | Black Templars, HE Ammo, Ichor Plating | ok |
| `MutantPitbull` | GDI | Nano-Repair Systems, Blue Ichor Agglutination | Nano-Repair Systems, Blue Ichor Agglutination | Blue Ichor Agglutination, Nano-Repair Systems | ok |
| `MutantSalvager` | GDI | Composite Packs, Cybernetic Augmentation | Composite Packs, Cybernetic Augmentation, Ichor Plating | Composite Packs, Cybernetic Augmentation, Ichor Plating | ok |
| `MutantSalvagerPVEGameMode` | GDI | Composite Packs, Cybernetic Augmentation | Composite Packs, Cybernetic Augmentation, Ichor Plating | Composite Packs, Cybernetic Augmentation, Ichor Plating | ok |
| `MutantSkirmisherSquad` | GDI | Black Templars, Blue Ichor Agglutination | Composite Packs, Black Templars, Blue Ichor Agglutination | Black Templars, Blue Ichor Agglutination, Composite Packs | ok |
| `MutantViceroidSquad` | GDI | Composite Packs, Advanced Articulators | Composite Packs, Cybernetic Augmentation, Advanced Articulators | Advanced Articulators, Composite Packs, Cybernetic Augmentation | ok |
| `NODAttackBike` | Nod | Tiberium Core Missiles, Blue Tiberium Catalyst | Tiberium Core Missiles, Blue Tiberium Catalyst | Blue Tiberium Catalyst, Tiberium Core Missiles | ok |
| `NODAvatar` | Nod | Purifying Flame, Purifying Laser | Secondary Laser Module, Web Launcher Module, Stealth Generator Module, Purifying Laser, Propaganda Speakers, Purifying Flame, Energy Shield Module | Propaganda Speakers, Purifying Flame, Purifying Laser | ok |
| `NODAvengerTank` | Nod | Firestorm Ignition, Electromagnetic Plating | Firestorm Ignition, Electromagnetic Plating | Electromagnetic Plating, Firestorm Ignition | ok |
| `NODBanshee` | Nod | Explosive Tiberium Mixture, Blue Tiberium Core | Blue Tiberium Core, Explosive Tiberium Mixture | Blue Tiberium Core, Explosive Tiberium Mixture | ok |
| `NODBeamCannon` | Nod | Purifying Laser, Electromagnetic Plating | Purifying Laser, Electromagnetic Plating | Electromagnetic Plating, Purifying Laser | ok |
| `NODBlackHandSquad` | Nod | Purifying Flame, Tiberium Infusion | Purifying Flame, Cybernetic Augmentation, Tiberium Infusion | Cybernetic Augmentation, Purifying Flame, Tiberium Infusion | ok |
| `NODCommando` | Nod | Blue Tiberium Core, Cybernetic Augmentation | Blue Tiberium Core, Liquefied Contamination Mix, Cybernetic Augmentation, Tiberium Infusion | Blue Tiberium Core, Cybernetic Augmentation, Liquefied Contamination Mix, Tiberium Infusion | ok |
| `NODConfessorSquad` | Nod | Black Templars, Tiberium Infusion | Cybernetic Augmentation, Tiberium Infusion, Black Templars | Black Templars, Cybernetic Augmentation, Tiberium Infusion | ok |
| `NODCrane` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODCranePVEGameMode` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODCyborgCommando` | Nod | EMP Retrofitting, Blue Tiberium Core | Blue Tiberium Core, Purifying Flame | Blue Tiberium Core, Purifying Flame | icon without effect on the unit: EMP Retrofitting |
| `NODCyborgInfantrySquad` | Nod | Charged Particle Beams, Cybernetic Augmentation | Charged Particle Beams, Cybernetic Augmentation | Charged Particle Beams, Cybernetic Augmentation | ok |
| `NODDarkTwilight` | Nod | Propaganda Speakers, Blue Tiberium Core | Propaganda Speakers, Blue Tiberium Core | Blue Tiberium Core, Propaganda Speakers | ok |
| `NODDecimatorSquad` | Nod | Tiberium Core Missiles, Blue Tiberium Catalyst | Tiberium Core Missiles, Blue Tiberium Catalyst | Blue Tiberium Catalyst, Tiberium Core Missiles | ok |
| `NODDisruptionTower` | Nod | - | - | - | ok |
| `NODDropZone` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODDropZonePVEGameMode` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODEmissary` | Nod | - | - | - | ok |
| `NODEmissaryPVEGameMode` | Nod | - | - | - | ok |
| `NODFanaticSquad` | Nod | Tiberium Infusion, Cybernetic Augmentation | Cybernetic Augmentation, Tiberium Infusion | Cybernetic Augmentation, Tiberium Infusion | ok |
| `NODFlameTank` | Nod | Purifying Flame, Electromagnetic Plating | Purifying Flame, Electromagnetic Plating | Electromagnetic Plating, Purifying Flame | ok |
| `NODHandOfNOD` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODHandOfNODPVEGameMode` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODHangar` | Nod | Laser Fencing | Stealth Generators, Explosive Tiberium Mixture, Laser Fencing | Laser Fencing | ok |
| `NODHarvester` | Nod | Disruption Modules, Electromagnetic Plating | Disruption Modules, Electromagnetic Plating | Disruption Modules, Electromagnetic Plating | ok |
| `NODHarvesterPVEGameMode` | Nod | Disruption Modules, Electromagnetic Plating | Disruption Modules, Electromagnetic Plating | Disruption Modules, Electromagnetic Plating | ok |
| `NODIncineratorTower` | Nod | - | - | - | ok |
| `NODLaserCannon` | Nod | Quad Turrets, Purifying Laser | Quad Turrets, Purifying Laser | Purifying Laser, Quad Turrets | ok |
| `NODLeviathan` | Nod | Propaganda Speakers, Firestorm Ignition | Propaganda Speakers, Firestorm Ignition | Firestorm Ignition, Propaganda Speakers | ok |
| `NODMCV` | Nod | - | - | - | ok |
| `NODMCVPVEGameMode` | Nod | - | - | - | ok |
| `NODMantis` | Nod | Tiberium Core Missiles, Blue Tiberium Catalyst | Tiberium Core Missiles, Blue Tiberium Catalyst | Blue Tiberium Catalyst, Tiberium Core Missiles | ok |
| `NODMilitantRocketSquad` | Nod | Black Templars, Tiberium Core Missiles | Tiberium Core Missiles, Blue Tiberium Catalyst, Cybernetic Augmentation, Tiberium Infusion, Black Templars | Black Templars, Blue Tiberium Catalyst, Cybernetic Augmentation, Tiberium Core Missiles, Tiberium Infusion | ok |
| `NODMilitantSquad` | Nod | Black Templars, Tiberium Infusion | Cybernetic Augmentation, Tiberium Infusion, Black Templars | Black Templars, Cybernetic Augmentation, Tiberium Infusion | ok |
| `NODMoneyCrate` | Nod | - | - | - | ok |
| `NODObelisk` | Nod | Purifying Laser | Purifying Laser, Crystal of Darkness | Purifying Laser | ok |
| `NODObliterator` | Nod | Blue Tiberium Core, Cybernetic Augmentation | Blue Tiberium Core, Cybernetic Augmentation | Blue Tiberium Core, Cybernetic Augmentation | ok |
| `NODOperationsCenter` | Nod | Laser Fencing | Quad Turrets, Propaganda Speakers, Laser Fencing | Laser Fencing | ok |
| `NODPhantom` | Nod | Electromagnetic Plating, Disruption Modules | Electromagnetic Plating, Disruption Modules | Disruption Modules, Electromagnetic Plating | ok |
| `NODPowerPlant` | Nod | Laser Fencing, Blue Tiberium Core | Laser Fencing | Laser Fencing | icon without effect on the unit: Blue Tiberium Core |
| `NODPowerPlantPVEGameMode` | Nod | Laser Fencing, Blue Tiberium Core | Laser Fencing | Laser Fencing | icon without effect on the unit: Blue Tiberium Core |
| `NODPropagandaTower` | Nod | - | - | - | ok |
| `NODPummelerSquad` | Nod | EMP Retrofitting, Firestorm Ignition | Firestorm Ignition | Firestorm Ignition | icon without effect on the unit: EMP Retrofitting |
| `NODRaiderTank` | Nod | Purifying Laser, Firestorm Ignition | Purifying Laser, Firestorm Ignition, Dozer Blade | Dozer Blade, Firestorm Ignition, Purifying Laser | ok |
| `NODReaper` | Nod | Purifying Laser, Cybernetic Augmentation | Purifying Laser, Cybernetic Augmentation | Cybernetic Augmentation, Purifying Laser | ok |
| `NODReckoner` | Nod | Dozer Blade, Propaganda Speakers | Propaganda Speakers, Dozer Blade | Dozer Blade, Propaganda Speakers | ok |
| `NODRedeemer` | Nod | Purifying Flame, Purifying Laser | Purifying Laser, Purifying Flame, Tiberium Core Missiles, Blue Tiberium Catalyst | Blue Tiberium Catalyst, Purifying Flame, Purifying Laser, Tiberium Core Missiles | ok |
| `NODRefinery` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODRefineryPVEGameMode` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODRocketBunker` | Nod | Quad Turrets, Tiberium Core Missiles | Quad Turrets, Tiberium Core Missiles, Blue Tiberium Catalyst | Blue Tiberium Catalyst, Quad Turrets, Tiberium Core Missiles | ok |
| `NODSaboteur` | Nod | Tiberium Infusion, Cybernetic Augmentation | Cybernetic Augmentation, Tiberium Infusion | Cybernetic Augmentation, Tiberium Infusion | ok |
| `NODSaboteurPVEGameMode` | Nod | Tiberium Infusion, Cybernetic Augmentation | Cybernetic Augmentation, Tiberium Infusion | Cybernetic Augmentation, Tiberium Infusion | ok |
| `NODScorpionBuggy` | Nod | EMP Retrofitting, Charged Particle Beams | Charged Particle Beams | Charged Particle Beams | icon without effect on the unit: EMP Retrofitting |
| `NODSecretShrine` | Nod | Laser Fencing | Charged Particle Beams, Black Templars, Purifying Flame, Blue Tiberium Core, Laser Fencing | Laser Fencing | ok |
| `NODShadowSquad` | Nod | Purifying Laser, Cybernetic Augmentation | Purifying Laser, Cybernetic Augmentation, Tiberium Infusion | Cybernetic Augmentation, Purifying Laser, Tiberium Infusion | ok |
| `NODShredderTurretHub` | Nod | Quad Turrets, Charged Particle Beams | Quad Turrets, Charged Particle Beams | Charged Particle Beams, Quad Turrets | ok |
| `NODSpecterArtillery` | Nod | Firestorm Ignition, Electromagnetic Plating | Firestorm Ignition, Electromagnetic Plating | Electromagnetic Plating, Firestorm Ignition | ok |
| `NODSpiderDrone` | Nod | Purifying Laser, Electromagnetic Plating | Purifying Laser, Electromagnetic Plating | Electromagnetic Plating, Purifying Laser | ok |
| `NODSpySatellite` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODStealthTank` | Nod | Tiberium Core Missiles, Blue Tiberium Catalyst | Tiberium Core Missiles, Blue Tiberium Catalyst | Blue Tiberium Catalyst, Tiberium Core Missiles | ok |
| `NODTechAssemblyPlant` | Nod | Laser Fencing | Purifying Laser, Tiberium Core Missiles, Firestorm Ignition, Laser Fencing, Blue Tiberium Catalyst | Laser Fencing | ok |
| `NODTemple` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODTempleOfNOD` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODTempleOfNODPVEGameMode` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODTerrorDrone` | Nod | Disruption Modules, Electromagnetic Plating | Disruption Modules, Electromagnetic Plating | Disruption Modules, Electromagnetic Plating | ok |
| `NODTiberiumLiquidationFacility` | Nod | Laser Fencing | Blue Tiberium Core, Laser Fencing | Laser Fencing | ok |
| `NODTiberiumSilo` | Nod | - | - | - | ok |
| `NODTiberiumTrooperSquad` | Nod | Tiberium Infusion, Cybernetic Augmentation | Blue Tiberium Core, Liquefied Contamination Mix, Cybernetic Augmentation, Tiberium Infusion | Blue Tiberium Core, Cybernetic Augmentation, Liquefied Contamination Mix, Tiberium Infusion | ok |
| `NODToxinTank` | Nod | Blue Tiberium Core, Liquefied Contamination Mix | Blue Tiberium Core, Liquefied Contamination Mix | Blue Tiberium Core, Liquefied Contamination Mix | ok |
| `NODVenom` | Nod | Stealth Generators, Charged Particle Beams | Charged Particle Beams, Activate Stealth Generator | Charged Particle Beams | icon without effect on the unit: Stealth Generators |
| `NODVertigo` | Nod | Firestorm Ignition, Electromagnetic Plating | Firestorm Ignition, Electromagnetic Plating | Electromagnetic Plating, Firestorm Ignition | ok |
| `NODWallHub` | Nod | - | - | - | ok |
| `NODWarmechFacility` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
| `NODWarmechFacilityPVEGameMode` | Nod | Laser Fencing | Laser Fencing | Laser Fencing | ok |
