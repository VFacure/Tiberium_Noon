# Balance audit, aircraft lane

Scope: the eleven imported (`FSC_`) aircraft: GDI Arcus, Hammerhead_EP1, Hurricane, Orca_EP1, Paladin; Nod
Basilisk, Cobra, Harpy, Salamander, Siren, Viper. Read-only; nothing in the project was edited, built or deployed.
Companion: [`matrix.md`](matrix.md) (armor x damage tables, scalar conventions).

**Structure.** Parts 1-3 are the *survey* (facts, derived stats, comparisons, verdicts). Part 4 holds every
suggestion and is clearly marked: **the owner decides every number; nothing here is applied or assumed accepted.**

**Not covered here.** The owner hunches about Sheppard Tank (too little damage) and Mastodon (too strong) are
ground units in other lanes; see `BALANCE_REPORT.md`.

## Citation key

- `GO:<name>` = `_Build\source\assets\GameObject_<name>.xml` (attributes `BuildCost`, `BuildTime`, `MaxSimultaneousOfType`,
  `ArmorSet`, `LocomotorSet Speed`, `Body/ActiveBody MaxHealth`, `GameDependency`, `WeaponSetUpdate` slots).
- `WT:<name>` = `WeaponTemplate_<name>.xml` (attributes `AttackRange`, `ClipSize`, `FiringDuration`, `ClipReloadTime`,
  `AntiMask`; nuggets `DamageNugget Damage`, `DamageType`, `DamageScalarDetails`). Projectile warheads are separate
  `WeaponTemplate_*Warhead*.xml`, reached through `ProjectileNugget WarheadTemplate`.
- `AT:<name>` = `ArmorTemplate_<name>.xml`. `roster.json` = `_Build\roster.json` (`imported_unit_uplinks`, `uplinks`).
- Native values come from `Firestorm Unpacked\source\streams\StableGameplay` overlaid with the 1.12 declarations in
  `_Build\inputs\firestorm-112-source.pkl`.
- All imported `FSC_` objects are stored without the prefix in file names (`GameObject_GDIArcus.xml` holds `id="FSC_GDIArcus"`).

## Derived-stat definitions

- **raw DPS** = all damage nuggets of the base-ammo weapon in every slot that can hit ground, no armor, no scalars;
  per slot: (nugget damage x ClipSize) / (ClipSize x FiringDuration + ClipReloadTime); `ClipSize=0` guns fire every
  FiringDuration. Shot intervals below one logic frame (1/30 s) are floored to one frame. Native and imported guns
  both use `FiringDuration=0.01s`, so ratios are fair; **absolute gun DPS is an upper bound and was not tested in game.**
- **Sweep lasers** (Arcus, Siren, Basilisk, Viper) deal damage through a per-tick `SweepWeapon`/laser nugget. Tick rate is
  not in the data. Figures assume one tick per logic frame while the beam lives; a slower tick lowers them
  proportionally (Siren's `SweepFXTimeout=0.1s` hints at 10 ticks/s: three times lower).
- **HP/$1k** = MaxHealth / price x 1000. **DPS/$1k** likewise. **EHP** = HP / armor percent for that damage family.
- **CV** (combat value, crude) = EHP vs CANNON x raw DPS / price squared. Native normal-tier aircraft sit at 0.18-0.67; the
  native epic Kodiak at 2.09 (EHP 27,000 at 50% armor). CV is only a sorting aid; it ignores range, speed, role and targeting.

## Part 1 - Survey: summary table

| Unit | Price | HP (armor) | Speed | raw DPS | CV | Verdict | Confidence |
|---|---|---|---|---|---|---|---|
| GDI Arcus | 5,000 | 19,500 (35%) | 50 | 1,714 ground + 7,650 AA | 3.82 | OVERPOWERED, ROLE CLASH (Kodiak) | high |
| GDI Hammerhead_EP1 | 3,000 | 7,500 (65%) | 90 | 1,944 | 2.49 | OVERPOWERED | high |
| GDI Hurricane | 1,500 | 2,800 (100%) | 180 | 1,500 | 1.87 | OVERPOWERED | medium |
| GDI Orca_EP1 | 1,300 | 2,400 (100%) | 160 | 446 | 0.63 | OVERPOWERED (mild) | medium |
| GDI Paladin | 1,800 | 2,500 (100%) | 150 | 308 (423 with refractions) | 0.24-0.33 | FINE (edge of UNDERPOWERED) | medium |
| Nod Basilisk | 3,300 | 8,000 (65%) | 60 | 225 | 0.25 | UNDERPOWERED (damage), ROLE CLASH (Banshee) | medium |
| Nod Cobra | 1,600 | 3,750 (100%) | 160 | 310 (ground only) | 0.45 | FINE | medium |
| Nod Harpy | 1,000 | 2,000 (100%) | 190 | 130 | 0.26 | FINE | low |
| Nod Salamander | 3,000 | 7,500 (65%) | 90 | 558 | 0.72 | OVERPOWERED (mild; armor-driven) | low-medium |
| Nod Siren | 1,800 | 2,600 (100%) | 160 | 441 (laser tick unverified) | 0.35 | FINE | low |
| Nod Viper | 1,300 | 2,200 (100%) | 220 | 500 (laser tick unverified) | 0.65 | OVERPOWERED (mild) | low |

Native reference rows (same method):

| Native | Price | HP | raw DPS | CV | Speed |
|---|---|---|---|---|---|
| GDI Orca | 1,200 | 2,200 | 129 (x1.5 vs vehicles) | 0.20 | 175 |
| GDI Hammerhead | 1,500 | 2,500 | 600 (2 slots x 300) | 0.67 | 160 |
| GDI FireHawk | 1,800 | 2,625 | 548 | 0.44 | 200 |
| NOD Venom | 800 | 1,800 | 160 | 0.45 | 180 |
| NOD Mantis | 1,500 | 1,800 | 275 | 0.22 | 180 |
| NOD Vertigo | 1,600 | 3,000 | 187 (bomb) | 0.22 | 165 |
| NOD Banshee | 2,000 | 4,200 | 350 | 0.37 | 175 |
| GDI Kodiak (epic) | 4,000 | 13,500 (50% armor, EHP 27,000) | 1,241 | 2.09 | 45 |
| Scrin Scourge Gunship | 1,500 | 2,500 | 161 | 0.18 | 90 |

Sources for the native rows: `GameObject/<id>` and its `WeaponTemplate`s in StableGameplay; Kodiak: `GDIKodiak`, `EpicAircraftUnitArmor`.

**Aircraft-wide findings.**

1. **Armor conventions diverge.** Native aircraft: `GenericAircraftArmor` 100% (ceramic upgrade 85%, epic 50%). Imported: unchanged native armor
   (Orca_EP1, Hurricane, Paladin, Harpy, Siren, Viper, Cobra), `FSC_GenericHeavyAircraftArmor` 65% (Hammerhead_EP1, Basilisk, Salamander) or
   `FSC_GDIArcusArmor` 35%. Three different bars for aircraft that cost 1,000-5,000.
2. **LASER and BLAST bypass native armor.** Five of the eleven carry LASER weapons (Arcus, Paladin, Basilisk, Siren, Viper). No native armor template lists
   LASER, so they hit at `Default=100%`, including native epic vehicles that resist CANNON at 30-40% (`GDIEpicVehicleUnitArmor`, `NODEpicVehicleUnitArmor`).
   A 1,000-damage Paladin laser does 1,000 to a Mammoth-class tank; a 1,000-damage native cannon does 400. See `matrix.md` section 1.1.
3. **Multirole targeting.** Every imported aircraft except Cobra (`AntiMask=ANTI_GROUND` only) and Siren's laser can attack air and ground. Native Hammerhead
   is ground-only; native Orca and Mantis are multirole but carry scalars (125-150% vs aircraft, 50% vs infantry).
4. **Imported rockets and guns carry almost no target-class scalars.** The native web is built on them (matrix section 2). Exceptions: Harpy, Siren and
   Salamander rockets carry 150% vs aircraft; Basilisk laser 125% vs infantry / 150% vs aircraft; Viper laser 110% vs structures.
5. **Tech path is cheap.** Imported aircraft are built at the Air Tower / Hangar and by the Support Crawler. The gate is a one-off
   `Upgrade_FSC_GDIOrbitalCommandUplink_Aircraft` / `Upgrade_FSC_NODSubterraneanOperationsUplink_Aircraft` ($2,000, 5 s; `roster.json uplinks`,
   `GO:*` `GameDependency NeededUpgrade`). Native competitors need structures: Kodiak the Space Command Uplink, FireHawk the Armory, Vertigo the Tech Assembly
   Plant, Banshee the Tiberium Liquidation Facility. The imported units skip those prerequisites.

## Part 2 - Survey: per unit

### GDI Arcus (`GO:GDIArcus`)

- **Cost/tech:** BuildCost 5,000, BuildTime 50, `MaxSimultaneousOfType=1`, `ProductionQueueType=AIRCRAFT`, needs `Upgrade_FSC_GDIOrbitalCommandUplink_Aircraft`.
  Sources: Air Tower (`LogicCommandSet_GDIAirTowerCommandSet`) and Support Crawler (`...GDISupportCrawler_StructureAircraftCommandSet`).
- **Body:** ActiveBody MaxHealth 19,500; `MaxHealthUpgrade AddMaxHealth=2500` on the adaptive-armor upgrade; armor `FSC_GDIArcusArmor` CANNON/ROCKET/GRENADE/GUN/BLAST 35%, LASER 50%
  (`AT:GDIArcusArmor`); upgraded `FSC_GDIArcusMirrorPlatingArmor` LASER 25%, REFLECTED 50%. Speed 50 (`FSC_GDIArcusLocomotor`). Vision 425.
- **Weapons:** (all range 425)
  - Laser A and B (`WT:GDIArcusLaserA/B`): `ClipSize 1`, FiringDuration 1 s, reload 3 s; damage via `SweepingLaserState` -> `WT:GDIArcusLaserASweepWeapon` / `...BSweepWeapon`:
    100 LASER, radius 5, 50% vs aircraft; hits air and ground. At one tick per frame 3,000 per beam per 4 s = 1,500 DPS for both.
  - Three AA machine guns (`WT:GDIArcusAntiAirMachineGun`, slots 3-5): 85 GUN, `ClipSize 6`, no reload, `AntiMask` air only. About 2,550 raw DPS each at the frame floor, 7,650 for three.
  - Two missile launchers (`WT:GDIArcusMissileLauncherA/B`, slots 6-7): 8 x 150 ROCKET radius 25 per 11.2 s = 107 DPS each. With `Upgrade_GDIHEAmmo` launcher B warhead is 275 (radius 30).
  - Special `FSC_SpecialPowerGDIArcusLoneHarbinger` (240 s reload, `WT:GDIArcusLoneHarbingerBombWeapon`): 5,000 BLAST + 1,000 CANNON (25% vs structures), radius 225, hits ally/enemy/neutral.
- **Derived:** HP/$1k 3,900 (native normal aircraft 1,200-2,250; Kodiak 3,375 base, 6,750 effective). EHP 55,714 vs CANNON/ROCKET/GUN (Kodiak 27,000). Ground raw DPS <= 1,714 (Kodiak 1,241). CV 3.82 vs Kodiak 2.09.
- **Compared with:** Kodiak (epic air, 4,000, `EpicAircraftUnitArmor`): Arcus is 1.25x the price with 2.1x the EHP and 1.4x the ground DPS at best, plus AA guns the Kodiak matches
  only with its three AA cannons (258 DPS each). Native AA must chew 55,714 EHP: a GDI AA Battery (800, GUN 25, about 720 raw DPS) needs 77 s alone.
- **Counter-web:** native web has no anti-epic-air answer cheaper than the Arcus; native aircraft die to the AA guns in under a second (Orca 2,200 HP / 7,650 DPS = 0.3 s).
  Lone Harbinger BLAST bypasses native armor entirely (100% vs everything): 5,000 kills any native vehicle below 5,000 HP and half a Mammoth Mk2 (22,000).
  The unit breaks the web in both directions.
- **Verdict: OVERPOWERED and ROLE CLASH (replaces Kodiak), high confidence.** Even if every laser tick is 10x slower than assumed, EHP and the AA guns are the outliers.

### GDI Hammerhead_EP1 (`GO:GDIHammerhead_EP1`)

- **Cost/tech:** 3,000, BuildTime 30, no max, Aircraft uplink gate. Native Hammerhead: 1,500 / BuildTime 15 / Air Tower.
- **Body:** 7,500 HP (+1,000 on the armor upgrade), armor `FSC_GenericHeavyAircraftArmor` 65% all, LASER 75%; upgraded `..._GDIMirrorPlating_GDIHammerheadMKII` 80%. Speed 90 (native 160). Vision 310.
- **Weapons:** rockets (`WT:GDIHammerhead_EP1_RocketWeapon`, slot 1, range 300): 8 x 300 ROCKET radius 15 per 5.4 s = 444 DPS (HEATFS 400: 593). Gatling (`WT:GDIHammerhead_EP1_GatlingGun`, slot 2, range 300, min range 75):
  50 GUN per `FiringDuration 0.01s`, 90% vs aircraft; API variant 100 GUN radius 8 (`Upgrade_GDIHEAmmo`). Special `FSC_GDIHammerheadEP1FullSender` +15% rate of fire for 10 s, 60 s reload.
- **Derived:** raw DPS 1,944 (3,592 with HE/API ammo). HP/$1k 2,500. EHP 11,538. CV 2.49.
- **Compared with:** native Hammerhead (1,500, 2,500 HP, two chainguns of 10 GUN x 8 per 0.27 s: 600 raw, ground only): imported has 2x the price, 3x the HP, 4.6x the EHP, 3.2x the DPS
  and anti-air. Native Orca 129 raw. FireHawk 548. With the HE/API ammo upgrade the native chaingun is 900 raw (two slots x 450), so the ratio is 4x.
- **Counter-web:** GUN is the native anti-infantry/anti-air type; vehicles take 25% GUN (`GenericVehicleArmor`), so the gatling is a 375-DPS gun against vehicles and 1,350 against native aircraft. Native AA Battery does
  about 470 DPS to this armor, 16 s per kill.
- **Verdict: OVERPOWERED, high confidence.** Holds even without the gatling: rockets alone are 444 DPS at 11.5k EHP.

### GDI Hurricane (`GO:GDIHurricane`)

- **Cost/tech:** 1,500, BuildTime 15, Aircraft uplink gate.
- **Body:** 2,800 HP (+500 on the armor upgrade), native `GenericAircraftArmor`, speed 180, range 275.
- **Weapons:** two identical turret slots (`WeaponSlotTurret` 1 and 2) each with `WT:GDIHurricaneRotaryCannon`: 25 GUN per `FiringDuration 0.01s`, no clip; API variant 50 GUN radius 5, 75% vs vehicles and aircraft
  (`Upgrade_GDIHEAmmo`, status `WEAPON_UPGRADED_01`). Raw DPS 750 per slot, 1,500 total (3,000 with API).
- **Derived:** HP/$1k 1,867, DPS/$1k 1,000 (native Hammerhead 400, Venom 200). CV 1.87.
- **Compared with:** native Hammerhead (same price, 2,500 HP, 600 raw DPS GUN, ground-only): Hurricane has 2.5x the DPS (3.3x with HE/API ammo), +12% HP and air targeting. Native Venom: 160 DPS at 800. With the HE/API ammo upgrade the native Hammerhead is 900 raw (two slots x 450) against the Hurricane's 3,000: 3.3x.
- **Counter-web:** native aircraft take 100% GUN, so the Hurricane hard-counters native air at 1,500 DPS (an Orca dies in 1.5 s). Against vehicles GUN is 25%: effective 375. It does fit the GUN role
  (anti-air / anti-infantry) but at 2.5-5x the native scale.
- **Verdict: OVERPOWERED, medium confidence** (depends on the 0.01 s fire interval, which native guns share).

### GDI Orca_EP1 (`GO:GDIOrca_EP1`)

- **Cost/tech:** 1,300, BuildTime 13. Native Orca 1,200 / 12.
- **Body:** 2,400 HP (+500 on armor upgrade), native `GenericAircraftArmor`, speed 160 (native 175), range 250 (native 350).
- **Weapon:** `WT:GDIOrcaMKIVRocketWeapon`: 8 x 625 ROCKET radius 15 per 11.2 s = 446 DPS; HEATFS 725 radius 20 (518). No scalars.
- **Derived:** HP/$1k 1,846, CV 0.63.
- **Compared with:** native Orca: 400 ROCKET x 150% vs vehicles = 600 per rocket every 3.1 s = 194 DPS (400 x 125% vs aircraft, x 50% vs infantry). Imported per-rocket damage is similar to native vs vehicles
  (625 vs 600) but the ROF is 2.3x, delivered as an 8-rocket burst then a 10 s reload. Native range 350 vs 250.
- **Verdict: OVERPOWERED (mild), medium confidence.** 2.3x native DPS for +8% price, partly offset by 100 less range and a long reload.

### GDI Paladin (`GO:GDIPaladin`)

- **Cost/tech:** 1,800, BuildTime 18, `GameDependency` uplink.
- **Body:** 2,500 HP (+500), native `GenericAircraftArmor`, speed 150, range 400.
- **Weapon:** `WT:GDIPaladinLaserEmitter` (slot id 5; ids 1-4 absent): 1,000 LASER radius 8 per 3.25 s (FiringDuration 0.5 + reload 2.75) = 308 DPS, plus refraction chain
  (`WT:GDIPaladinLaserRefractionWeaponOne/Two/Three`, 125 LASER each, 110% vs infantry; three bounces = +375 per shot) = about 423 DPS. Anti air and ground. Special: none found.
- **Derived:** HP/$1k 1,389 (lowest of the set), DPS/$1k 171-235, CV 0.24-0.33.
- **Compared with:** FireHawk (1,800, 2,625 HP, 548 raw DPS missiles 850 x 150%, range 450). Paladin is slightly weaker on damage, range 50 shorter, but its laser ignores the native vehicle armor rows
  (GUN/GRENADE 25%, ROCKET 75%) and runs at 100% against native epics.
- **Verdict: FINE, medium confidence;** the least dangerous of the five GDI aircraft.

### Nod Basilisk (`GO:NODBasilisk`)

- **Cost/tech:** 3,300, BuildTime 33, Nod aircraft uplink gate. Speed 60, range 600 (longest air range in the game; native Banshee 525).
- **Body:** 8,000 HP, `FSC_GenericHeavyAircraftArmor` 65% (LASER 75%). EMP resistance and ARMOR 90% via `Upgrade_FSC_NODElectromagneticPlating`.
- **Weapons:** two lasers (`WT:NODBasiliskLaserWeaponA/B`): 900 LASER radius 12, FiringDuration 1 s + reload 7 s = 112.5 DPS each, 225 total; 125% vs infantry, 150% vs aircraft; Millennium Lasers variant 1,000 (250).
- **Derived:** HP/$1k 2,424, EHP 12,308, DPS/$1k 68 (lowest), CV 0.25.
- **Compared with:** Banshee (2,000, 4,200 HP, plasma 700 ROCKET x 165%, range 525, 350 raw DPS). Basilisk costs 1.65x, has 2.9x EHP, 0.64x DPS and +75 range; it fires two 900-damage lasers that
  ignore native armor, a 900-damage laser does 900 to a native epic that resists CANNON at 40%, where a 400-damage native cannon does 160.
- **Verdict: UNDERPOWERED on damage, ROLE CLASH with Banshee, medium-low confidence.** It is a sniper platform; the 8 s cycle and 60 speed make it slow to apply damage, but it is hard to kill.

### Nod Cobra (`GO:NODCobra`)

- **Cost/tech:** 1,600, BuildTime 16, uplink gate; speed 160, range 300; `AntiMask=ANTI_GROUND` only (cannot shoot air).
- **Body:** 3,750 HP, native `GenericAircraftArmor`, +10% armor via EM plating. HP/$1k 2,344 (best normal-tier value).
- **Weapon:** `WT:NODCobraCannon`: 650 CANNON per 2.1 s = 310 DPS; Ignitor rounds variant adds burn 100+75+50 over 3 s (417).
- **Derived:** DPS/$1k 194, CV 0.45.
- **Compared with:** Vertigo (1,600, 3,000 HP, 187 DPS bomb, range 100): Cobra has 25% more HP, 66% more DPS and 200 more range, without a bomb run. CANNON is at 100% vs native vehicles and 150% vs hover
  (`GenericHoverVehicleArmor`), but 30-40% vs epics.
- **Verdict: FINE, medium confidence;** top of the native range.

### Nod Harpy (`GO:NODHarpy`)

- **Cost/tech:** 1,000, BuildTime 10, speed 190, range 250.
- **Body:** 2,000 HP, native `GenericAircraftArmor`. Four experience levels (`ExperienceLevelTemplate_NODHarpy_ExperienceLevel_1-4`; note the extra underscore in the id compared with the other units).
- **Weapon:** `WT:NODHarpyRocketWeapon`: 5 x 150 ROCKET radius 8 per 5.75 s = 130 DPS, 150% vs aircraft (195 vs air); tiber-core variants 250 / 300 / 325 (217-283) via `Upgrade_NODTechCenterTibCoreMissiles`,
  `Upgrade_NODChemicalPlantBlueTibCore`, `Upgrade_FSC_NODRedTiberiumCore`.
- **Derived:** DPS/$1k 130, CV 0.26. Compared with Venom (800, 1,800 HP, 160 DPS GUN): Harpy costs 25% more with 11% more HP and 19% less raw DPS (but it carries a scalar vs aircraft).
- **Verdict: FINE, low confidence** (base ammo weak; fully upgraded it nearly doubles).

### Nod Salamander (`GO:NODSalamander`)

- **Cost/tech:** 3,000, BuildTime 30, speed 90, range 350.
- **Body:** 7,500 HP, `FSC_GenericHeavyAircraftArmor` 65%, EM plating.
- **Weapons:** four turret slots (1-4) each `WT:NODSalamanderRocketPodWeapon`: 3 x 200 ROCKET per 4.3 s = 139.5 DPS per slot, 558 total; 150% vs aircraft (837 vs air); tiber-core tiers 250 / 300 / 325 per rocket (up to 907 total).
- **Derived:** HP/$1k 2,500, EHP 11,538, CV 0.72.
- **Compared with:** Banshee (2,000, 4,200, 350 DPS, range 525) and Vertigo. Salamander is +50% price for 2.7x EHP and 1.6x DPS, 175 less range, half the speed.
- **Verdict: OVERPOWERED (mild), low-medium confidence;** the 65% armor convention is what lifts it, and base-ammo damage is moderate.

### Nod Siren (`GO:NODSiren`)

- **Cost/tech:** 1,800, BuildTime 18, speed 160, range 425.
- **Body:** 2,600 HP, native `GenericAircraftArmor`.
- **Weapons:** laser battery (`WT:NODSirenLaserWeapon`, 3 beams, `AntiMask` ground/structure only): damage is the sweep weapon `WT:NODSirenLaserSweepWeapon` 15 LASER radius 2, 1 s beam, 4 s cycle;
  at one tick per frame 450 per beam per cycle = 337 DPS, at 10 ticks/s 112 DPS; Millennium Lasers variant 25 per tick. Rocket pod (`WT:NODSirenRocketPod`): 4 x 125 ROCKET per 4.8 s = 104 DPS, 150% vs aircraft; tiber tiers up to 220.
- **Derived:** raw DPS 215-441; CV 0.17-0.35 depending on tick rate.
- **Compared with:** Banshee, Vertigo. Plausible as a multi-role gunship.
- **Verdict: FINE, low confidence** (laser tick rate decides it).

### Nod Viper (`GO:NODViper`)

- **Cost/tech:** 1,300, BuildTime 13, speed 220 (fastest in the set), range 350.
- **Body:** 2,200 HP, native `GenericAircraftArmor`.
- **Weapons:** laser emitter (`WT:NODViperLaserEmitter`, `ClipSize 0`, FiringDuration 0, `PreAttackType PER_CLIP`, no move-fire): 15 LASER radius 8 per tick, 110% vs structures. At one tick per frame 450 DPS;
  Millennium variant 30 (900). Thermal projector (`WT:NODViperThermalProjector`): 5 BLAST per 0.1 s = 50 DPS, hits structures too.
- **Derived:** raw DPS 500 (up to 950 upgraded); DPS/$1k 385; CV 0.65.
- **Compared with:** Venom (800, 160 DPS, 180 speed) and Mantis: Viper is 3x Venom's DPS for 1.6x the price and 22% more HP, +40 speed.
- **Verdict: OVERPOWERED (mild), low confidence** (only if the laser ticks every frame).

## Part 3 - Survey: counter web and cross-cutting patterns

**Native counter web (as the data describes it).**

- Infantry/walkers/GUN weapons: 100% vs infantry and aircraft, 25% vs vehicles; anti-air for GDI is the AA Battery (GUN 25 x 8 per 0.28 s, about 720 DPS, 800 price, `GDIAABattery`), the Missile Battery and Kodiak AA cannons.
- Rockets: vehicles 75%, aircraft 100%, infantry 15-25%, with scalars: x1.5-2.5 vs aircraft for dedicated AA (Kodiak AA 250%, Decimator AA 150%, Mantis/Orca 125%).
- Cannons: 100% vs vehicles, 150% vs hover, 30-40% vs epics, 15-20% vs infantry.
- Aircraft: 100% armor, 1,800-4,200 HP, 800-2,000 price; they win by speed and range, die to AA in seconds. Epics (Kodiak, Leviathan) are slow, 13,500 HP, 50% armor, 4,000 price.

**Where imported aircraft sit.**

| Unit | Native counterpart | Fits? |
|---|---|---|
| Orca_EP1, Paladin | Orca, FireHawk | fits the tier; Orca_EP1 runs hot on ROF |
| Cobra, Harpy | Vertigo, Venom | fits |
| Siren, Viper | Venom, Banshee | fits if lasers tick slowly; Viper too fast otherwise |
| Salamander, Basilisk, Hammerhead_EP1 | Banshee, Vertigo, FireHawk | heavy armor (65%) puts them between normal and epic: no native slot for "normal aircraft with 65% armor"; AA does 35% less to them |
| Hurricane | Hammerhead | breaks it: 2.5x DPS, anti-air |
| Arcus | Kodiak | breaks it: 2x EHP, 1.4x DPS, strongest AA, nuke-class special |

**Cross-cutting patterns.**

1. *Resonance health scale is carried into three aircraft*: Arcus 19,500 and Hammerhead_EP1/Salamander/Basilisk 7,500-8,000, against 4,200 for the strongest native non-epic.
2. *Armor tiers 100% / 65% / 35% instead of native 100% / 85% / 50%.*
3. *Damage type mismatch*: LASER/BLAST are absent from native armor, so they behave as unresisted damage against native units while native weapons face resistances (matrix 1.1). The BLAST special on the Arcus and
   the LASER heavy weapons are the sharpest examples.
4. *Gun cadence*: native and imported use sub-frame `FiringDuration` for guns, but imported per-shot damage is 2-5x native (Hammerhead_EP1 50 vs 10, Hurricane 25 vs 10 each slot, Arcus AA 85); `Upgrade_GDIHEAmmo` doubles it again.
5. *Price vs power*: DPS/$1k ranges 68-1,000 imported versus 107-400 native normal tier; HP/$1k 1,389-2,500 imported (3,900 Arcus) versus 1,200-2,250 native.
6. *Tech path*: one $2,000 uplink replaces the tech prerequisites of the native competitors.

**Possible port errors (flagged, not balance choices).**

- Harpy's experience templates are named `NODHarpy_ExperienceLevel_n` (extra underscore) where the other ten use `<Name>ExperienceLevel_n`; harmless if the object references them correctly (not traced).
- Paladin's weapon is in slot id 5; slots 1-4 are empty (probable removed weapons from the Resonance original; the unit may be missing its anti-air or secondary).
- Arcus AA machine gun `ClipSize 6`, `FiringDuration 0`, `ClipReloadTime 0`: a continuous 85-damage stream; likely authored for a visual and unlikely to be intended as 7,650 raw DPS.
- Hurricane and native Hammerhead both define two identical turret slots; the damage figure doubles if both fire independently (assumed here, as for the native unit).
- Hammerhead_EP1's gatling, Hurricane's cannon and the Arcus AA guns inherit `Upgrade_GDIHEAmmo`, a cheap native upgrade that doubles their damage (`StatusBitsUpgrade WEAPON_UPGRADED_01`); the imported units did not get re-priced for it.

## Part 4 - Suggestions (not decisions)

The owner decides every number. These are directions sized to the native scale (normal aircraft CV roughly 0.3-0.7, epic about 2). Nothing below is applied.

| Unit | Direction | Target numbers to consider | Resulting CV |
|---|---|---|---|
| Arcus | cut EHP toward Kodiak, tame AA and laser | HP 19,500 -> 17,500, armor 35% -> 50% (EHP 35,000, Kodiak 27,000); AA MG damage 85 -> 25; sweep laser 100 -> 80; keep missiles; keep price 5,000, keep limit 1 | about 2.0 (Kodiak 2.09) |
| Hammerhead_EP1 | make it a premium multirole, not 4x native | HP 7,500 -> 4,500 on native 100% armor (65% only after the armor upgrade); gatling 50 -> 20 GUN; price 3,000 -> 2,500 | about 0.75 |
| Hurricane | reduce gun damage to native scale | per-slot damage 25 -> 10 (DPS 600, API 1,200); keep price and HP | about 0.75 |
| Orca_EP1 | lower sustained DPS, keep the burst identity | rocket 625 -> 450 (DPS about 320; native effective vs vehicles is 600 so consider 600 with reload 10 -> 14 s); range 250 -> 300 | about 0.45 |
| Paladin | leave, or small buff | optional reload 2.75 -> 2.0 s (DPS 400, about 550 with refractions) | 0.3-0.4 |
| Basilisk | raise damage, accept its slowness | laser 900 -> 1,500 or reload 7 -> 4 s (DPS 225 -> about 400); keep range 600, HP and price | about 0.45 |
| Cobra | no change | price 1,600 stays; optional 1,700 | 0.45 |
| Harpy | no change; add experience levels | copy the ten sibling level templates (thresholds 3x/6x/9x price) | 0.26 |
| Salamander | move to the HP/armor of the Hammerhead MKII convention | HP 7,500 -> 6,000, armor 65% -> 80% (EHP 7,500) | about 0.46 |
| Siren | no change until the laser tick is measured | | 0.17-0.35 |
| Viper | if the laser ticks every frame, halve it | laser 15 -> 8 (DPS about 290 with thermal 50) | about 0.38 |

Cross-cutting options for the owner: (a) one armor ladder for aircraft (for example 100% / 85% / 50% as native); (b) give native armors a LASER and BLAST row (or give imported lasers a native damage type) so
Resonance weapons do not bypass native resistances; (c) require the native structure prerequisites for the stronger imported aircraft instead of only the $2,000 uplink; (d) re-price `Upgrade_GDIHEAmmo` or exclude
imported guns from it.

## Part 5 - Open questions for the owner

1. **Tick rates need a live test:** Arcus, Siren, Viper, Basilisk sweep lasers, and the sub-frame gun cadence. Every raw-DPS figure for those weapons is an upper bound. Which should I treat as ground truth?
2. Is the Arcus meant as an epic summon/limited unit competing with Kodiak, or as a normal purchasable?
3. Should imported aircraft stay multirole (air and ground) where native aircraft are specialists?
4. Is the Resonance health/armor scale (Arcus 19,500, heavies 65%) intended to survive the Firestorm port, or should it be rescaled to native?
5. Are the prices (Hammerhead_EP1 3,000, Basilisk 3,300, Arcus 5,000) your choices or inherited from Resonance?
6. Upgrade gating and costs for the ammo variants, EM plating and mirror plating, and the veterancy bonuses behind `Upgrade_Veterancy_*`, were not traced in this lane; do you want them audited?
7. Cobra cannot attack air while all others can: intended?
