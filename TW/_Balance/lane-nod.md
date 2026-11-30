# Balance audit, Nod vehicles, defenses and infantry lane

Scope: the thirteen live imported (`FSC_`) units of this lane, plus four retired infantry in one line each.
Vehicles: Centurion, Eiffel, Flame Tank MK.II, Scorpion Tank MK.II, Stealth Tank MK.II, Montauk. Defenses: Flame
Column, Ignitor, Obelisk of Revelation, Trebuchet Battery. Infantry: Templar Squad, Zone Enforcer Squad, Zone Lancer
Squad. Read-only: nothing in the project was edited, built or deployed.
Companion: [`matrix.md`](matrix.md) (armor x damage tables, scalar conventions, written by the reviewer).

**Structure.** Parts 1-3 are the *survey*: facts, derived stats, comparisons and verdicts. Part 4 holds every
suggestion and is clearly marked. **The owner decides every number; nothing here is applied or assumed accepted.**

**Not covered here.** The owner hunches about Sheppard Tank (too little damage) and Mastodon (too strong) are GDI ground
units in another lane. This lane has no data on them, so it neither confirms nor refutes them.

## Citation key and method

- `GO:<name>` = `_Build\source\assets\GameObject_<name>.xml` (`BuildCost`, `BuildTime`, `MaxSimultaneousOfType`,
  `ArmorSet`, `LocomotorSet Speed`, `Body/ActiveBody MaxHealth`, `GameDependency`, `WeaponSetUpdate` slots).
  `WT:<name>` = `WeaponTemplate_<name>.xml` (`AttackRange`, `ClipSize`, `PreAttackDelay`, `FiringDuration`,
  `ClipReloadTime`, `AntiMask`, `DamageNugget Damage / DamageType / Radius / DamageScalarDetails`). Projectile damage
  lives in a separate `...Warhead` WeaponTemplate reached through `ProjectileNugget WarheadTemplate`.
  `AT:<name>` = `ArmorTemplate_<name>.xml`. `roster.json` = `_Build\roster.json`.
- Native Firestorm values come from `_Build\inputs\firestorm-112-source.pkl` (the 1.12 declarations), read
  with the same extractor as the imports, so every number is on one yardstick. Native objects are cited by id.
- Shared veterancy (`ExperienceLevelTemplate`, `AttributeModifier Unit_Veteran/Elite/Heroic`) is identical for
  imports and natives: thresholds are 3x / 6x / 9x the unit price in XP, and the modifiers are +10/15/25% damage and
  health, +75% rate of fire at Heroic. It does not separate any pair below, so it is not repeated per unit.

**Derived figures (all *derived*, not literal attributes).**
- *DPS* = (damage of all `DamageNugget`s incl. delayed ticks and warhead nuggets, per shot) x ClipSize / cycle, with
  cycle = (ClipSize - 1) x FiringDuration + ClipReloadTime + PreAttackDelay (per shot if `PER_SHOT`, else per clip).
  Missing timers are floored at one frame (1/30 s). Every weapon slot is summed; a slot's *base* variant is its first
  listed weapon and *best* is its strongest upgrade variant (research and status bits permitting).
- *DPS vs target class* applies `DamageScalarDetails` filters (infantry / vehicle / structure / aircraft) and the
  target armor's per-family percentage; the vehicle reference armor is native `GenericVehicleArmor`, infantry is
  `GenericArmoredSoldierArmor`, structure is `FSC_GenericDefenseStructureArmor`, air is `GenericAircraftArmor`.
  A weapon only counts against a class its `AntiMask` allows.
- *Effective health* (EHP) = health / armor percentage for a damage family (`Default` if the family is unlisted).
- **Limits.** Garrison-only damage (`DamageContainedNugget`), burning fields, OCL-spawned objects, status-effect
  nuggets and instant-kill mechanics are not converted to DPS. Native objects that depend on those (Specter
  Artillery, Incinerator Tower, Shadow, Fanatic, Beam Cannon, Commando, Sonic Tank, Behemoth/Juggernaut, Zone Trooper,
  Zone Raider) are excluded from comparisons because their DPS cannot be trusted. The two native "Rocket Bunker" and
  "Missile Battery" defenses are anti-air only and are not ground comparators. Nothing was run in the game.

## Part 1. Summary

DPS columns are *vs a standard vehicle (native `GenericVehicleArmor`), base -> best*; for squads the whole squad.

| Unit | Price | HP | Speed | DPS vs vehicle (base -> best) | Verdict | Confidence |
|---|---|---|---|---|---|---|
| Centurion | $2400 | 8,500 | 40 | 608 -> 976 | **FINE** | medium |
| Eiffel | $3000 | 14,000 | 65 | 1,247 -> 1,602 (+AA 246 -> 336) | **OVERPOWERED** | high |
| Flame Tank MK.II | $1600 | 4,000 | 90 | 1,000 -> 1,875 | **ROLE CLASH** (OVERPOWERED vs vehicles) | high on numbers, medium on cause |
| Scorpion Tank MK.II | $1200 | 3,500 | 60 | 207 -> 284 (+AA 311 -> 426) | **FINE** (low side on DPS) | medium |
| Stealth Tank MK.II | $2000 | 3,000 | 140 | 353 -> 529 (+AA 941 -> 1,412) | **OVERPOWERED** | medium |
| Montauk | $5500 | 19,500 | 38 | 1,138 -> 1,345 (+AA 857) | **OVERPOWERED** | high |
| Flame Column | $2500 | 11,500 | - | 341 single target, r60 splash | **FINE** | low |
| Ignitor | $3500 | 15,000 | - | 1,577 single target, r100 splash, ground + air | **OVERPOWERED** | medium |
| Obelisk of Revelation | $3000 | 12,500 | - | 533 -> 583 | **FINE** (durable) | medium |
| Trebuchet Battery | $1500 | 6,000 | - | 281 -> 369 (+AA 375 -> 492) | **FINE** (low side) | low |
| Templar Squad (3) | $900 | 1,800 | 65 | 450 -> 600 | **FINE** | medium |
| Zone Enforcer Squad (2) | $900 | 850 | 55 | 333 -> 697 (vs infantry 539 -> 1,206) | **ROLE CLASH** (OVERPOWERED vs infantry) | medium |
| Zone Lancer Squad (2) | $1600 | 1,640 | 55 | 660 | **FINE** | low |

The recurring cause is not a single price or health number. It is the **damage family**: imported weapons deal
LASER, BLAST and PIERCE, which no native armor lists, so every native unit takes them at 100%; imported armors list
BLAST and LASER explicitly (and often LASER 30-90%). See Part 3.

## Part 2. Per-unit survey

### 2.1 Centurion (`FSC_NODCenturion`)

- **Price / time / gate.** `GO:NODCenturion` BuildCost 2400, BuildTime 24, needs `Upgrade_FSC_NODSubterraneanOperationsUplink_Vehicle`
  ($2000, 5 s, `UpgradeTemplate_Upgrade_FSC_NODSubterraneanOperationsUplink_Vehicle`). Produced at Warmech Facility, Drop Zone,
  Nod Offensive Crawler (deployed) and Support Crawler (vehicle form). The native Mammoth needs a GDI Armory.
- **Health / armor / speed.** MaxHealth 8,500; `AT:GenericWalkerArmor_NODCenturion`: Default 105%, cannon 90, rocket 65, grenade 15,
  gun 15, sniper 1, blast 25, laser 90; side 110 / rear 150. Speed 40 (`FSC_NODCenturionLocomotor`, turn 1.5 s). Vision 375.
- **Weapons.** `WT:NODCenturionCannon` 1,150 CANNON + 65 BLAST r8, range 375, 2.0 s reload, hits ground and air, no fire on the move:
  608 DPS. Research `Upgrade_NodTechCenterChargedParticleBeam` ($1500, 45 s) sets both status bits RIDER2 and RIDER3, so the unit
  selects `...SuperChargedParticleBeam` (2,000 CANNON, range 350, 0.3 s + 1.75 s): 976 DPS. The intermediate `...ChargedParticleBeam`
  (1,800) is never selected. Veterancy and the Multifunction/Electromagnetic Plating upgrades (`FSC_AttributeModifier_NODEPPlatingArmorEffect`: armor 80%, EMP immunity, $3000) apply.
- **Derived.** $2400, HP/$1000 3,542, DPS/$1000 253 base, 407 best. EHP: cannon 9,444, rocket 13,077, gun/grenade 56,667, blast 34,000, laser 9,444.
- **Comparators (same tier).** Native Mammoth Tank `GDIMammoth` $2700 / 11,500 HP / speed 45 / 533 -> 900 DPS; EHP cannon 11,500, gun/grenade 46,000,
  blast 11,500. Native Colossus $2000 / 9,500 / 40 / 214 -> 456. Native Purifier Warmech `NODAvatar` $2500 / 10,800 / 50 / 700 -> 2,074 (flame-based).
- **Counter web.** Cannon-heavy vehicles are its natural counter (cannon 90%, laser 90%); infantry guns and flamers are weak against it (15%), and it is
  better than native tanks against BLAST (25% vs 100%). It does not break the web: it behaves as a mid heavy with a flamer/gun resistance.
- **Verdict: FINE** (medium). Price, DPS and durability sit on the Mammoth line; it has 26% less HP and 11% less price, with equal or better DPS, and a much better
  guard against the NOD/GDI infantry and flame counters. Watch: the one-step beam upgrade.

### 2.2 Eiffel (`FSC_NODEiffel`)

- **Price / time / gate.** `GO:NODEiffel` $3000, 30 s, same vehicle uplink. Same production sources as the Centurion.
- **Health / armor / speed.** 14,000; `AT:GenericWalkerArmor_Superheavy`: cannon 80, rocket 65, grenade 15, gun 15, blast 25, laser 80. Speed 65 (`FSC_NODAvatar_EP1Locomotor`, turn 3 s). Vision 450.
- **Weapons.** Four independent `WT:NODEiffelPlasmaBlaster` slots (slots 2-5): 650 CANNON r18 (structure x0.9) + 75 BLAST r8 (infantry x1.1), range 375, 2.6 s,
  ground and structures only, **fire while moving**: 279 DPS each, 1,116 DPS. With `Upgrade_BlueTiberiumCatalyst` ($2500) the Blue Tiberium Reserves variant is 850 CANNON r20: 1,424 DPS. A chest
  laser `WT:NODEiffelChestLaser` (550 LASER r8, 3.35 s, x1.5 vs aircraft) adds 164 DPS and anti-air; Purifying Laser `...MillenniumLasers` 750: 224 DPS.
- **Derived.** $3000; HP/$1000 4,667 (best of any vehicle in this lane); DPS vs vehicle 1,247 base -> 1,602 best; best 534 DPS/$1000. EHP: cannon 17,500, gun/grenade 93,333, blast 56,000, laser 17,500.
- **Comparators.** Mammoth Tank $2700 / 11,500 / 45 / 533 -> 900. Epic tier at $5000: Mammoth Walker MK.II 22,000 HP / 25 / 1,018 -> 1,288 (EHP cannon 55,000); Redeemer 13,500 HP / 40 / 419 -> 632 (EHP cannon 45,000).
- **Counter web.** It fires on the move at 375 range with splash, from a hull that natives' guns, grenades and flames barely hurt. Against the Mammoth it has 1.2x HP, 1.4x speed, 1.8-2.3x DPS for 1.11x price. It overlaps the $5000 epics in DPS at 60% of their price,
  and only their armor (cannon 30-40%) keeps it below them in cannon EHP.
- **Verdict: OVERPOWERED** (high) against its price tier.

### 2.3 Flame Tank MK.II (`FSC_NODFlameTank_EP1`)

- **Price / time / gate.** `GO:NODFlameTank_EP1` $1600, 16 s, vehicle uplink; native Flame Tank needs a Nod Operations Center.
- **Health / armor / speed.** 4,000 with native `GenericVehicleArmor`; speed 90; vision 350.
- **Weapons.** Two `WT:NODFlameTank_EP1Flamer` slots, range 150, clip 10, 0.1 s between shots, 0.7 s reload, ground only, fire while moving. Each shot: **80 BLAST r40**, x1.2 vs structures;
  suppression 200. Burn upgrade `Upgrade_BlackHandSecretShrinePurifyingFlame` ($2500) raises it to 150 BLAST (x1.4 vs structures). DPS 1,000 base, 1,875 best.
- **The native Flame Tank** (`NODFlameTank`, `NODFlameTankFlamer`) deals 75 **GRENADE** per shot (45 + 10 + 10 + 10 ticks) with `DamageScalarDetails` 50% vs vehicles and aircraft; native vehicle armor takes GRENADE at 25%.
- **Derived (vs standard targets, base -> best).** Imported: vehicle 1,000 -> 1,875; structure 1,080 -> 2,362; infantry 500 -> 938. Native: vehicle 216 -> 320; structure 1,731 -> 2,562; infantry 1,298 -> 1,921.
  So the imported flamer does 4.6-5.9x the native flamer's damage to vehicles and 0.4-0.5x to infantry; structures are comparable.
- **Comparators.** Native Flame Tank $1200 / 3,700 / 75; Predator $1200 / 3,400 / 236 -> 379; Raider Tank $1000 / 2,400 / 237 -> 327.
- **Counter web.** Natively a flamer is anti-infantry and anti-structure and feeble against tanks. Imported, it kills a 3,400 HP Predator in about 1.8-3.4 s (1,875-1,000 DPS) at range 150, so it breaks the "armor counters flames" rule for every native vehicle, whose GRENADE 25% never applies to BLAST. Imported walkers (BLAST 25%) are the only vehicles that resist it.
- **Verdict: ROLE CLASH** (high on the numbers; medium on cause, since burn tick and projectile object are only approximated). It is an anti-tank unit that costs $1600.

### 2.4 Scorpion Tank MK.II (`FSC_NODScorpionTank_EP1`)

- **Price / time / gate.** `GO:NODScorpionTank_EP1` $1200, 12 s, vehicle uplink. 3,500 HP, native `GenericVehicleArmor`, speed 60, vision 350.
- **Weapons.** `WT:NODScorpionTank_EP1Laser`: 570 LASER r3 (x0.9 vs infantry, x1.5 vs aircraft), range 325, 1.0 s pre-attack + 1.75 s, hits ground and air, fires while moving: 207 DPS. Purifying Laser (`...MillenniumLasers`, 710): 284.
- **Derived.** HP/$1000 2,917; best DPS/$1000 237; vs aircraft 311 -> 426.
- **Comparators.** Raider Tank `NODRaiderTank` $1000 / 2,400 / 85 / 237 -> 327, ground only, range 275. Predator $1200 / 3,400 / 60 / 236 -> 379. Paladin $1200 / 3,400 / 184 -> 301.
- **Verdict: FINE** (medium). 20% dearer than the Raider Tank for 46% more HP and anti-air, but 29% slower and 13% lower DPS. Lowest DPS in the lane. Slightly low DPS for its price, offset by air coverage.

### 2.5 Stealth Tank MK.II (`FSC_NODStealthTank_EP1`)

- **Price / time / gate.** `GO:NODStealthTank_EP1` $2000, 20 s, vehicle uplink. 3,000 HP, `GenericVehicleArmor`, speed **140**, vision 375. `InvisibilityUpdate` starts active (opacity 30%, breaks while firing or `REALLYDAMAGED`).
- **Weapons.** Two `WT:NODStealthTank_EP1Rocket` slots, clip 4 per 4.25 s, range 300, 250 ROCKET r10 per rocket (x2 vs aircraft), hits ground and air. Tiberium core upgrades:
  `Upgrade_NODTechCenterTibCoreMissiles` ($2500) 300; `Upgrade_NODChemicalPlantBlueTibCore` ($3500) 350; `Upgrade_FSC_NODRedTiberiumCore` ($1500) 375.
  DPS vs vehicle 353 base -> 529 best (rocket armor 75%); vs aircraft 941 -> 1,412.
- **Native Stealth Tank** (`NODStealthTank`): $1600 / 2,000 / speed 120 / 132 -> 237 vs vehicle, 1,053 -> 1,895 vs aircraft.
- **Derived.** vs the native: +25% price, +50% HP, +17% speed, 2.2-2.7x DPS vs vehicles; its AA is lower than the native's (941 vs 1,053 base).
- **Verdict: OVERPOWERED** (medium). Cloaked, faster than the native Stealth Tank it duplicates (140 vs 120; only the Attack Bike, 160, is faster), with 50% more health and about 2.2-2.7x its ground damage; confidence is medium because the native's rocket accounting involves per-target scalars the extractor handles imperfectly.

### 2.6 Montauk (`FSC_NODMontauk`)

- **Price / time / gate.** `GO:NODMontauk` $5500, 55 s, **cap 1**, vehicle uplink. 19,500 HP, speed 38 (`FSC_NODMontaukLocomotor`, turn 6 s). Vision 375.
- **Armor.** `AT:NODMontaukArmor`: cannon 28, rocket 20, grenade 5, gun 5, sniper 1, blast 7, laser 30; rear 150. `..._SPUltimateDefence` (player power): cannon 22, rocket 10, grenade 4, gun 3, blast 4, laser 30.
- **Weapons.** Six ground lasers `WT:NODMontaukSmallLaser_A..F`: 550 LASER (650 with `Upgrade_PurifyingLaser`, $2500), range 350, 0.6 s + 2.3 s, **ground only**, no fire on the move: 1,138 -> 1,345 DPS. One anti-air laser `WT:NODMontaukLaser_AA`: 900 LASER r10 every 1.05 s, **air only**: 857 DPS.
- **Derived.** EHP: cannon 69,643, rocket 97,500, grenade/gun 390,000, blast 278,571, laser 65,000.
- **Comparators at $5000.** Mammoth Walker MK.II 22,000 HP, armor cannon 40 / rocket 30 / grenade 10 / gun 5 / **blast 100 / laser 100**, 25 speed, 1,018 -> 1,288 DPS. Redeemer 13,500 HP, cannon 30 / rocket 22 / grenade 7 / gun 4 / **blast 100 / laser 100**, 40 speed, 419 -> 632 DPS.
  Dark Twilight 11,500 HP, same armor, 35 speed, 250 -> 300 DPS.
- **Counter web.** Native epics are strong against cannon, rocket, grenade and gun but are meant to fall to LASER and BLAST (100%). The Montauk is the only epic that also resists those two (laser 30%, blast 7%): EHP vs laser 65,000 vs Redeemer 13,500 (4.8x); vs blast 278,571 vs 13,500 (20.6x). Its ground DPS matches the Mammoth Walker MK.II's (1,138 -> 1,345 against 1,018 -> 1,288), with 1.27x the MK.II's cannon EHP (1.55x the Redeemer's) and about 1.5x its speed, plus an 857-DPS air laser.
  It resists every counter family.
- **Verdict: OVERPOWERED** (high). The cap of 1 and $5500 do not offset an armor profile with no weak family.

### 2.7 Flame Column (`FSC_NODFlameColumn`)

- **Price / gate.** `GO:NODFlameColumn` $2500, 25 s, built from Construction Yard / Crane; requires Tiberium Liquidation Facility ($3000). Native Incinerator Tower requires the same building (`roster.json imported_defense_requirements`).
- **Health / armor.** 11,500; `AT:GenericAdvancedDefenseStructureArmor`: cannon 50, rocket 25, grenade 50, gun 10, blast 60, laser 60. Native defenses use `GenericBuildingArmor` (cannon 75, rocket 50, grenade 100, gun 25, blast 100, laser 100).
- **Weapon.** `WT:NODFlameColumnLauncher`: artillery fireball, range 675, **minimum range 300**, 0.75 s + 6.0 s: 2,000 BLAST (taper 25) + 300 BLAST (taper 50), radius 60, plus an `AttributeModifierNugget` (burn/slow, not converted). 341 DPS single target. With `Upgrade_FirestormIgnition` ($3500): range 600, radius 80.
- **Derived.** EHP: cannon 23,000, rocket 46,000, gun 115,000, blast 19,167.
- **Comparators.** Ripple Rocket Battery $3500 / 15,000 / range 700, min 250 / 928 -> 1,650 DPS (24 rockets, r8). Golum Cannon $1200 / 7,500 / 228 -> 536. Obelisk $2700 / 10,000 / 700 -> 910.
- **Verdict: FINE** (low). Single-target DPS (136 per $1000) is low, but a 2,300-damage, radius-60 shell is an area weapon and the structure's armor is 1.3-2x tougher than native defenses. Cannot be judged without an area-damage model.

### 2.8 Ignitor (`FSC_NODIgnitor`)

- **Price / gate.** `GO:NODIgnitor` $3500, 35 s, **cap 2**, Tiberium Liquidation Facility. 15,000 HP, `FSC_GenericAdvancedDefenseStructureAntiReflectorArmor`: cannon 25, rocket 15, grenade 50, gun 10, blast 60, laser 35, reflected 50, force 50. Detection range 400.
- **Weapon.** `WT:NODIgnitorCannon`: clip 4 per 4.06 s, range 600, ground **and air**, no minimum range. Each shell: 800 CANNON + 500 BLAST (x0.5 vs infantry), **radius 100**, then burning ticks of 25 / 50 / 75 of each type at +1 / 2 / 3 s; suppression radius 150. 1,577 DPS single target; every target in the blast takes it.
- **Derived.** EHP: cannon 60,000, rocket 100,000, grenade 30,000, gun 150,000, blast 25,000.
- **Comparators.** Ripple Rocket Battery $3500 / 15,000 / range 700 / min 250 / 928 -> 1,650, ground only, **cap 1**, shell radius 8. Imported Flame Column.
- **Counter web.** Ground and air artillery with a blast radius 12x the Ripple's, same price and health, 100 less range and no minimum range.
- **Verdict: OVERPOWERED** (medium). Single-target DPS equals the Ripple's; area, anti-air, and armor go beyond it. The cap of 2 (vs 1) works against that.

### 2.9 Obelisk of Revelation (`FSC_NODObeliskOfRevelation`)

- **Price / gate.** `GO:NODObeliskOfRevelation` $3000, 30 s, Tiberium Liquidation Facility. 12,500 HP, `FSC_GenericAdvancedDefenseStructureArmor` (cannon 50, rocket 25, gun 10, blast 60, laser 60). Vision 450.
- **Weapon.** `WT:NODObeliskOfRevalationLaser` (sic): 3,200 LASER (x0.9 vs aircraft), range 450, 1.0 s + 5.0 s, **ground and air**, applies `FSC_AttributeModifier_NODObeliskOfRevelationSlowdown`, refracts through `...RefractionWarhead` objects: 533 DPS; Purifying Laser 3,500: 583.
- **Native Obelisk** (`NODObelisk`): $2700 / 10,000 HP / range 375 / 3,500 CANNON per 5 s: 700 DPS (4,550 with Purifying Laser: 910), ground only (anti-air variant under a Darkness status), armor cannon 75, laser 100.
- **Derived.** Imported vs native: +11% price, +25% HP, +20% range, -24% DPS (-36% with both purifying upgrades), anti-air, a slow, and EHP vs cannon 25,000 against 13,333 (1.9x).
- **Verdict: FINE** (medium). DPS is lower; the armor tier makes it the sturdier tower. Confidence is medium because refraction and slow are not in the DPS figure.

### 2.10 Trebuchet Battery (`FSC_NODTrebuchetBattery`)

- **Price / gate.** `GO:NODTrebuchetBattery` $1500, 15 s, Tiberium Liquidation Facility. 6,000 HP, `FSC_GenericDefenseStructureArmor` (cannon 75, rocket 50, grenade 100, gun 25, blast 90, laser 75), vision 375, shoots over walls.
- **Weapon.** `WT:NODTrebuchetBatteryMissileWeapon`: clip 3 x 400 ROCKET r10 per 3.2 s, range 375, ground and air: 375 DPS raw (281 vs a standard vehicle). Tiberium core upgrades 450 / 500 / 525 per missile: 492 raw.
- **Comparators.** Native Laser Cannon `NODLaserCannon` $1200 / 5,400 / range 350 / about 133 -> 200 DPS (needs Hand of Nod). Golum Cannon $1200 / 7,500 / 228 -> 536 DPS (needs Barracks). Native Rocket Bunker and Missile Battery are anti-air.
- **Derived.** HP/$1000 4,000 (Golum 6,250, Laser Cannon 4,500); DPS vs vehicle per $1000 best 246 (Golum 446, Laser Cannon 167).
- **Verdict: FINE** (low). Better than the Nod Laser Cannon on DPS, range and anti-air; behind the Golum Cannon on HP and DPS per dollar. It is the dearest of three cheap defenses.

### 2.11 Templar Squad (`FSC_NODTemplarSquad`)

- **Price / gate.** `GO:NODTemplarSquad` $900, 9 s, three `FSC_NODTemplar` (600 HP each, 1,800 total, `FSC_GenericMediumInfantryArmor_NODTiberiumInfusion`: cannon 5, rocket 50, grenade 75, gun 90, blast 80, laser 100). Needs the Nod infantry uplink ($2000). Produced at Hand of Nod, CDM Tower and the Nod Defensive Crawler. Speed 65-70.
- **Weapon.** `WT:NODTemplarLaserWeapon`: ten 30-damage LASER ticks over 1 s (x0.5 vs infantry), range 275, 2.0 s, ground only: 150 DPS per Templar, 450 per squad (vs infantry 225); Purifying Laser (40 per tick) 600 / 300.
- **Comparators.** Native Black Hand squad `NODBlackHandSquad` $800 / 1,800 HP / range 180 / 277 vs infantry, 46 vs vehicle (best 416 / 69). Pummeler squad $1200 / 4,500 HP / 508 -> 632 vs vehicle. Rifle squad $300 / 450 HP.
- **Verdict: FINE** (medium). Same health and price band as the Black Hand with 50% more range, weaker against infantry (laser 50%) but vastly better against vehicles; no air.

### 2.12 Zone Enforcer Squad (`FSC_GDIZoneEnforcerSquad`)

- **Price / gate.** `GO:GDIZoneEnforcerSquad` $900, 9 s, two `FSC_GDIZoneEnforcer` (425 HP each, 850 total, `FSC_GenericHeavyInfantryArmor`: cannon 5, rocket 15, grenade 75, gun 90, blast/laser 90). Needs `Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` ($2000). Produced at Barracks and the GDI Defensive Crawler.
- **Weapons.** `WT:GDIZoneEnforcerMinigun`: 10 GUN + 5 PIERCE (x0.75 vs structures; GUN x1.5 vs aircraft), clip **100**, one frame per shot, 1.5 s reload, range 275, ground and air, fires while moving. `...APIAmmo` (`Upgrade_GDIHEAmmo`): 25 GUN r6 + 10 PIERCE. A grenade launcher `...Grenade` (80 GRENADE r20, range 275, 2.0 s) is the second slot.
- **Derived.** DPS for the squad: 539 -> 1,206 vs infantry; 333 -> 697 vs vehicles (GUN armor 25%, PIERCE unlisted = 100%); 833 -> 1,979 vs aircraft. HP/$1000 944.
- **Comparators.** Grenadier squad `GDIGrenadeSoldierSquad` $900 / 1,300 HP / range 260 / 415 -> 471 vs infantry, 92 vs vehicles. Rifle squad $300 / 450 HP / 117 -> 194 vs infantry. Zone Raider $1500 / 960 HP. Missile squad $400 / 600 HP / 804 -> 1,125 vs vehicles.
- **Counter web.** At the Grenadier's price it has 1.3-2.6x the anti-infantry DPS, 3.6-7.6x the damage to vehicles (PIERCE bypasses the vehicle armor row) and shoots aircraft, against 65% of the Grenadier's health.
- **Verdict: ROLE CLASH** (medium): shreds infantry, damages tanks and aircraft on the move; the HP/$ is the lowest of the GDI infantry and the only brake. Not tested for PIERCE's real armor handling.

### 2.13 Zone Lancer Squad (`FSC_GDIZoneLancerSquad`)

- **Price / gate.** `GO:GDIZoneLancerSquad` $1600, 16 s, two `FSC_GDIZoneLancer` (820 HP each, 1,640 total, `FSC_GenericHeavyInfantryArmor`). Uplink as the Enforcer. A deployed variant exists (`..._GDIZoneLancerDeployed` armor); not analysed.
- **Weapon.** `WT:GDIZoneLancerLaserRefractor`: 825 CANNON r15, range 325, 1.0 s + 1.5 s, ground, structures and air, fires while moving: 330 DPS each, 660 squad.
- **Comparators.** Zone Raider squad $1500 / 960 HP / range 325 / about 208 -> 375 DPS (anti-air mask only on part of the data; not trusted). Missile squad $400 / 600 HP / 804 -> 1,125 vs vehicle.
- **Verdict: FINE** (low). Priced like a tier-2 anti-tank squad with more health than natives; the Missile squad is a much cheaper source of the same damage class, so the Lancer is a premium option.

### 2.14 Retired infantry (one line each)

- `FSC_NODCyborgCommando_EP1`: $2500, cap 1, 2,800 HP, 900 LASER every 0.5 s (1,800 DPS, 2,200 upgraded) at range 400; native Cyborg Commando $2700 / 7,500 HP / 4,199 vs infantry. No producer (retired in `balance-validation-054.json`).
- `FSC_NODReaperSquad`: $1500 squad of two **native `NODReaper`** (6,000 HP each, $2200 each) = 12,000 HP for $1500 against $4,400 natively: payload port error. No producer.
- `FSC_NODEnlightenedSquad`: $1200, three `FSC_NODEnlightened` (750 HP each), 679 -> 1,019 DPS ground only; no producer.
- `FSC_NODHighConfessor`: $2000, 1,250 HP, range 450, 350 -> 550 DPS; no producer.

## Part 3. Cross-cutting findings, port flags and open questions

**3.1 Family asymmetry (see `matrix.md` section 1.1).**
- No native armor lists LASER, BLAST, PIERCE, FORCE or REFLECTED; every imported laser/blast/pierce hit on a native unit is taken at 100%. Imported armors list them (walkers BLAST 25%, LASER 80-90%; Montauk BLAST 7%, LASER 30%; defenses BLAST/LASER 60%).
- Native counters lean on GUN and GRENADE (infantry, flamers) and on LASER/BLAST for the epics (100%). Imported hulls take GUN/GRENADE at 15% against 25% on native tanks, and at 5% on Montauk.
- Defenses: `FSC_GenericAdvancedDefenseStructureArmor` (cannon 50 / rocket 25 / gun 10) gives 1.5-2.5x the EHP of native `GenericBuildingArmor` (75 / 50 / 25) per point of health, before the health differences.

**3.2 Port-error candidates (not balance choices).**
1. Flame Tank MK.II damage is BLAST against 100%-taking native armor; the native flame is GRENADE (25% vs vehicles). Possibly a Resonance armor assumption carried across; the data does not say.
2. `FSC_NODReaperSquad` payload is native `NODReaper`, not an `FSC_` object: price $1500 for $4,400 of units.
3. Centurion: both `StatusBitsUpgrade` RIDER2 and RIDER3 fire on one upgrade, so the 1,800 beam tier is dead data.
4. Zone Enforcer: damage type PIERCE is absent from every native armor (falls to 100%), and `...DummyTurret` carries a 0.1-damage placeholder.
5. Obelisk of Revelation: refraction warhead carried on `NODBlackHandFlamerProjectile` with AttackRange 50,000; verify it is intentional. The weapon file name spells "Revalation".

**3.3 Open questions for the owner.**
1. Should imported weapons keep LASER/BLAST/PIERCE, or be mapped to native families (CANNON, ROCKET, GRENADE, GUN) so native armor identities apply?
2. Flame Tank MK.II: anti-infantry flamer (native role) or all-round?
3. Should the Montauk keep its "no weak family" armor, or take native epic weaknesses (LASER/BLAST 100%)?
4. Is Ignitor's radius 100 intended (Ripple is 8)? Should its cap stay at 2?
5. Defense armor: keep the stronger imported structure armor?
6. Stealth Tank MK.II: intentional 50% more HP than the native?
7. Are the retired units to be deleted from source (they still have art and strings)?
8. Is the Nod vehicle uplink ($2000) meant to be the only gate? The Warmech Facility needs a Tech Assembly Plant, but the Offensive Crawler, Support Crawler and Drop Zone sources of the same units do not; native heavies need the plant.

## Appendix A. Generated tables

### A.1 Prices, health, speed, range and DPS (raw, all weapons at best, before armor)

| Unit | Price | Build s | HP (total) | HP / $1000 | Speed | Range | Raw DPS best, vs inf / veh / str / air | DPS / $1000 (veh) | Armor template |
|---|---|---|---|---|---|---|---|---|---|
| NODCenturion (Centurion) | $2400 | 24 | 8500 | 3542 | 40 | 375 | 976 / 976 / 976 / 976 | 407 | FSC_GenericWalkerArmor_NODCenturion |
| NODEiffel (Eiffel) | $3000 | 30 | 14000 | 4667 | 65 | 375 | 1658 / 1602 / 1471 / 336 | 534 | FSC_GenericWalkerArmor_Superheavy |
| NODFlameTank_EP1 (Flame Tank MK.II) | $1600 | 16 | 4000 | 2500 | 90 | 150 | 1875 / 1875 / 2625 / 0 | 1172 | GenericVehicleArmor |
| NODScorpionTank_EP1 (Scorpion Tank MK.II) | $1200 | 12 | 3500 | 2917 | 60 | 325 | 256 / 284 / 284 / 426 | 237 | GenericVehicleArmor |
| NODStealthTank_EP1 (Stealth Tank MK.II) | $2000 | 20 | 3000 | 1500 | 140 | 300 | 706 / 706 / 706 / 1412 | 353 | GenericVehicleArmor |
| NODMontauk (Montauk) | $5500 | 55 | 19500 | 3545 | 38 | 350 | 1345 / 1345 / 1345 / 857 | 245 | FSC_NODMontaukArmor |
| NODFlameColumn (Flame Column) | $2500 | 25 | 11500 | 4600 | - | 675 | 341 / 341 / 341 / 300 | 136 | FSC_GenericAdvancedDefenseStructureArmor |
| NODIgnitor (Ignitor) | $3500 | 35 | 15000 | 4286 | - | 600 | 1331 / 1577 / 1577 / 1577 | 451 | FSC_GenericAdvancedDefenseStructureAntiReflectorArmor |
| NODObeliskOfRevelation (Obelisk Of Revelation) | $3000 | 30 | 12500 | 4167 | - | 450 | 583 / 583 / 583 / 525 | 194 | FSC_GenericAdvancedDefenseStructureArmor |
| NODTrebuchetBattery (Trebuchet Battery) | $1500 | 15 | 6000 | 4000 | - | 375 | 492 / 492 / 492 / 492 | 328 | FSC_GenericDefenseStructureArmor |
| NODTemplarSquad (Templar) | $900 | 9 | 1800 | 2000 | 65 | 275 | 300 / 600 / 600 / 0 | 667 | FSC_GenericMediumInfantryArmor_NODTiberiumInfusion |
| GDIZoneEnforcerSquad (Zone Enforcer) | $900 | 9 | 850 | 944 | 55 | 275 | 1538 / 1538 / 1434 / 1979 | 1709 | FSC_GenericHeavyInfantryArmor |
| GDIZoneLancerSquad (Zone Lancer) | $1600 | 16 | 1640 | 1025 | 55 | 325 | 660 / 660 / 660 / 660 | 412 | FSC_GenericHeavyInfantryArmor |

Retired infantry:

| Unit | Price | Build s | HP (total) | HP / $1000 | Speed | Range | Raw DPS best, vs inf / veh / str / air | DPS / $1000 (veh) | Armor template |
|---|---|---|---|---|---|---|---|---|---|
| NODCyborgCommando_EP1 (Cyborg Commando GR7) | $2500 | 25 | 2800 | 1120 | 90 | 400 | 2200 / 2200 / 2200 / 2200 | 880 | FSC_NODCyborgCommandoArmor |
| NODReaperSquad (Cyborg Reaper) | $1500 | 15 | 12000 | 8000 | 45 | 350 | 73 / 145 / 145 / 941 | 97 | NODHeavyCyborgArmor |
| NODEnlightenedSquad (Enlightened) | $1200 | 12 | 2250 | 1875 | 40 | 300 | 1019 / 1019 / 1019 / 0 | 849 | NODHeavyCyborgArmor |
| NODHighConfessor (High Confessor) | $2000 | 20 | 1250 | 625 | 45 | 450 | 550 / 550 / 550 / 0 | 275 | FSC_NODHighConfessorArmor |

Native comparators:

| Unit | Price | Build s | HP (total) | HP / $1000 | Speed | Range | Raw DPS best, vs inf / veh / str / air | DPS / $1000 (veh) | Armor template |
|---|---|---|---|---|---|---|---|---|---|
| NODFlameTank (NODFlameTank) | $1200 | 12 | 3700 | 3083 | 75 | 150 | 2562 / 1281 / 2562 / 0 | 1067 | GenericVehicleArmor |
| NODRaiderTank (NODScorpionTank) | $1000 | 10 | 2400 | 2400 | 85 | 275 | 164 / 327 / 327 / 0 | 327 | GenericVehicleArmor |
| NODStealthTank (NODStealthTank) | $1600 | 16 | 2000 | 1250 | 120 | 350 | 111 / 316 / 111 / 1895 | 197 | GenericVehicleArmor |
| NODAvatar (Purifier Warmech) | $2500 | 25 | 10800 | 4320 | 50 | 150/375 | 2659 / 2723 / 3588 / 0 | 1089 | GenericVehicleArmor |
| NODRedeemer (Redeemer Warmech) | $5000 | 50 | 13500 | 2700 | 40 | 150/350/375 | 1892 / 1375 / 1959 / 656 | 275 | NODEpicVehicleUnitArmor |
| NODDarkTwilight (Dark Twilight) | $5000 | 50 | 11500 | 2300 | 35 | 525 | 600 / 300 / 300 / 0 | 60 | NODEpicVehicleUnitArmor |
| GDIMammoth (GDIMammothTank) | $2700 | 27 | 11500 | 4259 | 45 | 300 | 850 / 951 / 841 / 201 | 352 | GenericVehicleArmor |
| GDIMammothMK2 (Mammoth Walker MK.II) | $5000 | 50 | 22000 | 4400 | 25 | 375 | 1572 / 1524 / 1322 / 1278 | 305 | GDIEpicVehicleUnitArmor |
| GDIColossus (Colossus Walker) | $2000 | 20 | 9500 | 4750 | 40 | 350 | 538 / 513 / 475 / 900 | 256 | GenericVehicleArmor |
| GDIJuggernaught (Behemoth Walker) | $2500 | 25 | 5000 | 2000 | 40 | 260/300/350/600 | 2129 / 4269 / 3528 / 1500 | 1708 | GenericVehicleArmor |
| GDIPaladinTank (Paladin Tank) | $1200 | 12 | 3400 | 2833 | 60 | 300 | 366 / 346 / 321 / 0 | 288 | GenericVehicleArmor |
| GDIPredator (GDIPredatorTank) | $1200 | 12 | 3400 | 2833 | 60 | 300 | 317 / 411 / 293 / 0 | 342 | GenericVehicleArmor |
| NODObelisk (NODObelisk) | $2700 | 27 | 10000 | 3704 | - | 375 | 910 / 910 / 910 / 910 | 337 | NODObeliskArmor |
| NODLaserCannon (NODLaserCannon) | $1200 | 12 | 5400 | 4500 | - | 350 | 100 / 200 / 133 / 0 | 167 | GenericBuildingArmor |
| NODRocketBunker (NODRocketBunker) | $1000 | 10 | 7500 | 7500 | - | 450 | 0 / 0 / 0 / 1000 | 0 | GenericBuildingArmor |
| GDIMissileBattery (Missile Battery) | $1000 | 10 | 7500 | 7500 | - | 450 | 0 / 0 / 0 / 571 | 0 | GenericBuildingArmor |
| GDIRippleRocketBattery (Ripple Rocket Battery) | $3500 | 35 | 15000 | 4286 | - | 700 | 1650 / 1650 / 756 / 0 | 472 | GenericBuildingArmor |
| GDIGolumCannon (GDIGolumCannon) | $1200 | 12 | 7500 | 6250 | - | 350 | 536 / 536 / 455 / 0 | 446 | GenericBuildingArmor |
| NODBlackHandSquad (Black Hand Squad) | $800 | 8 | 1800 | 2250 | 50 | 180 | 555 / 277 / 555 / 0 | 347 | GenericArmoredSoldierArmor |
| NODPummelerSquad (Cyborg Pummelers) | $1200 | 12 | 4500 | 3750 | 45 | 300 | 316 / 632 / 632 / 0 | 527 | NODCyborgInfantryArmor |
| NODCyborgInfantrySquad (Cyborg Gunners) | $700 | 7 | 3900 | 5571 | 45 | 275 | 386 / 193 / 193 / 386 | 276 | NODCyborgInfantryArmor |
| NODTiberiumTrooperSquad (Tiberium Troopers) | $1000 | 10 | 1500 | 1500 | 50 | 350 | 462 / 334 / 462 / 0 | 334 | GenericArmoredSoldierArmor_TiberiumInfused |
| GDIZoneTrooperSquad (Zone Troopers) | $1300 | 13 | 960 | 738 | 55 | 300 | 1200 / 2400 / 2040 / 0 | 1846 | GenericHeavyTrooperArmor_TiberiumInfused |
| GDIZoneRaiderSquad (Zone Raiders) | $1500 | 15 | 960 | 640 | 55 | 325 | 0 / 0 / 0 / 375 | 0 | GenericHeavyTrooperArmor_TiberiumInfused |
| GDIGrenadeSoldierSquad (GDIGrenadierSquad) | $900 | 9 | 1300 | 1444 | 48 | 260 | 628 / 369 / 1083 / 0 | 410 | GenericArmoredSoldierArmor |
| GDIRifleSoldierSquad (GDIRiflemanSquad) | $300 | 3 | 450 | 1500 | 60 | 260 | 216 / 108 / 108 / 0 | 360 | GenericInfantryArmor |
| GDIMissileSoldierSquad (GDIMissileSquad) | $400 | 4 | 600 | 1500 | 55 | 350 | 375 / 1500 / 750 / 1500 | 3750 | GenericInfantryArmor |

### A.2 Effective health by damage family (HP / armor percentage; percentage in brackets)

| Unit | HP | Cannon | Rocket | Grenade | Gun | Sniper | Blast | Laser |
|---|---|---|---|---|---|---|---|---|
| NODCenturion (Centurion) | 8500 | 9,444 (90%) | 13,077 (65%) | 56,667 (15%) | 56,667 (15%) | 850,000 (1%) | 34,000 (25%) | 9,444 (90%) |
| NODEiffel (Eiffel) | 14000 | 17,500 (80%) | 21,538 (65%) | 93,333 (15%) | 93,333 (15%) | 1,400,000 (1%) | 56,000 (25%) | 17,500 (80%) |
| NODFlameTank_EP1 (Flame Tank MK.II) | 4000 | 4,000 (100%) | 5,333 (75%) | 16,000 (25%) | 16,000 (25%) | 400,000 (1%) | 4,000 (100%) | 4,000 (100%) |
| NODScorpionTank_EP1 (Scorpion Tank MK.II) | 3500 | 3,500 (100%) | 4,667 (75%) | 14,000 (25%) | 14,000 (25%) | 350,000 (1%) | 3,500 (100%) | 3,500 (100%) |
| NODStealthTank_EP1 (Stealth Tank MK.II) | 3000 | 3,000 (100%) | 4,000 (75%) | 12,000 (25%) | 12,000 (25%) | 300,000 (1%) | 3,000 (100%) | 3,000 (100%) |
| NODMontauk (Montauk) | 19500 | 69,643 (28%) | 97,500 (20%) | 390,000 (5%) | 390,000 (5%) | 1,950,000 (1%) | 278,571 (7%) | 65,000 (30%) |
| NODFlameColumn (Flame Column) | 11500 | 23,000 (50%) | 46,000 (25%) | 23,000 (50%) | 115,000 (10%) | 1,150,000 (1%) | 19,167 (60%) | 19,167 (60%) |
| NODIgnitor (Ignitor) | 15000 | 60,000 (25%) | 100,000 (15%) | 30,000 (50%) | 150,000 (10%) | 1,500,000 (1%) | 25,000 (60%) | 42,857 (35%) |
| NODObeliskOfRevelation (Obelisk Of Revelation) | 12500 | 25,000 (50%) | 50,000 (25%) | 25,000 (50%) | 125,000 (10%) | 1,250,000 (1%) | 20,833 (60%) | 20,833 (60%) |
| NODTrebuchetBattery (Trebuchet Battery) | 6000 | 8,000 (75%) | 12,000 (50%) | 6,000 (100%) | 24,000 (25%) | 600,000 (1%) | 6,667 (90%) | 8,000 (75%) |
| NODTemplarSquad (Templar) | 1800 | 36,000 (5%) | 3,600 (50%) | 2,400 (75%) | 2,000 (90%) | 2,000 (90%) | 2,250 (80%) | 1,800 (100%) |
| GDIZoneEnforcerSquad (Zone Enforcer) | 850 | 17,000 (5%) | 5,667 (15%) | 1,133 (75%) | 944 (90%) | 1,000 (85%) | 944 (90%) | 944 (90%) |
| GDIZoneLancerSquad (Zone Lancer) | 1640 | 32,800 (5%) | 10,933 (15%) | 2,187 (75%) | 1,822 (90%) | 1,929 (85%) | 1,822 (90%) | 1,822 (90%) |

Native comparators:

| Unit | HP | Cannon | Rocket | Grenade | Gun | Sniper | Blast | Laser |
|---|---|---|---|---|---|---|---|---|
| NODFlameTank (NODFlameTank) | 3700 | 3,700 (100%) | 4,933 (75%) | 14,800 (25%) | 14,800 (25%) | 370,000 (1%) | 3,700 (100%) | 3,700 (100%) |
| NODRaiderTank (NODScorpionTank) | 2400 | 2,400 (100%) | 3,200 (75%) | 9,600 (25%) | 9,600 (25%) | 240,000 (1%) | 2,400 (100%) | 2,400 (100%) |
| NODStealthTank (NODStealthTank) | 2000 | 2,000 (100%) | 2,667 (75%) | 8,000 (25%) | 8,000 (25%) | 200,000 (1%) | 2,000 (100%) | 2,000 (100%) |
| NODAvatar (Purifier Warmech) | 10800 | 10,800 (100%) | 14,400 (75%) | 43,200 (25%) | 43,200 (25%) | 1,080,000 (1%) | 10,800 (100%) | 10,800 (100%) |
| NODRedeemer (Redeemer Warmech) | 13500 | 45,000 (30%) | 61,364 (22%) | 192,857 (7%) | 337,500 (4%) | 1,350,000 (1%) | 13,500 (100%) | 13,500 (100%) |
| NODDarkTwilight (Dark Twilight) | 11500 | 38,333 (30%) | 52,273 (22%) | 164,286 (7%) | 287,500 (4%) | 1,150,000 (1%) | 11,500 (100%) | 11,500 (100%) |
| GDIMammoth (GDIMammothTank) | 11500 | 11,500 (100%) | 15,333 (75%) | 46,000 (25%) | 46,000 (25%) | 1,150,000 (1%) | 11,500 (100%) | 11,500 (100%) |
| GDIMammothMK2 (Mammoth Walker MK.II) | 22000 | 55,000 (40%) | 73,333 (30%) | 220,000 (10%) | 440,000 (5%) | 2,200,000 (1%) | 22,000 (100%) | 22,000 (100%) |
| GDIColossus (Colossus Walker) | 9500 | 9,500 (100%) | 12,667 (75%) | 38,000 (25%) | 38,000 (25%) | 950,000 (1%) | 9,500 (100%) | 9,500 (100%) |
| GDIJuggernaught (Behemoth Walker) | 5000 | 5,000 (100%) | 6,667 (75%) | 20,000 (25%) | 20,000 (25%) | 500,000 (1%) | 5,000 (100%) | 5,000 (100%) |
| GDIPaladinTank (Paladin Tank) | 3400 | 3,400 (100%) | 4,533 (75%) | 13,600 (25%) | 13,600 (25%) | 340,000 (1%) | 3,400 (100%) | 3,400 (100%) |
| GDIPredator (GDIPredatorTank) | 3400 | 3,400 (100%) | 4,533 (75%) | 13,600 (25%) | 13,600 (25%) | 340,000 (1%) | 3,400 (100%) | 3,400 (100%) |
| NODObelisk (NODObelisk) | 10000 | 13,333 (75%) | 20,000 (50%) | 10,000 (100%) | 40,000 (25%) | 1,000,000 (1%) | 10,000 (100%) | 10,000 (100%) |
| NODLaserCannon (NODLaserCannon) | 5400 | 7,200 (75%) | 10,800 (50%) | 5,400 (100%) | 21,600 (25%) | 540,000 (1%) | 5,400 (100%) | 5,400 (100%) |
| NODRocketBunker (NODRocketBunker) | 7500 | 10,000 (75%) | 15,000 (50%) | 7,500 (100%) | 30,000 (25%) | 750,000 (1%) | 7,500 (100%) | 7,500 (100%) |
| GDIMissileBattery (Missile Battery) | 7500 | 10,000 (75%) | 15,000 (50%) | 7,500 (100%) | 30,000 (25%) | 750,000 (1%) | 7,500 (100%) | 7,500 (100%) |
| GDIRippleRocketBattery (Ripple Rocket Battery) | 15000 | 20,000 (75%) | 30,000 (50%) | 15,000 (100%) | 60,000 (25%) | 1,500,000 (1%) | 15,000 (100%) | 15,000 (100%) |
| GDIGolumCannon (GDIGolumCannon) | 7500 | 10,000 (75%) | 15,000 (50%) | 7,500 (100%) | 30,000 (25%) | 750,000 (1%) | 7,500 (100%) | 7,500 (100%) |
| NODBlackHandSquad (Black Hand Squad) | 1800 | 18,000 (10%) | 12,000 (15%) | 2,400 (75%) | 2,000 (90%) | 2,000 (90%) | 3,600 (50%) | 3,600 (50%) |
| NODPummelerSquad (Cyborg Pummelers) | 4500 | 7,500 (60%) | 5,625 (80%) | 2,250 (200%) | 2,250 (200%) | 2,250 (200%) | 4,500 (100%) | 4,500 (100%) |
| NODCyborgInfantrySquad (Cyborg Gunners) | 3900 | 6,500 (60%) | 4,875 (80%) | 1,950 (200%) | 1,950 (200%) | 1,950 (200%) | 3,900 (100%) | 3,900 (100%) |
| NODTiberiumTrooperSquad (Tiberium Troopers) | 1500 | 15,000 (10%) | 10,000 (15%) | 2,000 (75%) | 1,667 (90%) | 1,667 (90%) | 3,000 (50%) | 3,000 (50%) |
| GDIZoneTrooperSquad (Zone Troopers) | 960 | 19,200 (5%) | 9,600 (10%) | 1,280 (75%) | 960 (100%) | 1,280 (75%) | 960 (100%) | 960 (100%) |
| GDIZoneRaiderSquad (Zone Raiders) | 960 | 19,200 (5%) | 9,600 (10%) | 1,280 (75%) | 960 (100%) | 1,280 (75%) | 960 (100%) | 960 (100%) |
| GDIGrenadeSoldierSquad (GDIGrenadierSquad) | 1300 | 13,000 (10%) | 8,667 (15%) | 1,733 (75%) | 1,444 (90%) | 1,444 (90%) | 2,600 (50%) | 2,600 (50%) |
| GDIRifleSoldierSquad (GDIRiflemanSquad) | 450 | 3,000 (15%) | 2,250 (20%) | 600 (75%) | 450 (100%) | 450 (100%) | 450 (100%) | 450 (100%) |
| GDIMissileSoldierSquad (GDIMissileSquad) | 600 | 4,000 (15%) | 3,000 (20%) | 800 (75%) | 600 (100%) | 600 (100%) | 600 (100%) | 600 (100%) |

Retired infantry:

| Unit | HP | Cannon | Rocket | Grenade | Gun | Sniper | Blast | Laser |
|---|---|---|---|---|---|---|---|---|
| NODCyborgCommando_EP1 (Cyborg Commando GR7) | 2800 | 14,000 (20%) | 18,667 (15%) | 7,000 (40%) | 7,000 (40%) | 7,000 (40%) | 5,600 (50%) | 5,600 (50%) |
| NODReaperSquad (Cyborg Reaper) | 12000 | 20,000 (60%) | 15,000 (80%) | 8,000 (150%) | 8,000 (150%) | 8,000 (150%) | 12,000 (100%) | 12,000 (100%) |
| NODEnlightenedSquad (Enlightened) | 2250 | 3,750 (60%) | 2,813 (80%) | 1,500 (150%) | 1,500 (150%) | 1,500 (150%) | 2,250 (100%) | 2,250 (100%) |
| NODHighConfessor (High Confessor) | 1250 | 25,000 (5%) | 12,500 (10%) | 3,125 (40%) | 2,500 (50%) | 1,250 (100%) | 2,500 (50%) | 2,500 (50%) |

### A.3 DPS by target class, after scalars and reference armor (infantry / vehicle / structure / air)

| Unit | base: inf / veh / str / air | best: inf / veh / str / air | raw best: inf / veh / str / air |
|---|---|---|---|
| NODCenturion (Centurion) | 74 / 608 / 460 / 608 | 98 / 976 / 732 / 976 | 976 / 976 / 976 / 976 |
| NODEiffel (Eiffel) | 246 / 1247 / 877 / 246 | 306 / 1602 / 1121 / 336 | 1658 / 1602 / 1471 / 336 |
| NODFlameTank_EP1 (Flame Tank MK.II) | 500 / 1000 / 1080 / 0 | 938 / 1875 / 2362 / 0 | 1875 / 1875 / 2625 / 0 |
| NODScorpionTank_EP1 (Scorpion Tank MK.II) | 93 / 207 / 155 / 311 | 128 / 284 / 213 / 426 | 256 / 284 / 284 / 426 |
| NODStealthTank_EP1 (Stealth Tank MK.II) | 71 / 353 / 235 / 941 | 106 / 529 / 353 / 1412 | 706 / 706 / 706 / 1412 |
| NODMontauk (Montauk) | 569 / 1138 / 853 / 857 | 672 / 1345 / 1009 / 857 | 1345 / 1345 / 1345 / 857 |
| NODFlameColumn (Flame Column) | 170 / 341 / 307 / 300 | 170 / 341 / 307 / 300 | 341 / 341 / 341 / 300 |
| NODIgnitor (Ignitor) | 291 / 1577 / 1279 / 1577 | 291 / 1577 / 1279 / 1577 | 1331 / 1577 / 1577 / 1577 |
| NODObeliskOfRevelation (Obelisk Of Revelation) | 267 / 533 / 400 / 480 | 292 / 583 / 438 / 525 | 583 / 583 / 583 / 525 |
| NODTrebuchetBattery (Trebuchet Battery) | 56 / 281 / 188 / 375 | 74 / 369 / 246 / 492 | 492 / 492 / 492 / 492 |
| NODTemplarSquad (Templar) | 112 / 450 / 338 / 0 | 150 / 600 / 450 / 0 | 300 / 600 / 600 / 0 |
| GDIZoneEnforcerSquad (Zone Enforcer) | 539 / 333 / 340 / 833 | 1206 / 697 / 653 / 1979 | 1538 / 1538 / 1434 / 1979 |
| GDIZoneLancerSquad (Zone Lancer) | 66 / 660 / 495 / 660 | 66 / 660 / 495 / 660 | 660 / 660 / 660 / 660 |

Native comparators:

| Unit | base: inf / veh / str / air | best: inf / veh / str / air | raw best: inf / veh / str / air |
|---|---|---|---|
| NODFlameTank (NODFlameTank) | 1298 / 216 / 1731 / 0 | 1921 / 320 / 2562 / 0 | 2562 / 1281 / 2562 / 0 |
| NODRaiderTank (NODScorpionTank) | 12 / 237 / 178 / 0 | 16 / 327 / 246 / 0 | 164 / 327 / 327 / 0 |
| NODStealthTank (NODStealthTank) | 9 / 132 / 31 / 1053 | 17 / 237 / 55 / 1895 | 111 / 316 / 111 / 1895 |
| NODAvatar (Purifier Warmech) | 893 / 700 / 1571 / 0 | 1391 / 2074 / 3124 / 0 | 2659 / 2723 / 3588 / 0 |
| NODRedeemer (Redeemer Warmech) | 879 / 419 / 1269 / 365 | 1319 / 632 / 1879 / 656 | 1892 / 1375 / 1959 / 656 |
| NODDarkTwilight (Dark Twilight) | 50 / 250 / 188 / 0 | 60 / 300 / 225 / 0 | 600 / 300 / 300 / 0 |
| GDIMammoth (GDIMammothTank) | 32 / 533 / 353 / 150 | 90 / 900 / 606 / 201 | 850 / 951 / 841 / 201 |
| GDIMammothMK2 (Mammoth Walker MK.II) | 601 / 1018 / 677 / 840 | 887 / 1288 / 852 / 1278 | 1572 / 1524 / 1322 / 1278 |
| GDIColossus (Colossus Walker) | 70 / 214 / 164 / 600 | 134 / 456 / 319 / 900 | 538 / 513 / 475 / 900 |
| GDIJuggernaught (Behemoth Walker) | 576 / 3296 / 2536 / 1071 | 592 / 3617 / 2643 / 1500 | 2129 / 4269 / 3528 / 1500 |
| GDIPaladinTank (Paladin Tank) | 57 / 184 / 140 / 0 | 101 / 301 / 211 / 0 | 366 / 346 / 321 / 0 |
| GDIPredator (GDIPredatorTank) | 12 / 236 / 141 / 0 | 33 / 379 / 212 / 0 | 317 / 411 / 293 / 0 |
| NODObelisk (NODObelisk) | 70 / 700 / 525 / 0 | 91 / 910 / 683 / 910 | 910 / 910 / 910 / 910 |
| NODLaserCannon (NODLaserCannon) | 0 / 0 / 0 / 0 | 10 / 200 / 100 / 0 | 100 / 200 / 133 / 0 |
| NODRocketBunker (NODRocketBunker) | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 1000 | 0 / 0 / 0 / 1000 |
| GDIMissileBattery (Missile Battery) | 0 / 0 / 0 / 429 | 0 / 0 / 0 / 571 | 0 / 0 / 0 / 571 |
| GDIRippleRocketBattery (Ripple Rocket Battery) | 93 / 928 / 309 / 0 | 165 / 1650 / 378 / 0 | 1650 / 1650 / 756 / 0 |
| GDIGolumCannon (GDIGolumCannon) | 11 / 228 / 171 / 0 | 54 / 536 / 341 / 0 | 536 / 536 / 455 / 0 |
| NODBlackHandSquad (Black Hand Squad) | 277 / 46 / 370 / 0 | 416 / 69 / 555 / 0 | 555 / 277 / 555 / 0 |
| NODPummelerSquad (Cyborg Pummelers) | 25 / 508 / 381 / 0 | 32 / 632 / 474 / 0 | 316 / 632 / 632 / 0 |
| NODCyborgInfantrySquad (Cyborg Gunners) | 236 / 33 / 33 / 262 | 347 / 48 / 48 / 386 | 386 / 193 / 193 / 386 |
| NODTiberiumTrooperSquad (Tiberium Troopers) | 218 / 90 / 308 / 0 | 321 / 161 / 462 / 0 | 462 / 334 / 462 / 0 |
| GDIZoneTrooperSquad (Zone Troopers) | 120 / 2400 / 1530 / 0 | 120 / 2400 / 1530 / 0 | 1200 / 2400 / 2040 / 0 |
| GDIZoneRaiderSquad (Zone Raiders) | 0 / 0 / 0 / 208 | 0 / 0 / 0 / 375 | 0 / 0 / 0 / 375 |
| GDIGrenadeSoldierSquad (GDIGrenadierSquad) | 415 / 92 / 738 / 0 | 471 / 92 / 1083 / 0 | 628 / 369 / 1083 / 0 |
| GDIRifleSoldierSquad (GDIRiflemanSquad) | 117 / 16 / 16 / 0 | 194 / 27 / 27 / 0 | 216 / 108 / 108 / 0 |
| GDIMissileSoldierSquad (GDIMissileSquad) | 40 / 804 / 268 / 1071 | 56 / 1125 / 375 / 1500 | 375 / 1500 / 750 / 1500 |

Retired infantry:

| Unit | base: inf / veh / str / air | best: inf / veh / str / air | raw best: inf / veh / str / air |
|---|---|---|---|
| NODCyborgCommando_EP1 (Cyborg Commando GR7) | 900 / 1800 / 1350 / 1800 | 1100 / 2200 / 1650 / 2200 | 2200 / 2200 / 2200 / 2200 |
| NODReaperSquad (Cyborg Reaper) | 7 / 145 / 109 / 941 | 7 / 145 / 109 / 941 | 73 / 145 / 145 / 941 |
| NODEnlightenedSquad (Enlightened) | 68 / 679 / 509 / 0 | 102 / 1019 / 764 / 0 | 1019 / 1019 / 1019 / 0 |
| NODHighConfessor (High Confessor) | 175 / 350 / 315 / 0 | 275 / 550 / 495 / 0 | 550 / 550 / 550 / 0 |

## Part 4. Suggestions (not decisions)

Nothing in this part is applied. Each is a direction with a target number for the owner to accept, change or reject.

1. **Flame Tank MK.II** (price-neutral): move the flamer back to native GRENADE (or add a 50% vehicle `DamageScalarDetails`), so
   vehicle DPS lands near 320-450 instead of 1,875; keep infantry/structure ~1,300-1,900 DPS. Optionally cut price to $1400.
2. **Eiffel:** target DPS vs vehicle about 700-900 (blaster reload 2.5 -> 4.0 s, or plasma 650 -> 450) and/or price $3500; keep HP 14,000.
3. **Montauk:** target EHP vs laser 20,000-25,000 and vs blast 20,000-30,000 (laser 90-100%, blast 80-100%); keep cannon/rocket resists; AA laser 900 -> 500.
4. **Stealth Tank MK.II:** HP 3,000 -> 2,200-2,400 and rocket damage -25%, or price $2200; keep speed 140.
5. **Ignitor:** blast radius 100 -> 40; keep cap 2; or split single-target DPS to about 900-1,000.
6. **Zone Enforcer:** minigun PIERCE removed or mapped to GUN; squad DPS vs vehicles <= 250 base (GUN x25% on vehicles); raise HP per Enforcer 425 -> 520 to keep the role.
7. **Defense armor (Flame Column, Ignitor, Obelisk of Revelation):** move toward native `GenericBuildingArmor` (cannon 65-75, rocket 40-50, gun 20-25) or reduce HP 10-15% to hold EHP near native.
8. **Obelisk of Revelation:** DPS 533 -> about 650 (damage 3,200 -> 3,900) if the owner wants parity with the native Obelisk; otherwise leave.
9. **Trebuchet Battery:** price $1500 -> $1200 or HP 6,000 -> 7,500, to match the Golum Cannon line.
10. **Scorpion Tank MK.II:** laser 570 -> 640 (about 230 base DPS), or speed 60 -> 75; Centurion, Flame Column, Templar and Zone Lancer: leave pending the owner's decision on question 3.1.
11. **Port fixes (independent of balance):** Reaper payload; Centurion RIDER3 tier; Obelisk refraction carrier.
