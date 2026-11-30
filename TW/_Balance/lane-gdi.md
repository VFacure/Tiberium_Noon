# Balance audit, GDI vehicles and defenses lane

Read-only survey of the eleven imported (`FSC_`) GDI units in Tiberium Noon, judged inside
Firestorm against native Firestorm units. **Part 1 (everything above the last heading) is survey only:** facts,
derived stats, comparisons and verdicts. **Every proposal sits in the final section, "Suggestions (not
decisions)".** Nothing was edited, built or deployed. Nothing here is accepted until the owner says so.

Units: Bulldog, Hunter Tank, Sheppard Tank, Wolf, Shockwave, Mammoth Tank EP1, Mastodon, Titan EP1 (retired in
1.12), Arbalest, Arbiter, Avalanche. Owner hunches tested: **Sheppard has too little damage** and **Mastodon is
too strong**.

---

## 1. Summary table

Cost in $, build time in s. HP is base (the Adaptive Armor research adds more, see the unit sections). "Power" is
the cost-normalised combat index defined in section 2 (DPS x EHP against CANNON / cost^2); the native references
sit at 0.41 to 0.59 base and 0.62 to 0.99 with their rail research. R is the equal-spend duel ratio against the named native
(R above 1 means the imported unit wins at equal spend). Verdicts are survey conclusions, not proposals.

| Unit | Cost / time | HP | Speed | Range | Power base / researched | Key duel result (R) | Verdict | Confidence |
|---|---|---|---|---|---|---|---|---|
| Bulldog | 800 / 8 | 2,200 | 125 | 275 | 0.82 / 1.46 | 2.0 to 2.4 vs Predator, 2.0 vs Hunter, 1.6 vs Titan | **OVERPOWERED** | High |
| Hunter Tank | 1,300 / 13 | 3,500 | 90 | 325 | 0.41 / 0.63 | 1.0 vs Predator, 0.64 to 0.79 vs Titan | **FINE** | High |
| Sheppard Tank | 1,300 / 13 | 3,900 | 60 | 325 | 0.45 / 0.66 | 1.07 to 1.10 vs Predator, 0.67 to 0.86 vs Titan, 0.67 to 0.76 vs Mammoth | **FINE at base; mildly UNDERPOWERED once researched** | Medium |
| Wolf | 900 / 9 | 3,600 | 70 | 275 | 0.28 to 0.48 / 0.51 to 0.53 | 0.83 to 1.18 vs Predator (autocannon) | **FINE** (multirole, anti-infantry and anti-air) | Medium |
| Shockwave | 1,800 / 18 | 3,800 | 65 | 375 | not derivable | not derivable | **ROLE CLASH** with Sonic Tank | Low (data gap) |
| Mammoth Tank EP1 | 3,000 / 30 | 15,500 | 60 | 350 | 1.15 / 1.65 | 1.94 vs native Mammoth, 2.2 vs Titan, 1.2 to 1.7 vs MARV | **OVERPOWERED** | High |
| Mastodon | 3,500 / 35 | 15,000 | 35 | 425 | 0.48 / 0.81 | 0.82 vs Mammoth, 0.82 to 0.92 vs Titan, 1.2 to 1.8 vs MARV | **ROLE CLASH; OVERPOWERED only through the BLAST gap, range and splash** | Medium |
| Titan EP1 | 2,400 / 24 | 9,000 | 36 | 375 | 0.35 / 0.96 | 0.67 to 0.97 vs the revised native Titan | **RETIRED** (not in any menu); ROLE CLASH if re-enabled | High that it is retired |
| Arbalest | 4,000 / 40 | 17,500 | n/a | 650 / 800 | DPS 245 to 267 | not a duel unit | **ROLE CLASH; survivability and aura OVERPOWERED** | Medium |
| Arbiter | 3,500 / 35 | 15,000 | n/a | 600 | DPS 933 | DPS/$ equals native Ripple Battery, with 3x its health against cannon | **OVERPOWERED** | Medium to high |
| Avalanche | 3,000 / 30 | 12,500 | n/a | 1,000 | DPS 273 | out-ranges every native defense by 300 | **OVERPOWERED** | Medium |

**Owner hunches.**
- **Sheppard: partly confirmed.** Its damage is *not* low at base. It has the best DPS per $1000 of the four
  heavy cannon tanks (151 against Predator 145, Titan 141, Mammoth 139). It falls behind once the rail research
  is bought, because the native Titan and Mammoth gain far more from theirs (Titan 225 to 421 DPS, Sheppard 196 to
  267). Section 4.3 has the numbers.
- **Mastodon: not confirmed on raw stats, partly confirmed on mechanics.** At equal spend it loses to a native
  Mammoth (R 0.82) and a native Titan (R 0.82 to 0.92). It looks strong because its main gun is BLAST damage that
  no native armor resists, it outranges every native tank, and the splash is not captured by any duel number.
  Against Epic-armor units it wins (R 1.2 to 1.8). Section 4.7.
- **Two units not on the hunch list are the clearest problems:** the Mammoth Tank EP1 (about twice a native
  Mammoth's value) and the Bulldog (about twice a Predator's value).

---

## 2. Method, sources and data limits

**Sources.**
- Imported units: `_Build\source\assets\GameObject_<Name>.xml`. The file name has no `FSC_` prefix but the
  object id inside is `FSC_<Name>`. Weapons, warheads, armors, attribute modifiers, locomotors, upgrades and
  experience levels are beside them as `WeaponTemplate_*`, `ArmorTemplate_*`, `AttributeModifier_*`,
  `LocomotorTemplate_*`, `UpgradeTemplate_*`, `ExperienceLevelTemplate_*`.
- Native Firestorm: `_Build\decompiled\base112.zip` (4,223 declarations), with the addon's own authored
  overrides of native ids taken in preference (for example the 1.12 `GDITitan`, `GDIDisruptor`, `GDIArmadillo`).
- Original Resonance values for fidelity checks: `Tiberium Resonance Unpacked\Unpack\KWBuild\source\data\`
  (`Vehicles\EP1\*.xml`, `Structures\Defense\*.xml`, `GlobalData\Weapon.xml`, `GlobalData\Armor.xml`).
- Gating and production: `_Build\roster.json` (`imported_unit_uplinks`, `imported_defense_requirements`,
  `uplinks`), `LogicCommandSet_*.xml`, `reports\titan-purifier-112-validation.json`,
  `reports\Titan_and_Aura_Comparison_1.12.md`. Shared conventions: `_Balance\matrix.md`.
- Extraction scripts were written in the session scratchpad and are not shipped. Every figure below is either a
  literal attribute value (with its file and field) or marked *derived*.

**Derived-stat conventions (same as `matrix.md` section 4, with one addition).**
- DPS = (sum of nugget damage x clip size) / (clip size x FiringDuration + ClipReloadTime + PreAttackDelay). The
  PreAttackDelay term is my addition. It matters only for the Titan EP1 beam (1.25 s), Arbiter (0.75 s) and
  Arbalest (0.25 s and 1.0 s); elsewhere it is 0 to 0.01 s.
- Effective DPS applies the target armor row (`ArmorTemplate`), the nugget's own `DamageScalarDetails` filters, and
  the target class. Reference targets: native `GenericVehicleArmor` (vehicle), `GenericInfantryArmor` (infantry),
  `GenericBuildingArmor` (structure).
- Effective health (EHP) = HP / armor percent of the damage family. Native families in use: CANNON, ROCKET,
  GRENADE, GUN. BLAST and LASER are shown because the imported units deal them.
- **Power** = DPS (vs the reference vehicle) x EHP against CANNON / cost^2, a standalone index of value for money
  (square-law form: damage rate times durability per dollar squared). **R** is the head-to-head version: R =
  [DPS(A to B) x HP(A) / cost(A)^2] / [DPS(B to A) x HP(B) / cost(B)^2], where each side's DPS is computed
  against the other's *real* armor and class, so the armor effect sits inside the DPS. R above 1 means A wins at
  equal spend (Lanchester square law).
- Veterancy is excluded: every imported unit uses the shared native `Unit_Veteran` / `Unit_Elite` / `Unit_Heroic`
  attribute modifiers with the same 3x / 6x / 9x cost XP thresholds as natives (Bulldog 2,400 / 4,800 / 7,200;
  Mastodon 10,500 / 21,000 / 31,500; Predator 3,600 / 7,200 / 10,800). No divergence.
- Splash, slow effects, suppression and aim time are **not** modelled. They favour the area weapons (Mastodon,
  Arbiter, Avalanche), so single-target DPS understates those three against groups.

**Data limits (read before trusting any number).**
1. **Shot spacing missing for some clip weapons.** Several clip weapons carry `ClipSize > 1` with
   `ClipReloadTime = 0.01 s` and no `FiringDuration` (native Wolverine, Armadillo, Mammoth Mk2 gun, native
   `GDIWatchTowerGun`). Their DPS cannot be derived from the data (a naive formula gives 12,000 to 24,000). I
   excluded them; this removes the Armadillo, Wolverine, Mammoth Mk2, Hurricane and AA Scout from the DPS
   comparison, and `GDIWatchTowerGun` (carried by the Mastodon) from the Mastodon's sums.
2. **Shockwave sweep tick rate is not in the data** (section 4.5). DPS is not derivable.
3. **No live test.** Targeting, pathing, projectile travel, aim delay, and the pilot-status upgrades
   (`RIDER_IS_PILOT`) are not modelled. The pilot variants (Inductor Amplifiers on Sheppard / Mammoth EP1 / Titan
   EP1, Sonic Weaponry on Wolf) are listed but excluded from "researched" DPS.

---

## 3. Native reference table (derived)

Native references chosen by tier and role. Cost, health and speed are literal fields; DPS is derived against the
reference vehicle. "Base" is the unresearched weapon, "Res." the best non-pilot researched weapon. Power uses the
section 2 definition for every row, native and imported.

| Unit | Cost | HP | Speed | Range | Armor | DPS base / res. | DPS per $1000 base / res. | HP per $1000 | EHP vs CANNON / ROCKET / GUN | Power base / res. | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GDI Pitbull | 700 | 1,600 | 115 | 275 | GenericLightVehicle | 121 / 169 | 173 / 242 | 2,286 | 1,600 / 2,133 / 3,200 | 0.39 / 0.55 | none |
| **GDI Predator** | 1,200 | 3,400 | 60 | 300 | GenericVehicle | 174 / 261 | 145 / 218 | 2,833 | 3,400 / 4,533 / 13,600 | 0.41 / 0.62 | none |
| NOD Avenger Tank | 1,100 | 3,000 | 75 | 325 | GenericVehicle_DozerBlade | 174 / 217 | 158 / 197 | 2,727 | 3,000 / 4,000 / 12,000 | 0.43 / 0.54 | Subterranean uplink |
| **GDI Titan (1.12)** | 1,600 | 6,000 | 36 | 375 | GenericVehicle | 225 / 421 | 141 / 263 | 3,750 | 6,000 / 8,000 / 24,000 | 0.53 / 0.99 | Defensive uplink |
| **GDI Mammoth** | 2,700 | 11,500 | 45 | 300 | GenericVehicle | 375 / 625 | 139 / 231 | 4,259 | 11,500 / 15,333 / 46,000 | 0.59 / 0.99 | Armory |
| GDI Juggernaut | 2,500 | 5,000 | 40 | 600 | GenericVehicle | not derived (anti-structure artillery) | | 2,000 | 5,000 / 6,667 / 20,000 | | Armory |
| GDI MARV (Epic) | 5,000 | 20,000 | 35 | 325 | GDIEpicVehicleUnit | 474 | 95 | 4,000 | 50,000 / 66,667 / 400,000 | 0.95 | Armory |
| GDI Mammoth Mk2 (Epic) | 5,000 | 22,000 | 25 | 375 | GDIEpicVehicleUnit | gun timing missing | | 4,400 | 55,000 / 73,333 / 440,000 | | Advanced Lab |

Native defenses (same method; "vs veh" is effective DPS against the reference vehicle):

| Defense | Cost | HP | Range (min) | Armor | Raw DPS | vs veh | DPS per $1000 | EHP vs CANNON / ROCKET / GRENADE / GUN | Gate |
|---|---|---|---|---|---|---|---|---|---|
| **GDI Ripple Rocket Battery** | 3,500 | 15,000 | 700 (250) | GenericBuilding | 1,227 (1,500 thermobaric) | 920 | 263 | 20,000 / 30,000 / 15,000 / 60,000 | Space Command Uplink |
| GDI Golem Cannon | 1,200 | 7,500 | 350 | GenericBuilding | 228 (455 rail) | 228 | 190 | 10,000 / 15,000 / 7,500 / 30,000 | Barracks |
| NOD Obelisk | 2,700 | 10,000 | 375 | NODObelisk | 583 (758 purify) | 583 | 216 | 13,333 / 20,000 / 10,000 / 40,000 | Tech Assembly Plant |

**What the native web looks like (from `matrix.md` and the tables above).**
- Cannon and rocket units are the anti-vehicle tools (CANNON 100%, ROCKET 75% against a normal vehicle). GUN and
  GRENADE are poor against vehicles (25%) and are the anti-infantry tools (GUN 100% against infantry).
- Native heavies are separated by **tech building**: Predator needs nothing, Mammoth / Juggernaut / MARV need the
  Armory, Mammoth Mk2 needs the Advanced Lab, Ripple and Kodiak need the Space Command Uplink.
- Native units never deal BLAST, LASER, REFLECTED, FORCE or PIERCE damage and no native armor lists BLAST or
  LASER, so those hits land at the armor's Default (100%) (`matrix.md` key fact 1).

---

## 4. Per-unit survey

File shorthand: **GO** = `GameObject_<Name>.xml`, **WT** = `WeaponTemplate_<id>.xml`, **AT** =
`ArmorTemplate_<id>.xml`, all under `_Build\source\assets\`. Every imported unit shares:

- **Gate (all seven vehicles):** `GameDependency/NeededUpgrade = Upgrade_FSC_GDIOrbitalCommandUplink_Vehicle`
  (GO), a player upgrade costing **$2,000**, 5 s (`UpgradeTemplate_Upgrade_FSC_GDIOrbitalCommandUplink_Vehicle`;
  `roster.json` `uplinks.GDIVehicle`). No tech building is required.
- **Production sources (all seven vehicles):** `LogicCommandSet_GDIWarFactoryCommandSet`,
  `GDIReclamatorHubCommandSet` (and PVE variants), `GDIOffensiveCrawler_DeployedCommandSet`,
  `GDISupportCrawler_StructureVehicleCommandSet` (the Command_FSC_Construct_<Unit> entries).
- **Research (global, from the Armory / upgrade centre):** Adaptive Armor `Upgrade_AdaptiveArmor` $3,500 (swaps to
  the `PLAYER_UPGRADE` armor set, applies `FSC_AttributeModifier_GDIMirrorPlatingArmorEffect` ARMOR 85%, adds
  per-unit HP); Nano-Repair `Upgrade_SelfRepair` $2,500 (30 HP per 1 s after 3 s, `AutoHealBehavior`); Overkill
  `Upgrade_GDIOverkill` $2,500; HE Ammo `Upgrade_GDIHEAmmo` $2,000; Railguns `Upgrade_GDIArmoryRailgunTech`
  $4,000 and Accelerator `Upgrade_GDIArmoryRailgunTechAccelerator` $2,500; Enhanced Resonance
  `Upgrade_GDIEnhancedResonanceTech` $2,500 (all `UpgradeTemplate_*`, field `BuildCost`).
- Build time is always cost / 100 seconds, as on natives.

### 4.1 Bulldog (`FSC_GDIBulldog`)

| Item | Value | Source |
|---|---|---|
| Price / build time | $800 / 8 s | GO `BuildCost`, `BuildTime` |
| Health | 2,200 (+250 with Adaptive Armor) | GO `ActiveBody@MaxHealth`, `MaxHealthUpgrade@AddMaxHealth` |
| Armor | native `GenericLightVehicleArmor`: CANNON 100, ROCKET 75, GRENADE 50, GUN 50 (BLAST, LASER Default 100). Researched: `FSC_GenericLightVehicleArmor_GDIMirrorPlating` CANNON 100, ROCKET 80, GRENADE 50, GUN 30, BLAST 60, LASER 90, REFLECTED 50, side 105 / rear 130 | GO `ArmorSet`, AT |
| Speed | 125 (fastest GDI vehicle; Pitbull 115, Predator 60) | GO `LocomotorSet@Speed` |
| Weapon, base | `FSC_GDIBulldogImpactRipshotCannon`: range 275, clip 1, reload 3.0 s, pre-attack 0.01 s, **four projectile nuggets x 180 CANNON** (radius 15) per volley = 720; scalars INFANTRY 75%, **AIRCRAFT 150%**; AntiMask includes **airborne vehicle and airborne infantry**; suppression 25 | WT, `Nuggets/ProjectileNugget` (x4), warhead `...Warhead` `DamageNugget@Damage`, `DamageScalarDetails` |
| Weapon, researched | `..._FragmentationRegulators` (Overkill, status `WEAPON_UPGRADED_01`): 4 x 240, radius 17, reload 2.5 s, projectile speed 600, INFANTRY 50%, AIRCRAFT 150% | WT; GO `StatusBitsUpgrade` TriggeredBy `Upgrade_GDIOverkill` |
| Abilities | Call for Transport only; no aura (zero-range phase-propagation module is inert, see `Titan_and_Aura_Comparison_1.12.md`) | GO |
| Veterancy | 2,400 / 4,800 / 7,200 XP, shared `Unit_*` modifiers | `ExperienceLevelTemplate_GDIBulldogExperienceLevel_*` |

**Derived.** DPS 239 base, 382 researched (all of it against vehicles and structures at 100% CANNON). DPS per
$1000: **299 base / 478 researched**, against 145 / 218 for the Predator, 158 / 197 for the Avenger, 173 / 242 for
the Pitbull. HP per $1000: 2,750 (Predator 2,833). Against aircraft the base volley is 4 x 180 x 150% = 1,080 per
3.0 s = **360 DPS** (574 researched) at $800, in a unit that is also the fastest on the field.

**Natives in the same slot.** Light fast cannon / skirmish unit, $700 to 1,200: Pitbull ($700, 1,600 HP, rocket
121 DPS against vehicles), Predator ($1,200, 3,400 HP, 174 DPS), Avenger ($1,100, 3,000 HP, 174 DPS).

**Duels (R, equal spend).** Against Predator 2.00 base / 2.37 researched. Against Avenger 1.91 / 2.72. Against
Hunter 1.99 / 2.33. Against Titan 1.56 / 1.48. One-on-one, a Predator kills a Bulldog in 12.7 s and the Bulldog
kills it in 14.2 s, so the Predator wins narrowly at 1.5x the price. For $2,400, three Bulldogs (717 DPS, 6,600
HP) face two Predators (348 DPS, 6,800 HP).

**Counter web.** It counters light and medium vehicles on cost, and aircraft outright (the 150% scalar is an
anti-air bonus on par with native AA weapons, `matrix.md` section 2). Everything with CANNON damage counters it
(CANNON 100% against its light armor, 2,200 HP), but nothing in the native set does so cost-efficiently.
**It breaks the web:** a $800 unit that out-values the $1,200 baseline tank, outruns everything, and doubles as
an anti-air gun has no natural predator.

**Verdict: OVERPOWERED, high confidence** (identical in the original Resonance data, so this is a scale
mismatch, not a port error).

### 4.2 Hunter Tank (`FSC_GDIHunterTank`)

| Item | Value | Source |
|---|---|---|
| Price / build time | $1,300 / 13 s | GO |
| Health | 3,500 (+300 Adaptive Armor) | GO |
| Armor | native `GenericVehicleArmor` (CANNON 100, ROCKET 75, GRENADE 25, GUN 25); researched `FSC_GenericVehicleArmor_GDIMirrorPlating` adds BLAST 35, LASER 90, REFLECTED 50 | GO, AT |
| Speed | 90 | GO |
| Weapon, base | `FSC_GDIHunterTankPenetratorCannon`: range 325, **ground only**, clip 1, reload 1.6 s + firing 0.3 s, 1 x 380 CANNON (radius 12), plus an armor-pierce modifier (ARMOR 102% for 3 s, i.e. +2% damage taken), suppression | WT, `FSC_AttributeModifier_GDIHunterPenetratorCannonPierce` |
| Weapon, researched | `..._HEATFS` (Overkill): 1 x 530, radius 15, same timing | WT |
| Abilities | Move-to-position-and-evacuate special power; call for transport; inert phase module | GO |
| Veterancy | shared | |

**Derived.** DPS 200 / 279. DPS per $1000 154 / 215. HP per $1000 2,692. Power 0.41 / 0.63.

**Natives.** Predator ($1,200, 3,400 HP, speed 60, range 300, 174 / 261 DPS), Titan 1.12, Avenger.

**Duels.** R against Predator 1.01 / 1.02, against Sheppard 0.92 / 0.95, against Titan 0.79 / 0.64. It is a
Predator with **+50% speed (90 against 60) and +25 range** for +$100. The speed is not in the power index.

**Counter web.** Same lane as the Predator: it counters vehicles and structures on cannon damage, is countered
by the same things as any Firestorm tank, and is out-valued by the heavier native cannons (Titan, Mammoth). It
does not break the web.

**Verdict: FINE, high confidence.**

### 4.3 Sheppard Tank (`FSC_GDISheppardTank`)

| Item | Value | Source |
|---|---|---|
| Price / build time | $1,300 / 13 s | GO |
| Health | 3,900 (+300 Adaptive Armor) | GO |
| Armor | native `GenericVehicleArmor` (same as Hunter / Predator); researched Mirror Plating | GO |
| Speed | 60 (same as Predator) | GO |
| Weapon, base | `FSC_GDISheppardTankCannon`: range 325, ground only, clip 1, reload 2.0 + firing 0.3 s, 1 x 450 CANNON, suppression | WT |
| Weapon, researched | `FSC_GDISheppardTankRailgun` (Railguns, $4,000): 1 x 600, reload 1.5 + firing 0.75 s. Pilot variant `..._InductorAmplifiers` (Accelerator, $2,500) adds 120 REFLECTED (life drain), excluded here | WT; GO `StatusBitsUpgrade` TriggeredBy `Upgrade_GDIArmoryRailgunTech` / `...Accelerator` |
| Abilities | Stealth detection range 300, scan 0.4 s; Nano-Repair 30 HP/s after 3 s; Heroic: 100 HP per 0.5 s (200 HP/s) | `Titan_and_Aura_Comparison_1.12.md`; GO `AutoHealBehavior`, `StealthDetectorUpdate` |
| Veterancy | shared | |

**Derived.** DPS 196 base, 267 researched (320 with the pilot variant, excluded). DPS per $1000: 151 / 205. HP per
$1000: 3,000. Power 0.45 / 0.66.

**Comparison with the same-tier native cannon tanks** (the question behind the hunch):

| Tank | Cost | HP | Cannon DPS | Researched DPS | DPS / $1000 base | Power base / res. |
|---|---|---|---|---|---|---|
| Predator | 1,200 | 3,400 | 174 (400 / 2.3 s) | 261 (rail 575, 2.2 s) | 145 | 0.41 / 0.62 |
| **Sheppard** | **1,300** | **3,900** | **196 (450 / 2.3 s)** | **267 (600 / 2.25 s)** | **151** | **0.45 / 0.66** |
| Titan (1.12) | 1,600 | 6,000 | 225 (450 / 2.0 s) | 421 (rail 800, 1.9 s) | 141 | 0.53 / 0.99 |
| Mammoth | 2,700 | 11,500 | 375 | 625 | 139 | 0.59 / 0.99 |

**Reading.** At base the Sheppard is at or slightly above Predator and Titan on every ratio (per-shot damage
450 against 400 and 450; DPS per $1000 151 against 145 and 141). **The owner's hunch is not supported at base.**
Where it holds: the rail research gives the native Titan +87% DPS (225 to 421, with the 1.12 rail at 800
damage) and the native Mammoth +67%, but the Sheppard only +36% (196 to 267), so the researched Sheppard is the
weakest of the four on Power (0.66 against 0.99, 0.99, and 0.62 for the Predator). In duels: R against Predator
1.07 to 1.10, against Titan 0.86 base / 0.67 researched, against Mammoth 0.76 / 0.67, against Avenger 1.05 / 1.23.

**Counter web.** Same lane as the Predator, with a Nano-Repair and detector utility the Predator lacks. It does
not break the web; it is the cheapest-to-research cannon tank and lags the Titan only after the $4,000 research.

**Verdict: FINE at base; mildly UNDERPOWERED after Railguns (about 33% below Titan / Mammoth on Power).**
**Confidence: medium** (the repair and detector utility is not in the index; the pilot variant is excluded).

### 4.4 Wolf (`FSC_GDIWolf`)

| Item | Value | Source |
|---|---|---|
| Price / build time | $900 / 9 s | GO |
| Health | 3,600 (+200 Adaptive Armor): 4,000 HP per $1000, the highest of the sub-$2,000 tanks (Predator 2,833, Sheppard 3,000, Titan 3,750) | GO |
| Armor | native `GenericVehicleArmor` | GO |
| Speed | 70 | GO |
| Weapons (loadout chosen by a free object upgrade) | **Minigun** (`FSC_Upgrade_GDIWolf_MinigunLoadout`, status `RIDER1`): `FSC_GDIWolfMinigun` range 275, 1 x 25 GUN every 0.1 s (INFANTRY 90%), 250 raw DPS; HE Ammo (`WEAPON_UPGRADED_01`, $2,000) `..._APIAmmo` 45 GUN radius 6, 450 raw DPS. **Autocannon** (`..._AutoCannonLoadout`, status `RIDER2`): `FSC_GDIWolfAutoCannon` 2 x 60 CANNON per 1.1 s, 109 DPS; `..._SeismicMunitions` (pilot variant) radius 45. Both loadouts target ground, airborne vehicles and airborne infantry | WT; GO `StatusBitsUpgrade` |
| Abilities | Autocannon loadout applies `FSC_AttributeModifier_GDIWolf_EnhancedMode`: ARMOR 90% and SPEED 85% | AttributeModifier |
| Veterancy | 2,700 / 5,400 / 8,100 | |

**Derived.** Effective DPS against the reference vehicle: minigun 62 base / 112 researched; autocannon 109.
Against infantry: minigun **225 base / 405 researched** (GUN 100% against infantry armor), autocannon 16.
DPS per $1000 against vehicles 69 to 125 (Predator 145). Power 0.28 / 0.53 (minigun), 0.48 / 0.51 (autocannon).

**Natives in the slot.** Light multirole / anti-infantry / AA support, $900 to 1,500: Armadillo APC ($1,100, 3,400
HP, GUN minigun, timing not derivable), Sandstorm ($1,500, 3,800 HP, rockets 173 / 236 raw), Pitbull. The Wolf
holds its price against all of them on health and is the only one that carries both an anti-infantry gun
and a cannon loadout.

**Duels.** Autocannon against Predator R 1.18 base / 0.83 researched.

**Counter web.** It fills the anti-infantry and light anti-air support lane, which is a role the native cannon
tanks do not cover. Its armor is ordinary native vehicle armor, so rockets and cannons counter it as they
counter every Firestorm tank.

**Verdict: FINE, medium confidence** (native anti-infantry vehicles cannot be compared on DPS because their
timing is missing; compared on health per $ and price it sits inside the native range).

### 4.5 Shockwave (`FSC_GDIShockwave`)

| Item | Value | Source |
|---|---|---|
| Price / build time | $1,800 / 18 s | GO |
| Health | 3,800 (+200 Adaptive Armor) | GO |
| Armor | `FSC_GenericVehicleArmor_MediumHoverTech`: CANNON 100, ROCKET 75, GRENADE 30, GUN 30, BLAST 50, LASER 110; Mirror Plating variant LASER 90, REFLECTED 50 | AT |
| Speed | 65 | GO |
| Weapon | `FSC_GDIShockwaveSonicCannon`: range 375, ground only, **cannot fire while moving**, clip 1, reload 2.0 s (1.5 s researched), firing 0.75 s, pre-attack 0.1 s. The weapon only activates a laser; damage is dealt by the unit's `SweepingLaserState` using `FSC_GDIShockwaveSonicCannonSweep`: **65 BLAST + 65 CANNON per sweep hit, radius 10**, suppression 100. Researched (`..._HarmonicResonators`, Enhanced Resonance $2,500) uses laser id 2 with the same sweep weapon | WT, GO `SweepingLaserState@SweepWeapon`, `SweepFXTimeout="0.05s"` |
| Veterancy | shared | |

**Native comparison.** The native `GDISonicTank` ($1,500, 3,800 HP, speed 60, range 375, `GenericHoverVehicleArmor`)
and the 1.12 `GDIZoneShatterer` both use `LinearDamageUpdate` with sweep weapon `GDIZoneShattererSweepWeapon`:
**1,000 GRENADE per sweep hit** (radius 22; scalars VEHICLE 150% (175% if Tiberium-based), STRUCTURE 150% (200%
if Tiberium-based), INFANTRY 50% (75% if Tiberium-based), HORDE 0%; `WeaponTemplate GDIZoneShattererSweepWeapon`).

**Derived (per hit, not DPS).** Against a generic native vehicle the Shockwave hits for 65 x 100% + 65 x 100% =
**130**, the Sonic Tank for 1,000 x 150% x 25% (vehicle GRENADE) = **375** (437 on Tiberium-based vehicles).
Against structures the Sonic Tank hits for 1,000 x 150% x 100% = 1,500 (2,000 on Tiberium-based), the Shockwave
for about 130 (65 CANNON x 75% + 65 BLAST x 90%, see `FSC_GenericDefenseStructureArmor`). **The
Shockwave's tick rate is not in the data** (`SweepFXTimeout` 0.05 s is the effect interval, not the damage
interval), so a DPS comparison is not possible: the beam lasts 0.75 s per 2.75 s cycle, which would be up to 15
hits per target if every 0.05 s tick damaged, or one if only the first did. That is a 15x spread.

**Counter web.** Native role = Sonic Tank: structure and infantry-line killer. The Shockwave occupies the same
niche at a higher price ($1,800 against $1,500) with lower per-hit damage and a different type mix (BLAST, which
native armors do not resist, plus CANNON).

**Verdict: ROLE CLASH with the native Sonic Tank. Confidence: low.** Data gap; needs a live test of the sweep.

### 4.6 Mammoth Tank EP1 (`FSC_GDIMammothTank_EP1`)

| Item | Value | Source |
|---|---|---|
| Price / build time | $3,000 / 30 s | GO |
| Health | **15,500** (+500 Adaptive Armor) | GO |
| Armor | `FSC_GenericVehicleArmor_Superheavy`: **CANNON 80, ROCKET 65, GRENADE 15, GUN 15**, BLAST 25, LASER 80, side 110 / rear 150; Mirror variant LASER 75, REFLECTED 50, side 105 / rear 130 | AT |
| Speed | **60** (native Mammoth 45) | GO |
| Weapons, base | Slot A: `FSC_GDIMammothTank_EP1Cannon` range 350, ground only, clip 2, reload 2.0 + firing 0.3 s, 1 x 600 CANNON, 462 raw DPS. Slot B: `..._RocketPods` clip 2, reload 10 s, 4 x 120 ROCKET radius 18 (AIRCRAFT 150%), 96 raw DPS, hits ground and air. Laser painter (target mitigation ARMOR 110% for 0.5 s; infantry vision / range / ROF debuff) | WT; AttributeModifier `..._VictimMitigateEffect` |
| Weapons, researched | Slot A: `..._Railgun` (Railguns $4,000) 1 x 1,300 CANNON, reload 2.5 + firing 0.8 s, 634 DPS. Slot C added: `..._RocketPodsB` 4 x 50. Overkill: `..._RocketPods_HEATFS` 4 x 180. Pilot variant adds 260 REFLECTED (excluded) | WT; GO `StatusBitsUpgrade` |
| Special | Nano-Repair research 30 HP/s; Heroic adds 10 HP per 3 s out of combat (`AutoHealBehavior`, `HealOnlyIfNotInCombat`) | GO |
| Veterancy | 9,000 / 18,000 / 27,000 (3x cost, shared modifiers) | |

**Derived.** Effective DPS against the reference vehicle: **534 base, 743 researched**. Against a native Mammoth's
armor: 462 + 72 = 534. HP per $1000 5,167. EHP: **CANNON 19,375, ROCKET 23,846, GUN / GRENADE 103,333**.
Power 1.15 / 1.65.

**Native Mammoth comparison.**

| | Mammoth EP1 | Native Mammoth | Ratio |
|---|---|---|---|
| Cost | 3,000 | 2,700 | 1.11x |
| Health | 15,500 | 11,500 | 1.35x |
| EHP vs CANNON | 19,375 | 11,500 | 1.68x |
| EHP vs ROCKET | 23,846 | 15,333 | 1.56x |
| Speed | 60 | 45 | 1.33x |
| Range | 350 | 300 | +50 |
| DPS base / researched | 534 / 743 | 375 / 625 | 1.42x / 1.19x |
| Power base / researched | 1.15 / 1.65 | 0.59 / 0.99 | **1.94x / 1.67x** |
| Gate | Vehicle Uplink ($2,000) only | Armory building | |

**Duels.** R against native Mammoth **1.94 base / 1.67 researched**, against Titan 2.18 / 1.67, against MARV
1.21 / 1.74. Time to kill: it kills a Mammoth in 21.6 s; a Mammoth needs 51.7 s to kill it.

**Counter web.** The native Mammoth is its same-price peer and loses to it by about 1.7 to 1.9x at equal spend.
It breaks the heavy-tank tier: it is faster, longer-ranged, tankier and out-damages its native counterpart,
behind a cheaper gate (no Armory).

**Verdict: OVERPOWERED, high confidence** (every ratio is above the native peer; original Resonance values
reproduced exactly, so this is a scale mismatch).

### 4.7 Mastodon (`FSC_GDIMastodon`)

| Item | Value | Source |
|---|---|---|
| Price / build time | $3,500 / 35 s | GO |
| Health | 15,000 (**+1,500** with Adaptive Armor) | GO |
| Armor | `FSC_GenericWalkerArmor_Superheavy` for both sets: CANNON 80, ROCKET 65, GRENADE 15, GUN 15, BLAST 25, LASER 80, no side / rear penalty. (The original Resonance upgrade set pointed to a missing asset; the port reuses the base armor.) | GO `ArmorSet`; Resonance `Vehicles\EP1\GDIMastodon.xml` |
| Speed | **35** (slowest vehicle in the lane) | GO |
| Weapon 1, main | `FSC_GDIGoodBoy_AssBlaster`: range **425**, min 100, ground only, clip 4, firing 0.5 s, reload 3.5 s, 1 x **400 BLAST** per shell, **radius 60, taper 50**, INFANTRY 50%. Researched (`..._HarmonicResonators`, Enhanced Resonance $2,500): 500, radius 75 | WT |
| Weapon 2 | `FSC_GDIMastdonRotaryCannon`: range 325, min 75, 15 GUN every 0.15 s (100 DPS; HE research: 30 GUN radius 6, 200 DPS); GUN is 25% against native vehicles and 15% against superheavy armor, 100% against infantry | WT |
| Weapon 3 | `FSC_GDIGoodBoy_CigerattePacks`: range 425, min 125, clip 4, reload 8 s, 100 ROCKET radius 10, hits ground and air (Overkill: `..._HEATFS` 200, radius 15) | WT |
| Weapon 4 | `GDIWatchTowerGun` (**native id**, not an FSC copy): 22 GUN, 20% against non-infantry, clip 10; timing not derivable | native `GDIWatchTowerGun`; see section 5 |
| Veterancy | 10,500 / 21,000 / 31,500 | |

**Derived.** Main gun: 400 x 4 per 5.5 s = **291 DPS per target** (364 researched), applied to every unit within
60 (75) of the impact. Effective DPS against the reference vehicle: **316 base (AssBlaster 291 at 100% because
native armor has no BLAST row, rotary 25), 482 researched** (with 91 DPS of rockets at 75%). Against infantry
about 100 (rotary) plus 145 (blast at 50%) = 245 base, with area on top. **DPS per $1000: 90 base** (Mammoth 139,
Titan 141). EHP: **CANNON 18,750, ROCKET 23,077, GRENADE / GUN 100,000, BLAST 60,000**. EHP per $1000 against
CANNON 5,357 (Mammoth 4,259, Mk2 11,000, Juggernaut 2,000, MARV 10,000).

Power: 316 x 18,750 / 3,500^2 = **0.48 base**; 482 x 20,625 (16,500 HP / 0.8) / 3,500^2 = **0.81 researched**,
against native Mammoth 0.59 / 0.99 and Titan 0.53 / 0.99. (The native `GDIWatchTowerGun` is excluded from every
sum: its clip-10 / 0.01 s timing makes a naive formula return thousands of DPS.)

**Duels (splash and range not modelled).**

| Opponent | R base / researched | Mastodon DPS to it | Opponent DPS to Mastodon |
|---|---|---|---|
| Native Mammoth | 0.82 / 0.82 | 316 / 482 | 300 / 500 |
| Native Titan (1.12) | 0.92 / 0.82 | 316 / 482 | 180 / 337 |
| Native Predator | 1.18 / 1.31 | 316 / 482 | 139 / 209 |
| MARV (Epic) | 1.20 / 1.78 | 296 / 401 | 379 / 379 |
| **Mammoth Tank EP1** | **0.14 / 0.23** | 88 / 180 | 432 / 601 |

The last row is the BLAST effect: against another imported superheavy armor (BLAST 25%) the main gun is cut to a
quarter, against any native armor it is not reduced at all.

**What makes it look strong.** (1) **Range 425** against 300 (Predator, Mammoth), 375 (Titan, Avatar, Obelisk), so
it out-ranges every native direct-fire unit; only artillery (Juggernaut 600, Ripple 700, Specter 700) reaches
further. (2) A 60 to 75 radius splash of 400 to 500 per shell lands on whole groups: a Predator column takes 12%
of its health per shell. (3) BLAST bypasses native armor entirely, while the same gun is cut to 25% by imported
armor. (4) It counters Epic armor: MARV R 1.2 to 1.8, because native Epic armor does not list BLAST. (5) Native
cannon tanks hit it at CANNON 80% and ROCKET 65%.

**What limits it.** Speed 35, minimum range 100, ground-only main gun, DPS per $1000 90 to 100, and a one-on-one
loss to Mammoth and Titan at equal spend.

**Counter web.** Nothing in native Firestorm deals a damage family it resists less than CANNON 80% / ROCKET 65%,
so tanks counter it at a discount; cheap fast units out-manoeuvre it. It is a siege / anti-blob tank, not a
duellist, and the data leaves it with no cheap native hard counter other than air (the native Orca / Hammerhead
class, which its cigarette packs can hit).

**Verdict: ROLE CLASH, with OVERPOWERED conditions. Not "too strong" by duel stats; too strong against groups,
Epic armor and at range, because of the missing BLAST rows. Confidence: medium** (splash and kiting not
modelled).

### 4.8 Titan EP1 (`FSC_GDITitan_EP1`), retired

| Item | Value | Source |
|---|---|---|
| Status | **Not in any command set**; `retired_titan_absent_from_global_menus` (229 menus checked), `campaign_local_titans 0`. The 1.12 Titan revision changed the **native** `GDITitan` to $1,600, 6,000 HP, speed 36, range 375, accelerated rail 800 and gate Defensive Uplink | `reports\titan-purifier-112-validation.json`; `GameObject_GDITitan.xml`; `roster.json` `selected_units` (absent) |
| Price / build / HP | $2,400 / 24 s / 9,000 (+1,000 Adaptive Armor) | GO |
| Armor | `FSC_GenericWalkerArmor` (CANNON 100, ROCKET 75, GRENADE 25, GUN 25, BLAST 35, LASER 100) | AT |
| Speed / range | 36 / 375 | GO |
| Weapons | Base: `GDITitanCannon` (the authored 1.12 copy, range 375, 450 CANNON; **not** Resonance's 1,000 + 110) 225 DPS. Researched: `FSC_GDITitan_EP1LaserEmitter` 1,700 LASER radius 15 + 110 BLAST + 350 PIERCE, pre-attack 1.25 s, firing 0.75 s, reload 1.9 s = 2,160 per 3.9 s = 554 DPS, targets ground and air (AIRCRAFT 150%, INFANTRY 75%) | WT |

**Derived.** Power 0.35 / 0.96. R against the 1.12 native Titan 0.67 base / 0.97 researched. Its role is now filled
by the native Titan at $1,600 / 6,000 HP.

**Verdict: RETIRED (no action needed on balance).** If it were re-enabled it would be a ROLE CLASH with the
native Titan. Remaining object and asset files are leftover, not live content.

### 4.9 Arbalest (`FSC_GDIArbalest`), defense

| Item | Value | Source |
|---|---|---|
| Price / build time | $4,000 / 40 s | GO |
| Gate / source | `GameDependency/RequiredObject = GDISpaceCommandUplink` (same prerequisite as the native Ripple Battery); built from the Construction Yard / Crane command sets (`Command_FSC_Construct_GDIArbalest`, type `CONSTRUCTION_YARD_CONSTRUCT`) | GO; `LogicCommandSet_GDIConstructionYardCommandSet`, `GDICraneCommandSet`; `roster.json` `imported_defense_requirements` |
| Health | 17,500 | GO |
| Armor | `FSC_GenericAdvancedDefenseStructureAntiReflectorArmor`: **CANNON 25, ROCKET 15, GRENADE 50, GUN 10**, SNIPER 1, BLAST 60, LASER 35, FORCE 50, REFLECTED 50. Armor-Up set adds CANNON 20, ROCKET 20, GRENADE 20, GUN 5, BLAST 25, LASER 25, plus `FSC_AttributeModifier_GDIArbalestArmorUpBonus` (ARMOR 25%, RATE_OF_FIRE 50%) | AT; AttributeModifier |
| Weapons (two emitters, A and B) | Spiral ray: `FSC_GDIArbalestGravityLaserA/B` range 650 (min 75), 1,500 LASER radius 15 per 12 s each, pre-attack 0.25 s, with a **5 s root** (SPEED 0%, ARMOR 110%) on the target and a 10 s slow (SPEED 50%, ARMOR 105%, radius 80). Heat ray: `..._HeatRayA/B` range 800, 200 LASER radius 35 every 0.5 s (pre-attack 1.0 s), AUTO_HEAL 50% debuff. Both cannot fire while moving; target air, ground, infantry, structures | WT; AttributeModifiers |
| Aura | Armor-Up selection: **ARMOR 50% (halves damage) to allied infantry, aircraft and vehicles within 250**, refresh 0.3 s, duration 0.5 s, excludes itself and structures | `FSC_AttributeModifier_GDIArbalestArmorUpAura`; `Titan_and_Aura_Comparison_1.12.md` |
| Detection | stealth detection | GO |
| Veterancy | one level only | `ExperienceLevelTemplate_GDIArbalestExperienceLevel_1` |

**Derived.** DPS 245 (spiral) or 267 (heat ray), counting both emitters; DPS per $1000 61 to 67 (Ripple 263).
**EHP: CANNON 70,000, ROCKET 116,667, GRENADE 35,000, GUN 175,000** (BLAST 29,167 and LASER 50,000 are not
native damage). Ripple Battery: 20,000 / 30,000 / 15,000 / 60,000. So the Arbalest has **3.5x the Ripple's
cannon EHP and 3.9x its rocket EHP at 1.14x the cost**; in Armor-Up mode with the 25% modifier its effective
CANNON damage taken falls to 5%, i.e. 350,000 EHP.

**Counter web.** It is a support / control structure, not a damage dealer: it is about 4x weaker than a Ripple
Battery per $ in DPS (61 to 67 against 263) at a similar range (650 to 800 against 700), but a 50% damage
reduction aura on every unit within 250 is a force multiplier beyond anything native (the native Multifunction
Upgrade Center armor modifier is ARMOR 85%, `Modifier_MultifunctionUpgradeCenterArmor`). With native cannon / rocket / gun / grenade damage the Arbalest is effectively immune
(the best native family, GRENADE, still takes 50%).

**Verdict: ROLE CLASH, with OVERPOWERED survivability and aura. Confidence: medium** (the aura is data; its AI
use and how far it stacks were not live-tested).

### 4.10 Arbiter (`FSC_GDIArbiter`), defense

| Item | Value | Source |
|---|---|---|
| Price / build time | $3,500 / 35 s | GO |
| Gate / source | Space Command Uplink (`RequiredObject`); Construction Yard / Crane | GO, command sets |
| Health / armor | 15,000; same AntiReflector armor as the Arbalest | GO, AT |
| Weapon | `FSC_GDIArbiterSeismicArtilleryCannon`: range 600, **min 100**, ground, pre-attack 0.75 s, reload 3.0 s, **2,500 CANNON + 1,000 BLAST per shell, radius 80, taper 75% / 25%** (BLAST INFANTRY 50%), suppression 50 | WT, `...Warhead` |
| Effect | Earthquake radiation slow: SPEED 25% for 1.5 s on hit | `FSC_AttributeModifier_GDIArbiterEarthquakeRadiateSlowEffect` |
| Special | EMP resonator ring (`FSC_SpecialPower_GDIArbiterEMPRing`, range 600) | GO |
| Veterancy | one level | |

**Derived.** 3,500 per shell per 3.75 s = **933 DPS to the centre target** (hits everything within 80). Native
armor takes the BLAST at 100%, so the whole 3,500 lands. Equivalent: **one shell is more than a Predator's
3,400 HP.** DPS per $1000 **267 (Ripple 263)**. EHP CANNON 60,000, ROCKET 100,000 (Ripple 20,000 / 30,000), so
**3x the health against the main native families at the same price class**. Range 600 (Ripple 700, Obelisk 375,
Golem 350).

**Counter web.** Native Ripple Battery is the T3 peer: at equal DPS per $ the Arbiter also splashes (radius 80),
slows, and is 3x tougher. Native units cannot hurt it in proportion: a native cannon deals 25% to it and a rocket
15%. Its AntiMask includes airborne targets, so it does not give aircraft a free pass either.

**Verdict: OVERPOWERED, medium to high confidence.**

### 4.11 Avalanche (`FSC_GDIAvalanche`), defense

| Item | Value | Source |
|---|---|---|
| Price / build time | $3,000 / 30 s | GO |
| Gate / source | Space Command Uplink; Construction Yard / Crane | GO |
| Health / armor | 12,500; `FSC_GenericAdvancedDefenseStructureArmor`: CANNON 50, ROCKET 25, GRENADE 50, GUN 10, BLAST 60, LASER 60 | GO, AT |
| Weapon | `FSC_GDIAvalancheGroundShakerArtillery`: range **1,000**, min 250, **ground only**, clip 2, pre-attack 1.0 s, reload 10 s, **1,500 BLAST, radius 175, taper 25%**, projectile speed 100 | WT |
| Effect | Ground Shaker slow SPEED 80% for 4 s, sequential damage 110% for 2 s | `..._GroundShakerSlowEffect`, `..._GroundShakerDMGSequential` |
| Veterancy | one level | |

**Derived.** 273 DPS per target per 11 s cycle, 1,500 to everything near the centre, taper to 25% at radius 175.
Against native vehicles BLAST is 100%: a 1,600 HP Pitbull dies in one volley at the centre, a 3,400 HP Predator
takes 44% of its health. EHP **CANNON 25,000, ROCKET 50,000, GUN 125,000**. DPS per $1000 91. **Range 1,000 is 300
beyond Ripple Battery (700) and beyond every native defense** (Obelisk 375, Golem 350).

**Counter web.** No native ground unit can reach it, since native direct-fire range tops out at 375 and the only
longer ranges are Juggernaut 600, Ripple 700 and Specter 700, all below 1,000. It is ground-only, so aircraft are the only native units that
can approach it without being shelled. Against Resonance vehicle armors the 1,500 BLAST would be taken at 35% to 65%;
against native armors it is taken at 100%.

**Verdict: OVERPOWERED, medium confidence** (artillery accuracy against moving targets was not modelled).

---

## 5. Systemic findings and port-versus-balance flags

1. **The port preserved Resonance numbers exactly.** Cost, build time, HP and weapon damage / reload for all eleven
   units match the original Resonance data (checked against `KWBuild\source\data`). The imbalance is therefore a
   *scale mismatch between two games*, not a transcription error. The only altered weapon: Titan EP1's base cannon
   uses Firestorm's `GDITitanCannon` (450, range 375) instead of Resonance's 1,000 + 110 BLAST (the 1.12 Titan
   revision edited the shared id).
2. **BLAST and LASER are free damage against every native unit** (`matrix.md` key fact 1). In the original
   Resonance, `GenericVehicleArmor` lists BLAST 35% and `GenericLightVehicleArmor` BLAST 65%; the Firestorm
   native armors do not list either, so the same weapons hit native tanks at 100%. Affected imported weapons in
   this lane: Mastodon AssBlaster (400 to 500), Arbiter (1,000 BLAST + 2,500), Avalanche (1,500), Shockwave (65),
   Titan EP1 (110), Arbalest (all LASER). The 35% / 65% resistance was lost by the four vehicles that use native
   armor (Bulldog, Hunter, Sheppard, Wolf), while the six that use `FSC_` armors kept it. Resulting asymmetry:
   Mastodon against a native Mammoth deals 316 DPS; against a Mammoth EP1 it deals 88.
3. **Resonance damage types are impenetrable to natives.** Native weapons use CANNON / ROCKET / GRENADE / GUN
   (plus FLAME, TIBERIUM, MINE). The imported defense armors list FORCE and REFLECTED, which only imported
   weapons deal, and give CANNON 25 / ROCKET 15 / GUN 10 (Arbalest, Arbiter) or 50 / 25 / 10 (Avalanche). Against
   the native Ripple Battery's EHP (20,000 / 30,000 / 15,000 / 60,000 for cannon / rocket / grenade / gun) the
   Arbalest has 3.5x / 3.9x / 2.3x / 2.9x and the Arbiter 3.0x / 3.3x / 2.0x / 2.5x; the Avalanche 1.25x / 1.7x /
   1.7x / 2.1x at a lower price.
4. **Tech gating is flat.** Native heavies sit behind buildings (Armory for Mammoth, Juggernaut, MARV; Advanced Lab
   for Mk2; Command Post for Sonic Tank). All imported vehicles, up to the $3,500 Mastodon, sit behind one $2,000
   player upgrade with no tech building. The defenses use the Space Command Uplink, matching the native Ripple.
5. **Mastodon carries a native-id weapon** (`GDIWatchTowerGun`, 22 GUN, clip 10) where original Resonance's weapon
   of the same id is 15 GUN, clip 8. The shared id means the port runs Firestorm's version. Minor in effect, but
   a port divergence.
6. **Mastodon `PLAYER_UPGRADE` armor was a missing asset in the original;** the port repoints it to the base
   armor. Intentional and correct.
7. **Titan EP1 is retired but its object remains** (`GameObject_GDITitan_EP1.xml`, locomotor, weapons). Not a
   balance defect; flagged for cleanup.
8. **Shot-spacing gaps** (limit 1 above) mean native clip weapons without `FiringDuration` cannot be compared.

---

## 6. Open questions for the owner

1. **Scale target.** Should the imported units be balanced to Firestorm's native numbers (the assumption in this
   audit), or are Resonance's absolute numbers meant to stand as "campaign / Resonance faction" units? The answer
   decides whether the Bulldog and Mammoth EP1 gaps are bugs.
2. **BLAST and LASER.** Do you want to keep BLAST / LASER as damage types no native armor resists (the current
   state), restore Resonance's rows on native armors (affects only imported weapons, since natives deal none), or
   retype the imported weapons into CANNON / GRENADE? The Mastodon, Arbiter and Avalanche verdicts depend entirely
   on this.
3. **Mastodon intent.** Is it a siege / anti-blob tank (current behaviour) or a heavy duellist? The hunch "too
   strong" is a statement about splash, range and Epic-armor performance, not about 1v1.
4. **Tier of the imported heavies.** Is it acceptable that the Mammoth EP1 and Mastodon need only the $2,000
   uplink while native Mammoth / MARV need the Armory and Mk2 the Advanced Lab?
5. **Native Mammoth.** With a Mammoth EP1 at twice its value for 11% more, is the native Mammoth meant to be
   obsolete, or should it change instead?
6. **Defenses.** Are the Arbalest / Arbiter / Avalanche meant to be effectively invulnerable to native units, i.e.
   endgame fortresses built behind a Space Command Uplink, or should native cannons and rockets hurt them? Is the
   Arbalest's 50% damage-reduction aura intended at that price?
7. **Shockwave.** Can the sweep tick rate be live-tested? Without it the verdict stays low-confidence.
8. **Titan EP1.** Confirm it stays retired.
9. **Bulldog's anti-air.** The 150% aircraft scalar on a 4-pellet cannon makes it a 360 DPS AA gun at $800. Is that
   deliberate?

---

## 7. Suggestions (not decisions)

*Everything in this section is a proposal for the owner to accept, reject or reshape. None of it is applied or
assumed. All target numbers were checked with the same model as the survey (section 2); the Power index and the
native reference rows are the yardstick (native references 0.41 to 0.59 base, 0.62 to 0.99 researched). Nothing
below was tested in game.*

**S1. Bulldog (OVERPOWERED, Power 0.82 / 1.46, DPS per $1000 299).**
- Direction: bring it to about Predator parity.
- Option A (cost and damage): price $800 to **$1,000**, pellet damage 180 to **150** (DPS 239 to **199**), researched
  pellet 240 to **200** (DPS 382 to **319**). Result: Power **0.44 / 0.78**, DPS per $1000 199 / 319.
- Option B (damage only): pellet 180 to **130** (DPS **173**), researched 240 to **175** (DPS **279**). Result: Power
  0.59 / 1.07 at $800.
- Independent of A or B: AIRCRAFT scalar 150% to **100%** if the AA role is not wanted (360 to 240 DPS against air).

**S2. Hunter Tank (FINE).** No change. If the owner wants strict Predator parity: speed 90 to 75 (cosmetic effect
on Power).

**S3. Sheppard Tank (FINE at base, lags after the rail research).** Direction: keep base, lift the researched
weapon.
- Option A: railgun damage 600 to **680** (DPS 267 to **302**, Power 0.66 to **0.75**).
- Option B: railgun 600 to **650** and HP 3,900 to **4,100** with cost $1,300 to **$1,250**: Power **0.81**.
- Option C: base cannon 450 to **480** and railgun 600 to **700**: Power 0.48 / **0.77**.
All remain below the researched native Titan and Mammoth (0.99) on purpose, since those cost 1.2x and 2.1x.

**S4. Wolf (FINE).** No change.

**S5. Shockwave (ROLE CLASH, data gap).** No numeric proposal until the sweep tick rate is measured. Direction
only: align price with the Sonic Tank ($1,500 to 1,800) and decide its niche.

**S6. Mammoth Tank EP1 (OVERPOWERED, 1.94x / 1.67x the native Mammoth).** Direction: bring it to about 1.1 to
1.3x a native Mammoth.
- Option A: HP 15,500 to **12,500**, price $3,000 to **$3,300**, damage x **0.85** (cannon 600 to **510**, rail 1,300
  to **1,100**). Result: Power **0.67 / 0.97** against native Mammoth 0.59 / 0.99 (R about 1.1).
- Option B: HP 15,500 to **14,000**, price $3,500, damage x **0.8**. Result: Power **0.63 / 0.91**.
- Option C (keep stats, move the gate): require the Armory, as native Mammoth does, and leave numbers alone.
- Speed 60 to **50** would also bring it nearer the native 45.

**S7. Mastodon (ROLE CLASH; BLAST gap).** Direction depends on question 2.
- If native armors gain BLAST rows (GenericVehicle / GenericHover / Epic 35%, GenericLight 65%), the Mastodon
  becomes weak: R against Mammoth, Titan and Predator falls to **0.33 to 0.47 base / 0.42 to 0.67 researched** and
  against MARV to 0.43 / 0.73. A BLAST bump cannot fix that: parity with the Mammoth (R 1) at BLAST 35% would need
  about **1,400 per shell** (400 to 1,418). It would have to be re-typed (BLAST to CANNON or GRENADE) instead.
- If native armors stay as they are, keep the numbers and shrink the splash: radius 60 to **45**, which cuts the
  splash area by 44% ((45/60)^2). Single-target DPS is unchanged.
- If it is meant as a duellist: range 425 to **375** to match Titan / Obelisk.

**S8. Titan EP1 (retired).** No balance action. Cleanup candidate: remove object and assets, or keep as dormant.

**S9. Arbalest (survivability and aura).** Direction: let native families hurt it and shrink the aura.
- Armor (AntiReflector) CANNON 25 to **50**, ROCKET 15 to **35**, GUN 10 to **25**: EHP CANNON 70,000 to **35,000**,
  ROCKET 116,667 to **50,000**, still 1.75x the Ripple's cannon EHP.
- Aura ARMOR 50% to **75%** (25% damage reduction instead of 50%), or radius 250 to **175**.
- Armor-Up self-modifier ARMOR 25% to **60%**.

**S10. Arbiter (OVERPOWERED).** Same armor change as S9 (CANNON 25 to 50, ROCKET 15 to 35): EHP CANNON 60,000 to
**30,000**, ROCKET 100,000 to **42,857**. Shell 2,500 CANNON + 1,000 BLAST to **1,800 + 700**: per-shell 2,500, so a
Predator (3,400 HP) survives one hit. DPS 933 to **667**, DPS per $1000 **190** (Golem Cannon 190), keeping it
cheaper per $ than Ripple (263) on purpose.

**S11. Avalanche (OVERPOWERED).** Range 1,000 to **800** (still beyond the Ripple's 700), BLAST 1,500 to **1,100**,
radius 175 to **140**, armor CANNON 50 to **60**, ROCKET 25 to **40**.

**S12. Systemic (decides S7, S9 to S11).**
- A. Restore BLAST 35% (vehicles) / 65% (light vehicles) and LASER 100% rows on native armors. Safe for natives'
  own fights (they deal neither), and it only touches imported weapons.
- B. Add Armory / Advanced Lab gates (or an equivalent tier building) to Mammoth EP1, Mastodon and the three
  defenses, so imported heavies do not skip native tech.
- C. Use the Power index and the R duel table in sections 3 and 4 to re-run every proposal after changes; every
  number above was produced by that model.
