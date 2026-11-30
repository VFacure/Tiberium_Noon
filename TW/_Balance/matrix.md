# Firestorm armor x damage matrix and scalar conventions

Reference for the balance lanes. Survey only: facts read from the data, no
proposals. Written by the reviewer for earlier work.

**Sources.** Native Firestorm: `Firestorm Unpacked\source\streams\StableGameplay\{ArmorTemplate,WeaponTemplate,GameObject}`
(1.11.12 stable) overlaid by the 1.12 declarations in `_Build\inputs\firestorm-112-source.pkl`
(4,223 declarations; 34 armor templates, identical set to 1.11.12 ids). Imported (`FSC_`):
`_Build\source\assets\ArmorTemplate_*.xml`, `WeaponTemplate_*.xml`, `GameObject_*.xml`.
Extraction scripts are not shipped; every number below is a literal attribute value unless marked *derived*.

## 1. How armor works here

- An `ArmorTemplate` has `Default=` (damage types it does not list) plus one `Armor Damage= Percent=` row per
  damage type. Health taken = damage x armor percent x the template's `DamageScalar`.
- `SideDamageScalar` / `RearDamageScalar` are extra multipliers for side/rear hits (vehicles 110%/150%).
- A damage nugget's `DamageType` is looked up in the *victim's* armor. **A type the armor does not list falls
  through to `Default` (100% in every Firestorm armor).**

### 1.1 Damage types actually used
| Family | Native Firestorm weapons (nuggets) | Imported `FSC_` weapons (nuggets) |
|---|---|---|
| CANNON | 317 (median dmg 200) | 56 |
| ROCKET | 102 (median 300) | 75 |
| GRENADE | 282 (median 20 per tick; bombs/flames dominate count) | 2 |
| GUN | 119 (median 22) | 29 |
| SNIPER | 24 | 2 |
| TIBERIUM / MINE / FLAME / HEALING / UNRESISTABLE | 5 / 7 / 4 / 39 / 14 | 0 / 1 / 2 / 0 / 0 |
| **LASER** | **0** | **110** |
| **BLAST** | **0** | **41** |
| REFLECTED, FORCE, PIERCE | 0 | 12, 2, 4 |

**Key fact 1.** LASER, BLAST, REFLECTED, FORCE and PIERCE exist only in imported content. No native Firestorm
armor template lists LASER or BLAST, so every imported laser or blast hit on a native unit is taken at the
armor's `Default` = **100%**, whatever the unit is. Native units' own cannon/rocket/gun hits are reduced by the
rows below. Conversely, the imported armor templates (`FSC_*`) all list BLAST and LASER explicitly.

### 1.2 Native armor templates (percent of damage taken)

| Armor template | CANNON | ROCKET | GRENADE | GUN | SNIPER | side/rear | Used by (examples) |
|---|---|---|---|---|---|---|---|
| GenericAircraftArmor | 100 | 100 | 100 | 100 | 1 | 100/100 | Orca, Hammerhead, Venom, Mantis, Banshee, Vertigo, FireHawk, Scourge, Stormrider |
| GDIAircraftCeramicArmor (upgrade) | 85 | 85 | 85 | 85 | 1 | 100/100 | GDI aircraft with the armor upgrade |
| EpicAircraftUnitArmor | 50 | 50 | 50 | 50 | 1 | 100/100 | Kodiak, Leviathan, Conqueror |
| GenericLightVehicleArmor | 100 | 75 | 50 | 50 | 1 | 110/150 | light vehicles |
| GenericVehicleArmor | 100 | 75 | 25 | 25 | 1 | 110/150 | most tanks |
| GenericHoverVehicleArmor | 150 | 100 | 50 | 25 | 1 | 110/150 | Falcon, hover vehicles |
| GenericHarvesterArmor | 90 | 90 | 25 | 25 | 1 | 100/100 | harvesters |
| GDIEpicVehicleUnitArmor | 40 | 30 | 10 | 5 | 1 | 110/150 | Mammoth Mk2 class |
| NODEpicVehicleUnitArmor | 30 | 22 | 7 | 4 | 1 | 110/150 | Nod epic |
| AlienEpicVehicleUnitArmor | 33 | 25 | 12 | 8 | 1 | 110/150 | Scrin epic |
| GenericBuildingArmor | 75 | 50 | 100 | 25 | 1 | 100/100 | most structures |
| GenericMediumBuildingArmor | 100 | 25 | 100 | 25 | 1 | 100/100 | |
| GenericInfantryArmor | 15 | 20 | 75 | 100 | 100 | 100/100 | rifle infantry |
| GenericLightInfantryArmor | 20 | 25 | 75 | 100 | 100 | 100/100 | |
| GenericArmoredSoldierArmor | 10 | 15 | 75 | 90 | 90 | Default 50% | armored soldiers |
| GenericHeavyTrooperArmor | 5 | 10 | 75 | 100 | 75 | 100/100 | heavy troopers |
| NODCyborgInfantryArmor / NODHeavyCyborgArmor | 60 | 80 | 200 / 150 | 200 / 150 | 200 / 150 | 100/100 | cyborgs |
| AlienBuzzer / Hunter / Ravager | 20 / 15 / 15 | 25 / 20 / 15 | 75 / 75 / 100 | 100 / 75 / 50 | 50 / 80 / 90 | 100/100 | Scrin walkers |
| GDICommandoArmor | 5 | 10 | 40 | 50 | 75 | 100/100 | |
| GenericExpansionUnitArmor | 100 | 100 | 75 | 75 | 1 | 100/100 | |
| GenericMCVArmor | 100 | 75 | 25 | 25 | 1 | 100/100 | MCV |
| NODObeliskArmor | 75 | 50 | 100 | 25 | 1 | 85/75 | |

Remaining native templates (`*_NoDA`, `*_TiberiumInfused`, `TiberiumCrystalArmor`, `VeinholeMonsterArmor`,
`GenericVehicleArmor_DozerBlade`, `GenericHeavyTrooperArmor_TiberiumInfused`) repeat the rows above with
TIBERIUM=0% or MINE=25% added. Full dump: `_Build\inputs\firestorm-112-source.pkl`.

**Reading the table.** Native vehicles resist GUN/GRENADE (25-50%) and take ROCKET 75% and CANNON 100%. Native
aircraft take 100% of everything (85% with the GDI ceramic upgrade; 50% for epic aircraft). Aircraft are
fragile by armor and by health (1,800-4,200 HP); epic aircraft reach 13,500 HP.

### 1.3 Imported armor templates (`FSC_` prefix)

| Armor template | CANNON | ROCKET | GRENADE | GUN | BLAST | LASER | extra | side/rear |
|---|---|---|---|---|---|---|---|---|
| FSC_GenericHeavyAircraftArmor | 65 | 65 | 65 | 65 | 65 | 75 | | 100/100 |
| FSC_GenericHeavyAircraftArmor_GDIMirrorPlating_GDIHammerheadMKII | 80 | 80 | 80 | 80 | 80 | 75 | REFLECTED 50 | 100/100 |
| FSC_GDIArcusArmor | 35 | 35 | 35 | 35 | 35 | 50 | | 100/100 |
| FSC_GDIArcusMirrorPlatingArmor | 35 | 35 | 35 | 35 | 35 | 25 | REFLECTED 50 | 100/100 |
| FSC_GenericAircraftArmor_GDIMirrorPlating | 100 | 100 | 100 | 100 | 100 | 75 | REFLECTED 50 | 100/100 |
| (unit uses native `GenericAircraftArmor`) | 100 | 100 | 100 | 100 | not listed = Default 100 | not listed = Default 100 | | 100/100 |
| FSC_GenericVehicleArmor_GDIMirrorPlating | 100 | 75 | 25 | 25 | 35 | 90 | REFLECTED 50 | 105/130 |
| FSC_GenericVehicleArmor_Superheavy | 80 | 65 | 15 | 15 | 25 | 80 | | 110/150 |
| FSC_GDIMammothMKIVArmor | 42 | 32 | 10 | 5 | 10 | 42 | | 100/130 |
| FSC_NODMontaukArmor / RedeemerArmor | 28 / 30 | 20 / 22 | 5 / 7 | 5 / 4 | 7 / 7 | 30 / 30 | | 100/150 |
| FSC_GenericDefenseStructureArmor | 75 | 50 | 100 | 25 | 90 | 75 | | 100/100 |
| FSC_GenericAdvancedDefenseStructureArmor | 50 | 25 | 50 | 10 | 60 | 60 | | 100/100 |

Imported vehicle armors copy native armor numbers for CANNON/ROCKET/GRENADE/GUN and add BLAST and LASER rows.
**The imported aircraft use three different conventions:** (a) native `GenericAircraftArmor` unchanged (Orca_EP1,
Hurricane, Paladin base, Harpy, Siren, Viper, Cobra); (b) `FSC_GenericHeavyAircraftArmor` 65% (Hammerhead_EP1,
Basilisk, Salamander); (c) `FSC_GDIArcusArmor` 35% (Arcus). Native has two: 100% and epic 50%.

## 2. Weapon damage scalar conventions

A `DamageNugget` may carry `DamageScalarDetails Scalar=` with a filter (`Include`, `Exclude`, `Rule`
= ANY / ALL / NONE). Counted across all 1,000-odd native weapon templates:

| Native convention | Occurrences | Meaning |
|---|---|---|
| Include=AIRCRAFT VEHICLE, Rule=ANY, 50% | 129 | anti-infantry/anti-structure weapon halved against vehicles and aircraft |
| Include=INFANTRY, 50% | 113 | anti-armor weapon halved against infantry |
| Exclude=STRUCTURE AIRCRAFT VEHICLE, Rule=ALL, 50% | 66 | halved against everything except structures/aircraft/vehicles |
| Include=STRUCTURE INFANTRY, ANY, 50% | 48 | anti-vehicle weapon halved against buildings/infantry |
| Include=HARVESTER, 125% | 39 | bonus against harvesters |
| Include=AIRCRAFT, 150% / 200% | 15 / 10 | anti-air bonus (rockets, AA guns) |
| Include=TIBERIUM etc. | ~80 | Tiberium-infused target modifiers |
| Include=CIVILIAN_BUILDING 150% / 25% | 87 / 32 | map objects |

Conventions to remember when reading a weapon: (1) per-target-class scalars stack with the armor row; (2) an
empty filter with Rule=NONE (e.g. `Scalar=150%`) matches every target; (3) native hard counters are *authored
with scalars as well as armor* (Orca rocket 400 dmg x 150% vs vehicles, x 50% vs infantry; native AA ground
weapons use 125-250% vs aircraft). Imported weapons mostly carry no or few scalars (see lanes).

## 3. Native reference scale (for comparison)

Native weapon damage per trigger: GUN median 22, ROCKET median 300, CANNON median 200. Native aircraft HP/price:

| Unit | Price | HP | Armor | Speed | Notes |
|---|---|---|---|---|---|
| NOD Venom | 800 | 1,800 | GenericAircraft | 180 | minigun GUN 32 / 0.2 s |
| GDI Orca | 1,200 | 2,200 | GenericAircraft (ceramic upg 85%) | 175 | rocket 400 ROCKET, 150% vs vehicles |
| GDI Hammerhead | 1,500 | 2,500 | same | 160 | chaingun GUN 10 x 8 per 0.27 s, anti-ground only |
| NOD Mantis | 1,500 | 1,800 | GenericAircraft | 180 | rockets 400, 125% vs aircraft |
| NOD Vertigo | 1,600 | 3,000 | GenericAircraft | 165 | bomb 2,800 GRENADE |
| GDI FireHawk | 1,800 | 2,625 | same | 200 | missiles 850 x 8 |
| NOD Banshee | 2,000 | 4,200 | GenericAircraft | 175 | plasma 700 ROCKET, 165% vs vehicles |
| GDI Kodiak (epic) | 4,000 | 13,500 | EpicAircraft 50% | 45 | cannons 400 CANNON |

Native ceiling: 4,000 for the most expensive air unit, 13,500 HP, 50% armor. **Native HP per $1000 for normal
aircraft is 1,800-2,300.**

## 4. Calculation notes used by the lanes

- DPS (*derived*) = (sum of nugget damages x clip size) / (clip size x FiringDuration + ClipReloadTime). For
  `ClipSize=0` weapons the shot interval is FiringDuration.
- Intervals below one logic frame (0.033 s at 30 logic frames per second) are floored to one frame. This matters
  because several native and imported guns author `FiringDuration=0.01s` (native Hammerhead chaingun; imported
  Hammerhead_EP1 gatling, Hurricane cannon). Native and imported use the same convention, so ratios are fair,
  but absolute DPS of those guns are upper bounds (**unverified in game**).
- Effective health vs family X = HP / (armor percent of X). Against a native unit's own damage the answer
  uses the table 1.2 or 1.3 percentage.
