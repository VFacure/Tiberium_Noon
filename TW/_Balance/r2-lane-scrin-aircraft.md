# Round 2 lane, the reviewer: Scrin and aircraft upgrades

**Status: complete for what the data allows.** Sections 1 to 3 are the verified data (first session). Sections 5 to 8 (added in the second session) hold the verdicts, "Roles and mobility" blocks and suggestions, built from sections 1 to 3 and from `BALANCE_REPORT.md`; no new extraction was run, so anything marked "not determined" stayed that way. Nothing in the project was edited. All numbers are read from `_Build\inputs\firestorm-112-source.pkl` plus `_Build\source\assets` (the addon's files override native ones of the same id). DPS uses the audit 1 formula; sweep-laser and sub-frame gun DPS are upper bounds (tick rates unknown, live test needed).

## 1. Corrections to audit 1
- The addon overrides many native objects, command sets and upgrades (154 ids). Always read the addon copy first.
- `Upgrade_GDIHEAmmo` affects only Hammerhead_EP1 and Hurricane among the imported aircraft. It does NOT affect the Arcus AA guns (audit 1 said it did).
- **Mirror plating (`Upgrade_AdaptiveArmor`, GDI Advanced Lab, $3,500, 105 s)** is the aircraft armor upgrade. It adds HP and swaps the armor set:
  - Hammerhead_EP1: +1,000 HP; armor 65% becomes 80% on all families (weaker), LASER stays 75%, plus a 90% damage modifier. EHP vs cannon/rocket/gun goes 11,538 to 11,806 (+2%); vs LASER 10,000 to 12,593.
  - Hurricane, Orca_EP1, Paladin: +500 HP, 90% modifier. The armor set only changes LASER (75%) and REFLECTED (50%).
  - Arcus: +2,500 HP, LASER 50% becomes 25%, no 90% modifier. EHP vs gun 55,714 to 62,857.
  - Native Kodiak gets `AttributeModifier_AdaptiveArmor` (damage taken x80%): EHP 27,000 to 33,750.
- **Overkill ($2,500, 35 s, Advanced Lab):**
  - Hammerhead_EP1 rockets 300 to 400 (DPS 444 to 593).
  - Orca_EP1 rockets 625 to 725 (446 to 518).
  - Arcus launcher B 150 to 275 (missile DPS 214 to 304).
  - Native Kodiak swaps to Thunder cannons: same 400 damage plus splash radius 60 (AA radius 25).
  - Hurricane and Paladin: no effect.
- **Ceramic Armor ($1,500, Armory)** and Thermobaric ($3,500) apply to native Orca, Hammerhead and FireHawk only. The imported aircraft do not use them.
- `Upgrade_GDIAirSupremacy` and `FirehawkStratofighterBooster` change model conditions only; no numeric effect found.
- **Multifunction Upgrade Center** (neutral `SatelliteLaunchFacility`, $1,500): map-wide allied aura, upgrade cost 0, 60 s each. Gives speed x1.15, damage x1.15, damage taken x0.85, plus a ROF aura. It only reaches objects carrying the trigger, which is the imported `FSC_` units including the Scrin imports, never native units. Whether it can be built or captured in play was not checked.
- Nod EM Plating (`Upgrade_FSC_NODElectromagneticPlating`, $3,000, 90 s, Temple): damage taken x0.9, EMP resistance 50%. Imported Nod aircraft only. Native Nod aircraft have no armor upgrade.
- `Upgrade_PurifyingLaser` ($2,500, Temple) improves Basilisk (900 to 1,000 per laser), Siren and Viper lasers.
- The native Mantis is overridden to need the Nod infantry uplink ($2,000). `FSC_NODMantis` is a separate ground Mantis ($1,800, 1,850 HP).

## 2. Aircraft, base to fully upgraded (DPS vs ground, upper bound)
| Unit | Price | Research that applies | HP / EHP vs gun, base to upgraded | DPS base to upgraded |
|---|---|---|---|---|
| Arcus | 5,000 | Adaptive, Overkill | 19,500 / 55,714 to 22,000 / 62,857 | lasers 1,500 (tick unknown) + missiles 214 to 304; AA 7,650 unchanged |
| Hammerhead_EP1 | 3,000 | Adaptive, Overkill, HE | 7,500 / 11,538 to 8,500 / 11,806 | rockets 444 to 593; gatling 1,500 to 3,000 (upper bound) |
| Hurricane | 1,500 | Adaptive, HE | 2,800 to 3,300 (3,667 EHP) | 1,500 to 3,000 (x0.75 vs vehicle and air with API, 2,250) |
| Orca_EP1 | 1,300 | Adaptive, Overkill | 2,400 to 2,900 (3,222 EHP) | 446 to 518 |
| Paladin | 1,800 | Adaptive | 2,500 to 3,000 (3,333 EHP; 4,444 vs laser) | 308 (about 423 with refractions) |
| Basilisk | 3,300 | EM plating, Purifying Laser | 8,000 / 12,308 to 13,675 | 225 to 250 |
| Cobra | 1,600 | EM plating, Firestorm Ignition | 3,750 to 4,167 EHP | 310 to about 385 |
| Harpy | 1,000 | 3 tib-core tiers, EM plating | 2,000 | 130 to 283 |
| Salamander | 3,000 | 3 tib-core tiers, EM plating | 7,500 / 11,538 to 12,820 | 558 to 907 |
| Siren | 1,800 | tib-core, Purifying, EM plating | 2,600 to 2,889 | rockets 104 to 183; lasers 270 to 450 at 1 tick per frame, 90 to 150 at 10 ticks/s |
| Viper | 1,300 | Purifying, Ignition, EM plating | 2,200 to 2,444 | laser 450 to 900 at 1 tick per frame (150 to 300 at 10/s) |

Research building chains (price, time):
- GDI: Advanced Lab $3,000 (needs Armory $4,000, needs Command Post $1,500). Medical Bay $1,200 for HE Ammo ($2,000, 60 s).
- Nod: Temple $3,000 (needs Tech Assembly Plant $4,000, needs Operations Center $1,500). Tib-core missiles $2,500 (TAP), Blue core $3,500 (Liquidation Facility $3,000), Red core $1,500.
- Fully upgrading a GDI heavy aircraft costs about $8,000 of research plus about $7,500 of buildings.

Native peers, base to upgraded:
- Orca 137 (172 thermobaric), HP 2,200 (ceramic 85%).
- Hammerhead about 600 (900 with HE).
- FireHawk missiles 548 (612 thermobaric).
- Venom 160 to 270 (Charged Particle Beam, $1,500).
- Mantis 298 to 372 (tib) to 447 (blue).
- Vertigo 186 to 220 (Ignition).
- Banshee 350 to 400 (blue core).
- Kodiak 428 per ground cannon, EHP 27,000 to 33,750 with Adaptive.
- Leviathan aura: ROF x1.2 and damage taken x0.9 for allies in range 300.

Direction: upgrades widen the imported-versus-native gap. Natives gain roughly +10% to +80% on damage, imported aircraft gain similar amounts on top of a larger base. The Hammerhead_EP1 and Hurricane verdicts stay OVERPOWERED. Orca_EP1 and Salamander rise slightly. Basilisk stays UNDERPOWERED on damage. The Arcus versus Kodiak gap holds: Kodiak with Adaptive reaches EHP 33,750 against the Arcus 62,857.

## 3. Scrin
- Native Scrin roster (addon command sets):
  - Portal: Buzzers, Razor Drones, Assimilator, Shock Trooper, Ravager, Mastermind.
  - Gateway and Warp Chasm: Contaminator, Razorback, Devourer, Corrupter, Stingray, Mechapede, Mobile Warp Beacon, Annihilator Tripod, and the two imports. Warp Chasm also builds Eradicator and Planetary Annihilator.
  - Warp Beacon: Stormrider, Devastator, Planetary Assault Carrier, Conqueror, Razorback Flying, MCV.
  - Neutral Dropship Bay: Hunter, Cultist, Ground Shaker, Guardian, Irradiator, Reaver, Scourge.
- **Imported Scrin units are buildable.** Both sit in the Gateway and Warp Chasm lists. The gate is the Signal Transmitter ($3,000, needs Reactor $4,000, needs Control Center $1,500). Scrin has no $2,000 uplink.
- `FSC_AlienShardWalker`: $900, 2,850 HP, speed 75, range 300.
  - 160 GUN x5 per 0.4 s plus 0.6 s reload, about 307 DPS. Blue Ichor makes it 220 per shot (423).
  - 200% vs aircraft, so about 614 to 846 anti-air. That is 2.5 to 3.5x the native Gun Walker ($700, 2,500 HP, about 160 DPS) and Seeker ($800, 2,100 HP, 160 to 200).
  - Armor `FSC_GenericAlienVehicleArmor` 100/75/25/25, BLAST 45, LASER 90. Native Scrin vehicles use `GenericVehicleArmor` with no LASER or BLAST row.
  - Leaning OVERPOWERED as anti-air and anti-infantry for the price (medium-low confidence; GUN vs vehicle is only 25%).
- `FSC_AlienPhantasm`: $2,400, 7,000 HP, speed 50, range 375. Sweep laser 115, 140 (Planetary Devastation) or 175 (Ion EMP Storm) LASER per tick, beam 1 s per 3.5 s cycle.
  - DPS 986 to 1,500 at 1 tick per frame, 329 to 500 at 10/s, 131 to 200 at 4/s.
  - Native peer: Annihilator Tripod $3,000, 7,500 HP. Verdict not determinable until tick rate is known.
- **Orphans:** `FSC_AlienDominatorRavager` ($5,500, 16,500 HP) and `FSC_AlienDemeterTank` ($1,100) exist in the addon but no command set builds or grants them. Starship and Void Column have no object at all. Eradicator, Photon Cannon, Plasma Missile Battery, Storm Column and Buzzer Hive exist natively and are buildable. Mothership is summoned from the player spellbook (the Signal Transmitter's override dropped `SummonMothership`).
- **Scrin upgrades** (price, time, building):
  - Control Center $1,500 (needs Power Projector, Tiberium Tower):
    - Minor Forcefield $1,500, 45 s: shield pool 1,000 (light units) or 2,000.
    - Shock Pods $1,500.
    - Channeling Network $1,500.
  - Statis Chamber $1,200 (needs Portal):
    - Ichor Plating $1,500, 45 s: +10% HP, infantry.
    - Advanced Articulators $1,500, 45 s: +50% speed, infantry.
    - Blink Pack $1,500.
    - Overlord's Calling $3,000.
  - Reactor $4,000:
    - Reactor Forcefield $3,000, 90 s: shields 2,000 to 3,000 on heavies.
    - Blue Ichor Infusion $4,000, 120 s: about +25% weapon damage (Seeker 80 to 100, Ravager 175 to 200, Eradicator 650 to 750, Photon 30 to 35).
    - Corrosive Ichor $3,000.
    - Ion Shields $2,500.
  - Signal Transmitter $3,000: Planetary Devastation $4,000, Advanced Production $3,000, Overlord's Blessing $2,000.
  - Storm Obelisk $3,000:
    - Ion Storm Armor $3,000: damage taken x0.85 on aircraft.
    - Ion EMP Storm $1,000, Ion Atmosphere $2,000, Ion Retribution $1,500.
  - Warp Beacon $1,000: Traveler Engines $2,000, speed x1.25 on aircraft.
  - Shield armor `ForcefieldFilterDamageArmor` is a base-game asset not in this data, so shield EHP is unquantified.
- Key native Scrin base stats (price, HP, speed, DPS):

  | Unit | Price | HP | Speed | DPS |
  |---|---|---|---|---|
  | Seeker | 800 | 2,100 | 100 | 160 (200) |
  | Stingray | 1,200 | 2,100 | 100 | 666 (1,000 lightning, vs air and infantry) |
  | Corrupter | 1,000 | 3,000 | 60 | 810 (950, range 175) |
  | Devourer | 1,500 | 3,000 | 55 | beam 45 per tick |
  | Annihilator Tripod | 3,000 | 7,500 | 55 | beam 37 per tick |
  | Eradicator | 5,000 | 15,000 | 40 | 1,936 (2,441, range 350) |
  | Planetary Annihilator | 5,000 | 15,000 | 35 | megalaser 3,000 per shot, plus shards |
  | Stormrider | 1,500 | 2,600 | 175 | about 178 + 195 |
  | Devastator | 2,500 | 6,250 | 60 | 540 (570), range 600 |

- Scrin armor rows (`matrix.md` extension):
  - Native armors list no LASER, BLAST or PIERCE, so they take 100% of those. Heavy Scrin units (Eradicator, Planetary Annihilator) use `AlienEpicVehicleUnitArmor` 33/25/12/8.
  - Hexapod, Annihilator and Mothership-class units mostly use `GenericVehicleArmor` or `GenericAircraftArmor`.
  - The Mothership (28,000 HP) uses plain `GenericAircraftArmor`.
  - `AlienBuzzerArmor` 20/25/75/100; `AlienHunterArmor` 15/20/75/75; `AlienRavagerArmor` 15/15/100/50. All three take TIBERIUM 0%.
  - Imported: `FSC_GenericAlienVehicleArmor` 100/75/25/25 with BLAST 45 and LASER 90. `FSC_GenericAlienUnit_ShieldBody` 50/30/15/15 with BLAST 20 and LASER 40. `FSC_AlienDominatorRavagerArmor` 29/23/7/7 with BLAST 10 and LASER 24.
  - Under the LASER/BLAST decision, restoring rows on native armors should include Scrin: the imported Scrin armor already carries a LASER row (90%) that native Scrin lacks.

## 4. Not determined
- Native Scrin air (Stormrider, Devastator, Carrier, Conqueror) fully upgraded rows: only base figures were extracted (table above); upgrade effects are listed by upgrade, not applied per unit.
- Native locomotor data (acceleration, turn rate) is not in the data for most units; mobility below uses speed and locomotor type only.
- Whether the imported Scrin units receive the Scrin research (Blue Ichor, forcefields) was not checked in the objects' upgrade triggers; the Shard Walker's Blue Ichor figure comes from its weapon set upgrade.
- Needs a live test: sweep and laser tick rates, the 0.01 s gun cadence, shield armor behavior, whether the Multifunction Upgrade Center is reachable, and whether AM `ARMOR` modifiers stack multiplicatively with armor sets.

## 5. Verdicts, Base and Fully upgraded (aircraft and Scrin)
Confidence in brackets. "Changed" means the verdict differs from `BALANCE_REPORT.md` (v1). Scrin natives were not in v1 and carry no change flag. Verdicts rest on the eight dimensions in section 6, not on cost-efficiency alone.

| Unit | v1 | Base | Fully upgraded | Changed? | Reason in one line |
|---|---|---|---|---|---|
| Arcus ($5,000, limited epic) | OVERPOWERED, ROLE CLASH | OVERPOWERED vs Kodiak (high) | OVERPOWERED vs Kodiak (high) | no | EHP vs gun 55,714 to 62,857 against the Kodiak's 27,000 to 33,750: lead 2.06x base, 1.86x upgraded. Owner keeps it as is; information only. |
| Hammerhead_EP1 ($3,000) | OVERPOWERED | OVERPOWERED (high) | OVERPOWERED (high) | no | Rockets 444 to 593. Adaptive adds 1,000 HP but moves armor from 65% to 80%, so EHP rises only 2%. Native Hammerhead goes 600 to 900 with HE and gains about 18% EHP from Ceramic. The lead shrinks a little but stays large, with anti-air built in. |
| Hurricane ($1,500) | OVERPOWERED | OVERPOWERED (medium) | OVERPOWERED (medium) | no | Same price as the native Hammerhead; gun DPS 1,500 to 3,000 is an upper bound (tick unknown). |
| Orca_EP1 ($1,300) | OVERPOWERED (mild) | OVERPOWERED, mild (medium) | OVERPOWERED, mild (medium) | no | DPS 446 to 518 (+16%) against native Orca 137 to 172 (+26%); ratio 3.3x to 3.0x. |
| Paladin ($1,800) | FINE | FINE (medium) | FINE (medium) | no | 308 to about 423 with refractions; 3,000 HP with Adaptive. |
| Basilisk ($3,300) | UNDERPOWERED (damage) | UNDERPOWERED (medium) | UNDERPOWERED (medium) | no | 225 to 250 DPS on an 8,000 HP body; Banshee goes 350 to 400 for $1,000 less. |
| Cobra ($1,600) | FINE | FINE (medium) | FINE (medium) | no | 310 to 385 against the Vertigo's 186 to 220 at similar price. |
| Harpy ($1,000) | FINE | FINE (low) | FINE (low) | no | 130 to 283 across three tib-core tiers. |
| Salamander ($3,000) | OVERPOWERED (mild) | OVERPOWERED, mild (medium) | **OVERPOWERED, moderate (medium)** | **yes** | 558 to 907 DPS and EHP 12,820 against the Banshee's 350 to 400: DPS ratio 1.6x base, 2.3x upgraded. |
| Siren ($1,800) | FINE | FINE (low) | FINE (low) | no | Laser tick unknown: 90 to 450 DPS spread. |
| Viper ($1,300) | OVERPOWERED (mild) | not determined | not determined | no | Laser 450 to 900 at one tick per frame, 150 to 300 at 10 ticks a second; Venom is 160 to 270. At 10 a second the Viper equals the Venom and is FINE. Live test. |
| Native Orca, Hammerhead, FireHawk, Venom, Mantis, Vertigo, Banshee, Kodiak | baseline | baseline | baseline | n/a | Natives gain +10% to +80% damage from their upgrades. |
| FSC_AlienShardWalker ($900) | not reviewed | OVERPOWERED vs air and infantry; FINE vs vehicles (medium-low) | OVERPOWERED vs air and infantry (medium-low) | new | 307 GUN DPS (423 with Blue Ichor) against the native Gun Walker's about 160 at $700. GUN is 200% vs aircraft (about 614 to 846 anti-air) and 25% vs vehicles. 2,850 HP against 2,500. Anti-air is 2.5 to 3.5x native Scrin at 1.3x price. |
| FSC_AlienPhantasm ($2,400) | not reviewed | not determined | not determined | new | Sweep laser 115 per tick base, 140 to 175 with two upgrades; 131 to 1,500 DPS depending on tick rate. Native peer Annihilator Tripod $3,000, 7,500 HP. $600 cheaper with 93% of the HP. Live test. |
| Native Scrin (Seeker, Stingray, Corrupter, Devourer, Tripod, Eradicator, Planetary Annihilator, Stormrider, Devastator) | not reviewed | FINE as native baseline (low) | FINE as native baseline (low) | new | Baseline for the two imports. Stingray is a strong anti-air and anti-infantry unit (666 to 1,000 lightning at $1,200); the Eradicator ($5,000, 15,000 HP, 1,936 to 2,441 DPS) is a native epic. |

## 6. Roles and mobility
Each block: role; mobility; evasion and survivability; range; tech and access cost; utility; counters; upgrades.

- **Arcus.** Flying fortress, ground siege plus triple AA. Air, slow and heavy. Survives on 19,500 HP and 35% armor, not on evasion; EHP vs gun 55,714 to 62,857. Needs the $2,000 aircraft uplink and the limited-epic cap (build chain and time not extracted). Utility: 5,000 BLAST special. Natives deal no LASER or BLAST, and native AA is GUN and ROCKET against a 35% armor, so nothing native answers it cheaply. Adaptive (+2,500 HP, laser armor 25%) and Overkill (missile 150 to 275) widen the lead; the Kodiak's Overkill gives splash only. Opposite pulls: the price is high, but little answers it.
- **Hammerhead_EP1.** Premium multirole gunship. Air, medium speed. 7,500 HP at 65% armor; Adaptive swaps armor to 80% and adds 1,000 HP (net +2%, laser 75%). Rockets plus gatling in one body. Access: $2,000 uplink; fully upgraded it needs about $8,000 of research and $7,500 of buildings (Command Post, Armory, Advanced Lab). Counters: heavy AA. Opposite pulls: a heavy research bill against a base that already overshadows the native Hammerhead.
- **Hurricane.** Cheap multirole gun platform. 2,800 HP (3,300 with Adaptive); air, fast. Gun DPS upper bound 1,500 (3,000 with HE). Access: $2,000 uplink plus Medical Bay ($1,200) for HE. Counters: AA and cheap interceptors.
- **Orca_EP1.** Anti-armor light gunship. 2,400 to 2,900 HP; rockets 625 to 725 with Overkill; air. Needs the Advanced Lab for both upgrades. Counters: standard AA.
- **Paladin.** Support and hybrid (refractions). 2,500 to 3,000 HP; weapon sits in slot 5 (port quirk).
- **Basilisk.** Heavy laser striker. 8,000 HP, EHP 12,308 (13,675 upgraded); laser 900 to 1,000. Low total DPS is the weakness. Needs the Nod aircraft uplink, Temple $3,000, EM plating $3,000, Purifying Laser $2,500.
- **Cobra, Harpy, Siren, Viper, Salamander.** Nod aircraft sharing EM plating ($3,000, damage taken x0.9, EMP resistance 50%, Temple) and the tib-core ladder (missiles $2,500, blue core $3,500, red core $1,500). Salamander is the big case: 7,500 HP, and the tiers lift DPS 558 to 907 while the Banshee tops out at 400.
- **Shard Walker.** Anti-air and anti-infantry walker. Walker, speed 75 (the Seeker is 100), so it cannot retreat from vehicles it cannot hurt. 2,850 HP and no inherent evasion; Scrin shields (Minor Forcefield $1,500, pool 1,000; Reactor Forcefield $3,000, 2,000 to 3,000) apply only if the unit carries the trigger (not verified). Range 300; five 160-damage shots per 0.4 s, 0.6 s reload. Access: Signal Transmitter $3,000 plus Reactor $4,000 plus Control Center $1,500 (about $8,500 of buildings), no uplink; unit $900. It arrives later than a Portal unit like the Gun Walker. It beats aircraft (200%) and infantry; it is beaten by vehicles (GUN 25%, about 77 DPS to a tank), cannon and rocket units at range, and the Corrupter. Opposite pulls: the access cost is high and DPS per dollar is high. The verdict stays OVERPOWERED vs air and infantry because no Scrin unit kills air as hard at that price; the tech chain is the offset.
- **Phantasm.** Heavy sweeping-laser walker, area damage. Speed 50 (cannot retreat), 7,000 HP, range 375, beam on for 1 s of a 3.5 s cycle (29% duty cycle, vulnerable between beams). LASER is 100% on native armors today. Same chain as the Shard Walker. Counters: fast units that leave the beam, and cannon and rocket tanks at range. Opposite pulls: cheaper than the Tripod, but slow and gated.

## 7. Scrin imports, orphans and armor
- **The nine Resonance Scrin units audit 1 left out:** Eradicator Hexapod exists natively as Eradicator (Warp Chasm); Photon Cannon, Plasma Missile Battery, Storm Column and Buzzer Hive exist natively and are buildable. Mothership is summoned from the spellbook (the Signal Transmitter's override dropped `SummonMothership`; confirm intent). Dominator Ravager exists in the addon (`FSC_AlienDominatorRavager`, $5,500, 16,500 HP) but nothing builds or grants it: port issue. Starship and Void Column have no object: dropped. `FSC_AlienDemeterTank` ($1,100) is also an orphan.
- **Scrin armor and the LASER/BLAST/PIERCE decision:**
  - Native Scrin units use native armors (`GenericVehicleArmor`, `AlienBuzzer/Hunter/Ravager`, `AlienEpicVehicleUnitArmor` 33/25/12/8) with no LASER, BLAST or PIERCE row, so they take 100% of those. The Shard Walker's `FSC_GenericAlienVehicleArmor` is 100/75/25/25 (the generic vehicle values) plus BLAST 45 and LASER 90. `FSC_AlienDominatorRavagerArmor` is 29/23/7/7.
  - Under the owner's decision, Scrin needs the same restored rows as everyone: `GenericVehicleArmor` and `GenericAircraftArmor` per the table in `DECISIONS.md`, and `AlienEpicVehicleUnitArmor` at 100 for LASER and BLAST (epics stay weak). The Buzzer, Hunter and Ravager armors take TIBERIUM 0% and need their own row choices.
  - Nothing else is needed for Scrin: PIERCE appears on no Scrin armor.
- **Scrin fully upgraded cost.** A heavy needs Blue Ichor $4,000 (120 s) plus Reactor Forcefield $3,000 (90 s) plus buildings (Reactor $4,000, Control Center $1,500): about $7,000 of research and $5,500 of buildings.

## 8. Suggestions (not decisions)
Nothing here is applied. All are sized to Firestorm's scale per the owner's decision.
1. **Salamander** (changed verdict): aim at 1.3x to 1.5x the Banshee's upgraded DPS instead of 2.3x, by trimming the tib-core gains or HP to 6,000 as v1 suggested.
2. **Shard Walker:** lower the AIRCRAFT scalar from 200% toward the native Scrin anti-air class (160 to 200 DPS), or raise the price to $1,100 to $1,200. Either keeps it multirole. Measure the shot tick in game first.
3. **Phantasm:** no number until the sweep tick rate is measured.
4. **Dominator Ravager and Demeter Tank:** decide whether they should be buildable. If not, retire them; if so, give them a producer.
5. **Mothership:** confirm the dropped `SummonMothership` was intentional.
6. **Hammerhead_EP1 armor upgrade:** it adds 1,000 HP and weakens base armor in the same step (net +2% EHP for $3,500). Treat as a data oddity to confirm.
7. The aircraft suggestions in `BALANCE_REPORT.md` section 2.2 stand; upgrades do not change their direction.
8. **Correction to v1:** `Upgrade_GDIHEAmmo` reaches only Hammerhead_EP1 and Hurricane among imported aircraft, not the Arcus.
