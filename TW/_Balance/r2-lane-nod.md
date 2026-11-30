# Round 2, Nod lane: upgrade-aware balance audit

Read-only analysis. Nothing was edited, built, deployed or tested in game. The owner decides every number; nothing
here is applied or assumed accepted. The survey (Parts 1 to 5) comes first. Every suggestion is in the last section,
"Suggestions (not decisions)".

Scope: the eleven imported Nod units and defenses of audit 1, Zone Enforcer and Zone Lancer (upgrade effects only), the
three units audit 1 skipped for this lane (**Indra, Underminer, Widow**), and the native Nod peers with every upgrade.
Companion files: [`BALANCE_REPORT.md`](BALANCE_REPORT.md), [`lane-nod.md`](lane-nod.md) (audit 1),
[`matrix.md`](matrix.md). Numbers are literal file values unless marked *derived*.

## How the numbers were made

- **Same yardsticks as audit 1.** DPS is summed over every weapon slot. Cycle is the audit 1 formula. "DPS" always means
  against a standard native vehicle (`GenericVehicleArmor`) unless a column says otherwise. EHP (effective health) is
  health divided by the armor percentage for the damage family. **Power** = DPS x cannon-EHP / price squared (the Power
  index of the KW maintainer's lane, also the audit 1 CV form). Native baselines are all-slot, as the reconciliation note in
  `BALANCE_REPORT.md` requires. A script read `_Build\source\assets` and `inputs\firestorm-112-source.pkl`, the
  1.12 declarations winning. It reproduces audit 1's Nod numbers. For native Nod units it gives figures 5 to 10% above
  audit 1 for the Flame Tank (234 -> 346 against 216 -> 320) and Stealth Tank (139 -> 250 against 132 -> 237); I use the
  new ones here so both columns come from one run.
- **"Fully upgraded" = every purchasable research that changes the unit's damage, rate of fire, range, health, armor,
  speed, abilities or auras**, using the best weapon variant the status bits select. Research is a *player-wide* bill:
  natives and imports pay the same price for the same upgrade. What differs is **who benefits**. Part 3 lists that.
- **Armor upgrade.** Electromagnetic Plating (`FSC_AttributeModifier_NODEPPlatingArmorEffect`: ARMOR 79.99999%, EMP
  immunity) applies to *every imported Nod vehicle* and to no native one. I include it in Fully upgraded for imports.
- **Neutral Multifunction Upgrade Center.** Every imported vehicle and Templar carries modules that accept the four free
  `Upgrade_MultifunctionUpgradeCenter*` upgrades (damage x1.15, rate of fire x1.15, speed x1.15, armor x0.85, 60 s each,
  cost 0, `GameObject`/`UpgradeTemplate` data). A scan found that **only one native object has them**
  (`SatelliteLaunchFacility`), and none of the native Nod units listed below. This is a map-control bonus, not a
  purchase, so it is **not** in the Fully upgraded column. Where it matters I say so. If a player holds one, imports
  gain about +15% damage and +15% speed and take 15% less damage; natives gain nothing.
- **Not measured:** burn ticks, beam tick rates, projectile travel time and accuracy, anything that needs a live test.
  Part 6 lists what could not be determined.

## Part 1. One-page summary

DPS vs a standard vehicle, whole squad for squads. "Full" = every Nod upgrade above bought (Electromagnetic Plating
counted for imports). EHP is against CANNON. Prices are for the unit only; the research bill and tech chain are in
Parts 3 and 4. "Change" compares with the audit 1 verdict.

| Unit (type, cap) | Price | HP | DPS base -> full | EHP cannon base -> full | Speed | Verdict base | Verdict full | Change vs audit 1 | Conf. |
|---|---|---|---|---|---|---|---|---|---|
| **Eiffel** (import) | 3,000 | 14,000 | 1,247 -> 1,603 (+AA 246 -> 336) | 17,500 -> 21,875 | 65 | OVERPOWERED | OVERPOWERED (mild vs Nod peer) | same; gap to native Avatar shrinks when both are researched | med-high |
| **Flame Tank MK.II** (import) | 1,600 | 4,000 | 1,000 -> 1,875 | 4,000 -> 5,000 | 90 | ROLE CLASH (OVERPOWERED vs vehicles) | ROLE CLASH (strongest) | same, worse | high |
| **Montauk** (import, cap 1) | 5,500 | 19,500 | 1,138 -> 1,345 (+AA 857) | 69,643 -> 87,054 | 38 | OVERPOWERED | OVERPOWERED | same | high |
| **Stealth Tank MK.II** (import) | 2,000 | 3,000 | 353 -> 530 (AA 941 -> 1,412) | 3,000 -> 3,750 | 140 | OVERPOWERED | OVERPOWERED | same | medium |
| **Centurion** (import) | 2,400 | 8,500 | 608 -> 976 | 9,444 -> 11,806 | 40 | FINE | FINE | same | medium |
| **Scorpion Tank MK.II** (import) | 1,200 | 3,500 | 207 -> 284 (AA 311 -> 426) | 3,500 -> 4,375 | 60 | FINE (low side) | FINE (low side) | same | medium |
| **Widow** (import) *new* | 1,800 | 8,000 | 300 -> 367 | 8,000 -> 10,000 | 55 | FINE (high side) | FINE | new | low-med |
| **Underminer** (import) *new* | 2,200 | 9,000 | 274 -> 581 (laser also hits air) | 9,000 -> 11,250 | 45 | FINE (low side) | FINE | new | low |
| **Indra** (import) *new* | 3,000 | 2,800 | 188 -> 208, range 1,000 | 2,800 -> 3,500 | 60 | UNDERPOWERED (damage), unique range | UNDERPOWERED | new | low-med |
| Ignitor (import, cap 2) | 3,500 | 15,000 | 1,577, no upgrade | 60,000 | - | OVERPOWERED | **OVERPOWERED (mild)** | **changed (down)**: a researched Ripple matches its DPS | medium |
| Flame Column (import) | 2,500 | 11,500 | 341 -> 329 (Firestorm Ignition) | 23,000 | - | FINE | FINE (research is a side-grade) | same | low |
| Obelisk of Revelation (import) | 3,000 | 12,500 | 533 -> 583 | 25,000 | - | FINE | FINE | same | medium |
| Trebuchet Battery (import) | 1,500 | 6,000 | 281 -> 369 (AA 375 -> 492) | 8,000 | - | FINE (low side) | FINE (low side) | same | low |
| Templar Squad of 3 (import) | 900 | 1,800 | 450 -> 600 | 36,000 (armor cannon 5%) | 65-70 | FINE | FINE | same | medium |
| Zone Enforcer Squad of 2 | 900 | 850 | 333 -> 697 (GDI HE Ammo $2,000) | 5,666 (cannon 15%) | 55-60 | ROLE CLASH | ROLE CLASH (worse) | same | medium |
| Zone Lancer Squad of 2 | 1,600 | 1,640 | 660, no upgrade effect | - | 55-60 | FINE | FINE | same | low |

Native Nod peers, same method (not imports; the comparison column for everything above):

| Native unit | Price | HP | DPS base -> full | EHP cannon | Speed | Note |
|---|---|---|---|---|---|---|
| Raider Tank | 1,000 | 2,400 | 237 -> 327 | 2,400 | 85 | cannon + laser, two slots; upgrades Firestorm Ignition and Purifying Laser |
| Flame Tank | 1,200 | 3,700 | 234 -> 346 | 3,700 | 75 | GRENADE flame: 25% vs vehicles; **vs infantry 1,406 -> 2,082 (two flamers)**, structures 1,876 -> 2,776 |
| Stealth Tank | 1,600 | 2,000 | 139 -> 250 (AA 1,111 -> 2,000) | 2,000 | 120 | one rocket, Tib Core Missiles + Blue Tib Catalyst |
| Avatar (Purifier Warmech) | 2,500 | 10,800 | 712 -> 2,091 | 10,800 | 50 | **upgrade-dependent**; Beam Cannon $1,400 is bought on the unit; beam tick rate unverified |
| Redeemer (epic, cap 1) | 5,000 | 13,500 | 438 -> 667 | 45,000 | 40 | epic armor cannon 30%, LASER/BLAST 100% |
| Dark Twilight (epic, cap 1) | 5,000 | 11,500 | 248 -> 300, range 525, min 150 | 38,333 | 35 | four artillery cannons |
| Obelisk | 2,700 | 10,000 | 700 -> 910 | 13,333 | - | cannon 75% armor, range 375 |
| Laser Cannon | 1,200 | 5,400 | 133 -> 200 | 7,200 | - | range 350 |
| Cyborg Commando | 2,700 | 7,500 | 667 -> 833 (+flamer 78 -> 117) | 12,500 | 50 | cap 1; heavy cyborg armor 60% |

**How to read the top of the table.** The Eiffel, Flame Tank MK.II, Montauk and Stealth Tank MK.II stay out of line
fully upgraded. The Flame Tank MK.II is the worst: its best upgrade costs $2,500 and buys +875 DPS, the best return of
any Nod research. The three newcomers are not overpowered in raw numbers. The Indra is weak on damage per dollar and
unique on range. The Widow is a cheap, durable and ordinary tank. The Underminer needs a lot of research to look good.

## Part 2. What buying everything does, and who benefits

### 2.1 Nod research, price, time, seller, and the units it touches

Every number is a literal field (`UpgradeTemplate BuildCost`, `BuildTime`). The building that sells it is read from the
`LogicCommandSet` that lists the purchase command (native sets in the 1.12 pickle, imported sets in
`source\assets\LogicCommandSet_*.xml`).

| Research | Price | Time | Sold at | Units it changes (this lane) |
|---|---|---|---|---|
| Subterranean Ops Uplink Vehicle / Infantry / Aircraft | 2,000 each | 5 s | Nod command sets (Hand of Nod, Temple, Liquidation Facility, crawlers) | The gate for every imported vehicle, Indra/Underminer (infantry uplink!) and Templar. **No stat effect.** |
| Purifying Laser | 2,500 | 35 s | Tech Assembly Plant (native set) and Temple (imported set) | Imports: Eiffel chest laser (+37%), Scorpion MK.II (+37%), Montauk lasers (+18%), Widow (+22%), Underminer laser (+34%), Obelisk of Revelation (+9%), Templar (+33%). Natives: Raider laser (+50%), Avatar, Obelisk, Laser Cannon, Beam Cannon, Spider drone. |
| Electromagnetic Plating | 3,000 | 90 s | Temple | **Imports only**: armor x0.8 (all damage -20%, i.e. EHP x1.25) and EMP immunity on Centurion, Eiffel, Flame Tank MK.II, Scorpion MK.II, Stealth Tank MK.II, Montauk, Widow, Indra, Underminer. No native unit has the hook. |
| Firestorm Ignition | 3,500 | 105 s | Tech Assembly Plant | Imports: Indra (1,800 -> 2,000), Flame Column (range 675 -> 600, 7.0 s cycle, bigger radius), crawler flame. Natives: Raider cannon (+25%), Pummeler (+25%), Avenger, Leviathan (+25%), Specter. |
| Tiberium Core Missiles | 2,500 | 75 s | Tech Assembly Plant | Stealth Tank MK.II 250 -> 300 per rocket; Underminer rockets 50 -> 100; Trebuchet 400 -> 450; Support Crawler. Natives: Stealth Tank, Attack Bike, Militant Rocket squad, Rocket Bunker, Redeemer rocket pod. |
| Blue Tiberium Core (Chemical Plant core) | 3,500 | 105 s | Tiberium Liquidation Facility | Stealth Tank MK.II -> 350; Underminer -> 150; Trebuchet -> 500; Support Crawler. Natives: Dark Twilight, Toxin Tank, Cyborg Commando, Tiberium Trooper. |
| Blue Tiberium Catalyst | 2,500 | 75 s | Tiberium Liquidation Facility | **Eiffel plasma blasters 725 -> 925 per shot (+28%)**. Natives: Stealth Tank (with Tib Core), Rocket Bunker, Attack Bike, Redeemer rocket pod. |
| Red Tiberium Core | 1,500 | 45 s | Tiberium Liquidation Facility (imported set) | **Imports only**: Stealth Tank MK.II -> 375 per rocket, Underminer -> 175, Trebuchet -> 525, Support Crawler. No native hook. |
| Purifying Flame | 2,500 | 75 s | Black Hand Secret Shrine | Flame Tank MK.II 80 -> 150 BLAST per shot (+88%). Natives: Flame Tank (+47%), Avatar flamer, Black Hand, Cyborg Commando flamer. |
| Charged Particle Beam | 1,500 | 45 s | Black Hand Secret Shrine | **Centurion 1,215 -> 2,000 per shot (+61% DPS)**; the unit sets two status bits at once, so the 1,800 tier is skipped (audit 1 port flag). Natives: Cyborg infantry, Scorpion Buggy, Shredder Turret. |
| Cybernetic Augmentation | 3,000 | 90 s | Temple (native set) and Hand of Nod (imported set) | Infantry only: speed x1.15 and armor x0.85 (`AttributeModifier_CyberneticAugmentation`). Natives: Black Hand, Tiberium Trooper, Militant Rocket, Commando. **No imported Nod unit.** |
| Tiberium Infusion | 1,500 | 45 s | seller not found in the sets I read | Health x1.1, speed x1.25 (`FSC_AttributeModifier_NODTiberiumInfusion`) on Black Hand, Trooper, Militant Rocket, Commando. **Not the Templar**, despite its armor name. |
| Stealth Generator / Quad Turrets / Disruption Modules | 1,500 / 2,000 / 1,500 | 45 / 60 / 45 s | Hangar / Operations Center / Temple | Natives and structures; no imported unit in this lane responds (Stealth Generator: every Nod vehicle has a `StealthUpgrade` hook on `Upgrade_CloakingFieldInvisibility`, which the Tech Assembly Plant grants; I did not trace the trigger). |
| Weaponized Crawlers (Defensive / Offensive / Support) | 1,500 for the first, 2,000 each after | 20-25 s | crawler command sets | Crawlers only: three crawler tiers adding +1,000 and +1,500 max health, new weapons and attribute modifiers. Not covered further. |
| Avatar unit upgrades | Beam Cannon 1,400; Energy Shield 1,200; Invisibility 800; Web Launcher 1,000 | 10 s | on the Avatar | Native-only, cheap, per unit. The Avatar's full figure depends on the Beam Cannon. |
| Multifunction Upgrade Center x4 | 0 | 60 s each | a neutral map building | Imports only (see method). |

Total price of the Nod research that changes a Nod unit in my lane (Purifying Laser, EM Plating, Firestorm Ignition,
Tib Core Missiles, Blue Tib Core, Blue Tib Catalyst, Red Tib Core, Purifying Flame, Charged Particle Beam, Cybernetic
Augmentation): about **$26,000**, plus $6,000 for the three uplinks. In serial research time that is about 740 s, but
it is spread over five buildings, so wall-clock is the longest queue.

### 2.2 Who gets the best return on a research dollar (extra DPS per $1,000 of the research that buys it)

| Unit and research | Extra DPS | Research price | DPS per $1,000 |
|---|---|---|---|
| Flame Tank MK.II, Purifying Flame | +875 | 2,500 | **350** |
| Centurion, Charged Particle Beam | +368 | 1,500 | 245 |
| Eiffel, Blue Tiberium Catalyst | +308 | 2,500 | 123 |
| Native Avatar, Beam Cannon | +1,143 (beam tick unverified) | 1,400 | 816 (low confidence) |
| Montauk, Purifying Laser | +207 | 2,500 | 83 |
| Native Raider, Purifying Laser + Firestorm Ignition | +90 | 6,000 | 15 |
| Stealth Tank MK.II, all three Tib cores | +177 | 7,500 | 24 |
| Underminer, laser and cores | +307 | 10,000 | 31 |
| Widow, Purifying Laser | +67 | 2,500 | 27 |
| Indra, Firestorm Ignition | +20 | 3,500 | 6 |

Three conclusions. (1) The Flame Tank MK.II is the one imported unit whose single cheapest upgrade nearly doubles it.
(2) The Stealth Tank MK.II, Widow, Indra and Underminer pay badly for their research, so audit 1's base verdicts
barely move when upgrades are added. (3) The native Avatar, not any import, has the largest research return in the
Nod roster, and it is cheap to buy because its upgrades are bought on the unit.

## Part 3. Tech and access: what it takes to field each unit

All prices and times from `BuildCost` and `BuildTime`; energy is `EnergyProduction` (Power Plant +20). The imported
vehicles are all sold from the Warmech Facility, the **Drop Zone** ($2,000), the deployed Offensive Crawler and the
Support Crawler; none needs the Tech Assembly Plant unless it goes through the Warmech Facility.

| Target | Chain (price) | Total buildings + uplink | Build time, serial |
|---|---|---|---|
| Native Raider / Scorpion Buggy / Attack Bike | Power Plant 700 + Hand of Nod or Ops Center chain | Raider has no dependency of its own (producer not read); Flame Tank needs Operations Center | - |
| Native Flame Tank | Power Plant 700 + Refinery 2,500 + Operations Center 1,500 | **$4,700** | 47 s |
| Native Avatar / Redeemer / Specter | above + Tech Assembly Plant 4,000 (+ Warmech Facility 3,000 for the warmech) | **$8,700 to $11,700** | 87-117 s |
| Imported vehicle via **Drop Zone** | Power Plant 700 + Refinery 2,500 + Drop Zone 2,000 + Vehicle Uplink 2,000 | **$7,200** | 57 s |
| Imported vehicle via Warmech Facility | $8,700 chain + Warmech 3,000 + Uplink 2,000 | $13,700 | 117 s |
| Indra / Underminer | CDM Tower 1,500 (no dependency found) + Infantry Uplink 2,000 | **$3,500** | 20 s |
| Templar Squad | Power Plant 700 + Hand of Nod 600 + Infantry Uplink 2,000 | **$3,300** | 18 s |
| Imported defenses (Flame Column, Ignitor, Obelisk of Rev., Trebuchet) | $4,700 chain + Tech Assembly Plant 4,000 + Liquidation Facility 3,000 | **$11,700** | 117 s |
| Native Obelisk / Incinerator | Tech Assembly Plant ($8,700) / + Liquidation Facility ($11,700) | | |

Production limits and power: Montauk cap 1; Ignitor cap 2; native Redeemer, Dark Twilight, Cyborg Commando cap 1.
Energy use of the chain buildings: Hand of Nod -7, Operations Center -10, Tech Assembly Plant -12, Temple -15,
Liquidation Facility -15, Warmech Facility -10, Drop Zone -8, Refinery -15, against +20 per Power Plant.
Build times per unit: 1 second per $100 of price for every unit in this lane (a Centurion takes 24 s).

**Reading it.** The $2,000 uplink really is the gate for imports, as the owner decided. The point the lane adds is
timing: the cheapest imported heavy (a Centurion, Eiffel or Flame Tank MK.II) is reachable at about $7,200 of
infrastructure and under a minute of serial building, because the Drop Zone needs only a Power Plant and Refinery.
The native Avatar needs the Tech Assembly Plant, a $4,000 building that gates all native heavy Nod tech. So the imports
reach heavy armor roughly **$1,500 to $4,500 earlier** than the native equivalent and skip the building that every
native Nod upgrade is sold from. The owner has decided not to add gates; this is only the measured gap.

## Part 4. Per-unit survey

Format: **Base and Fully upgraded figures**, the verdict for each, then **Roles and mobility** in plain words. Citation
`GO:` = `GameObject`, `WT:` = `WeaponTemplate`, `AT:` = `ArmorTemplate`.

### 4.1 Eiffel (`FSC_NODEiffel`), OVERPOWERED base and full

- **Base.** $3,000, 14,000 HP, armor cannon 80 / laser 80 / blast 25 / gun 15 (`AT:FSC_GenericWalkerArmor_Superheavy`).
  Four plasma blasters (725 per shot, range 375, 2.6 s, ground and structures) = 1,116 DPS, plus a chest laser (131 vs
  vehicle, 246 vs air) = **1,247 DPS**.
- **Fully upgraded.** Blue Tiberium Catalyst ($2,500): blasters 925 -> 1,424 DPS. Purifying Laser ($2,500): chest laser
  179 vs vehicle, 336 vs air. Electromagnetic Plating ($3,000): EHP x1.25. Result **1,603 DPS (+AA 336)**, cannon EHP
  21,875, laser EHP 21,875, blast 70,000. Research $8,000, unit plus research $11,000.
- **Against natives.** Mammoth (GDI): 533 -> 900 DPS, 11,500 HP, speed 45, $2,700. **Native Nod peer is the Avatar:**
  712 -> 2,091 DPS, 10,800 HP, speed 50, $2,500, bought up with $1,400 on the unit. Base: Eiffel has 1.75x the Avatar's
  DPS and 1.6x its cannon EHP for 1.2x the price. Fully upgraded: the Avatar's *damage* (flamer range 150, beam range
  375) is above the Eiffel's, while the Eiffel keeps 2x the EHP, range 375, fire on the move and the AA laser.
- **Roles and mobility.**
  - *Mobility:* tracked walker, speed 65, turn 3 s, can reverse, climbs normal ground; the fastest heavy Nod walker
    (Avatar 50, Centurion 40, Montauk 38).
  - *Evasion/survivability:* armor takes gun, flame and blast at 15 to 25%, so infantry and flame tanks barely hurt it;
    weak to cannon (80%) and laser (80%). No stealth, no self-repair read.
  - *Range/engagement:* range 375 against Raider 275, Predator 275, Mammoth about 350, so it out-ranges most native
    tanks and **fires while moving**, which makes kiting it hard.
  - *Role:* all-round heavy tank with built-in anti-air; overlaps the epic tier on damage.
  - *Tech/access:* $7,200 chain via Drop Zone plus unit; $5,000 in Nod research to reach the 1,603 figure (Eiffel gains
    nothing from Red Tiberium Core or Cybernetic Augmentation).
  - *Utility:* anti-air chest laser, no detection.
  - *Counters/synergies:* counters infantry, light vehicles, structures; beaten by cannon-heavy epics, native
    Redeemer/Avatar lasers (100% on natives) and anything that out-ranges it (Ripple, Indra, Dark Twilight).
  - *Opposing dimensions:* strong damage and durability, middling range (375). Nothing pulls the other way, so OVERPOWERED stays.
- **Port flag:** none new.

### 4.2 Flame Tank MK.II (`FSC_NODFlameTank_EP1`), ROLE CLASH base and full

- **Base.** $1,600, 4,000 HP, native `GenericVehicleArmor`, speed 90. Two flamers (80 BLAST per shot, range 150, fires
  on the move) = **1,000 DPS vs vehicles**, 500 vs infantry, 1,080 vs structures.
- **Fully upgraded.** Purifying Flame ($2,500): 150 BLAST per shot = **1,875 DPS vs vehicles**, 938 vs infantry, 2,362
  vs structures. EM Plating: EHP 5,000. Research $5,500, unit plus research $7,100 (if bought together). Purifying
  Flame alone $4,100.
- **Native Flame Tank** (`NODFlameTank`): $1,200, 3,700 HP, speed 75. GRENADE flame: 234 -> 346 vs vehicles, 1,406 ->
  2,082 vs infantry, 1,876 -> 2,776 vs structures. The imported flamer does **4.3 to 5.4x the native flamer to
  vehicles** and about 0.36 to 0.45x to infantry (audit 1 correct on cause: BLAST against native armor that lists no
  BLAST row, so vehicles take 100%).
- **Roles and mobility.**
  - *Mobility:* tracked, speed 90 (Raider 85, Flame Tank native 75, Stealth native 120). Can reverse.
  - *Evasion/survivability:* none beyond health; EHP 4,000 is the lowest of the Nod heavy roster per dollar of damage.
    Vulnerable to anything with range.
  - *Range/engagement:* range 150 only. This is its one brake; it must close to flamer range against Raider (275),
    Obelisk (375), Redeemer (375). Fires on the move, so it can run in under fire, and speed 90 closes quickly.
  - *Role:* nominally a flamer (anti-infantry, anti-structure). In fact the best anti-vehicle DPS per dollar in the
    Nod roster (625 -> 1,172 per $1,000 against the native Flame Tank's 195 -> 288).
  - *Tech/access:* $7,200 chain plus unit; Purifying Flame at the Secret Shrine ($1,500 + Hand of Nod $600).
  - *Counters:* anything long range (Raider, Obelisk, artillery), and imported walkers (BLAST 25%).
    It *loses* to massed guns less than natives do because its armor is native vehicle armor, same as the Raider.
  - *Opposing dimensions:* huge damage per dollar against a tiny range and a fragile hull. Range kiting is the honest
    answer, so the unit is a high-risk hard counter, not an ungated all-rounder. The **role clash** (anti-tank instead
    of anti-infantry) is the real problem, as audit 1 said.
- **Port flag:** BLAST damage on a flame is a carried-over Resonance assumption (audit 1).

### 4.3 Montauk (`FSC_NODMontauk`), OVERPOWERED base and full

- **Base.** $5,500, cap 1, 19,500 HP, `AT:FSC_NODMontaukArmor` cannon 28 / rocket 20 / gun 5 / blast 7 / laser 30.
  Six ground lasers (550 LASER, range 350, no fire on the move) = **1,138 DPS**; one AA laser (900 per 1.05 s, air only)
  = 857 DPS.
- **Fully upgraded.** Purifying Laser ($2,500): ground lasers 650 -> **1,345 DPS**. EM Plating: x1.25 EHP. EHP cannon
  87,054, laser 81,250, blast 348,214. The unit also has an `_SPUltimateDefence` armor under a player power (cannon 22,
  rocket 10), not counted. Research $5,500, unit plus research $11,000.
- **Natives at the same price.** Mammoth Walker MK.II: 22,000 HP, cannon 40, laser/blast 100, speed 25, 1,018 -> 1,288
  DPS, EHP 55,000. Redeemer: 13,500 HP, cannon 30, **laser/blast 100**, speed 40, 438 -> 667 DPS, EHP 45,000. Dark
  Twilight: 11,500 HP, speed 35, 248 -> 300.
- **Roles and mobility.**
  - *Mobility:* slowest heavy (38), turn 6 s, cannot reverse; a base-defense or push piece, not a flanker.
  - *Evasion/survivability:* **the only epic with no weak damage family** (laser 30%, blast 7%). Natives are built
    to fall to laser and blast at 100%; this one takes 30% and 7%, so every Nod and GDI answer to epics is blunted.
  - *Range/engagement:* range 350, does not fire on the move, no minimum range.
  - *Role:* siege-tank plus anti-air. Its AA laser makes it a ground and air killer in one hull, the multirole the
    owner said to keep.
  - *Tech/access:* $7,200 chain, cap 1 and $5,500 make it a late unit; cap 1 is its only limit.
  - *Counters:* only massed cannon with range, long-range artillery, and being out-flanked at speed 38. Cannon at 28%
    means native tanks do under a third of listed damage.
  - *Opposing dimensions:* slow and capped on one side, unresisted by any answer on the other. Armor wins.
- **Port flag:** the "no weak family" armor.

### 4.4 Stealth Tank MK.II (`FSC_NODStealthTank_EP1`), OVERPOWERED base and full

- **Base.** $2,000, 3,000 HP, `GenericVehicleArmor`, speed 140 (cloaked, 30% opacity, breaks when firing).
  Two rocket slots, clip 4 per 4.25 s, 250 ROCKET each, range 300 = **353 DPS vs vehicle**, 941 vs air.
- **Fully upgraded.** Tib Core Missiles ($2,500) 300, Blue Tib Core ($3,500) 350, Red Tib Core ($1,500) 375 per
  rocket = **530 DPS**, 1,412 vs air. EM Plating: EHP 3,750. Research $10,500; **the three cores alone are $7,500 for +50%.**
- **Native Stealth Tank** (`NODStealthTank`): $1,600, 2,000 HP, speed 120, 139 -> 250 vs vehicle, 1,111 -> 2,000 vs air.
  Imported is 2.1 to 2.5x the DPS to vehicles, 1.5x HP, 1.17x speed for 1.25x price, but only 0.85 to 0.7x the native's
  anti-air.
- **Roles and mobility.**
  - *Mobility:* fastest tank in the roster after the Attack Bike (160); speed 140.
  - *Evasion:* cloaked, only detected by detectors; breaks on fire and when badly damaged.
  - *Range:* 300, rocket projectiles, ground and air.
  - *Role:* harasser and flanker with anti-air; overlaps the native Stealth Tank and Attack Bike.
  - *Tech:* $7,200 chain; cheap research return (24 DPS per $1,000).
  - *Counters:* detectors and anything fast; ROCKET armor 75% on vehicles.
  - *Opposing dimensions:* fragile (3,000 HP) but invisible and fast. The upgrades do little per dollar, so the unit
    is balanced by hull weakness; the 2x damage over native stays a flag.

### 4.5 Centurion (`FSC_NODCenturion`), FINE base and full

- **Base.** $2,400, 8,500 HP, `AT:GenericWalkerArmor_NODCenturion` (cannon 90, rocket 65, grenade/gun 15, blast 25,
  laser 90), speed 40. Cannon 1,150 CANNON + 65 BLAST, range 375, 2.0 s = **608 DPS**, hits air.
- **Fully upgraded.** Charged Particle Beam ($1,500): 2,000 per shot, range 350 = **976 DPS**. EM Plating: cannon EHP
  11,806. Research $4,500, unit plus research $6,900.
- **Natives.** Mammoth 533 -> 900 for $2,700 (and an Armory). Avatar 712 -> 2,091 for $2,500. Colossus 214 -> 456.
  Compared with the Avatar the Centurion is a durable, ordinary gun platform.
- **Roles and mobility.** Speed 40 (slowest heavy tank besides Montauk), turn 1.5 s, no reverse. Armor resists guns and
  flames (15%) and blast (25%). Role: line tank and anti-air gun; does not fire on the move. Counters: cannon, lasers
  (90%), range. **Opposing dimensions:** none; it is the baseline. EM Plating is poor value on it (+25% EHP for $3,000).

### 4.6 Scorpion Tank MK.II (`FSC_NODScorpionTank_EP1`), FINE (low side) base and full

- **Base.** $1,200, 3,500 HP, speed 60, laser 570 LASER range 325, fires on the move, hits air = **207 DPS** (311 vs air).
- **Fully upgraded.** Purifying Laser ($2,500): 710 = 284 DPS (426 vs air). EM Plating: EHP 4,375.
- **Native Raider:** $1,000, 2,400 HP, speed 85, 237 -> 327 DPS with Firestorm Ignition and Purifying Laser, ground
  only. The Scorpion MK.II is 46% tougher, hits air, but is 29% slower and about 13% below the Raider's DPS.
- **Roles and mobility.** Light-medium support tank with anti-air; the only unit here whose *upgrades matter less than
  its air role*. Nothing breaks. Slightly weak on damage, fair on price.

### 4.7 Widow (`FSC_NODWidow`), FINE (high side), new

- **Base.** $1,800, 8,000 HP, native `GenericVehicleArmor` (**cannon 100%, laser 100%, blast 100%** on natives, native
  rule), speed 55. Laser 900 per 3.0 s (1 s pre-attack, 1 s fire, 2 s reload), range 375, ground only, **does not fire
  on the move** = **300 DPS**, 150 vs infantry, 338 vs structures.
- **Fully upgraded.** Purifying Laser ($2,500): 1,100 = **367 DPS**. EM Plating ($3,000): EHP 10,000.
  Gate: Vehicle Uplink ($2,000). Special power `MoveToPositionAndEvacuate` (a transport-style evacuation, not
  analysed). Research $5,500.
- **Natives.** Colossus ($2,000, 9,500 HP, 214 -> 456), Raider, Mammoth. The Widow is the cheapest 8,000-HP unit in the
  roster at $1,800: HP per $1,000 4,444 against Mammoth 4,259, Colossus 4,750. Power (DPS x EHP / price squared) base
  0.74 against Raider 0.57, Predator 0.56, Mammoth 0.84. It is a mild overperformer on health per dollar, not a break.
- **Roles and mobility.** Tracked, speed 55, can reverse. Armor is plain vehicle armor, so on this side it takes
  native flame/gun at 25%. Role: cheap assault tank with range above the Raider. Counters: native tanks beat it on
  numbers; it is easily out-flanked. **Opposing dimensions:** high EHP for the price against low DPS and no fire on the
  move. The two cancel; FINE.

### 4.8 Underminer (`FSC_NODUnderminer`), FINE (low side), new, low confidence

- **Base.** $2,200, 9,000 HP, `AT:FSC_GenericVehicleArmor_NODUnderminer` (cannon 100, rocket 75, grenade/gun 25,
  **blast 35, laser 100**), speed 45. Main laser 1,500 per 8.6 s, range 500, hits ground, **air and infantry**,
  fires on the move = 174 vs vehicle, **192 vs air**, plus four rocket pods (50 per rocket, clip 6, 9.1 s) = **274 DPS** base.
- **Fully upgraded.** Purifying Laser ($2,500) 2,000 = 233 DPS. The three Tiberium cores (Tib $2,500, Blue $3,500, Red
  $1,500): rockets 175 each -> 348 DPS across four pods. Total **581 DPS**. EM Plating: EHP 11,250. Research $13,000.
- **Roles and mobility.** Tracked, speed 45. It sits behind the infantry uplink and the CDM Tower, so it is reachable at
  about $3,500 of infrastructure, the cheapest route to a 9,000-HP unit. Role: durable all-round support gun that also
  hits air. Armor listing makes it **weak to laser (100%)** and very resistant to blast (35%). Counters: Nod and GDI
  lasers; its own rockets are the only meaningful upgrade target. **Opposing dimensions:** durable and cheap to reach,
  but the damage per research dollar (31 per $1,000) is among the worst in the roster.
- **Port flag:** the *infantry* uplink gates a vehicle (`Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry`); likely
  intentional (CDM Tower is an infantry-side producer) but worth confirming.

### 4.9 Indra (`FSC_NODIndra`), UNDERPOWERED (damage), unique range, new, low-med confidence

- **Base.** $3,000, 2,800 HP, vehicle armor, speed 60. **Must be deployed to fire** (`RequiredFiringObjectStatus
  DEPLOYED`). Electrical Lasso 1,800 BLAST radius 65, range **1,000**, minimum 400, 9.6 s cycle = **188 DPS**.
- **Fully upgraded.** Firestorm Ignition ($3,500): 2,000 = 208 DPS. EM Plating: EHP 3,500. DPS per $1,000: 63 -> 69,
  against 165 to 625 for every other Nod ground unit and defense.
- **Natives.** Specter Artillery ($1,500, 2,400 HP, range 700, min 150): its damage is a spawned object the extractor
  cannot sum, so it is **not** a clean comparison. Dark Twilight: 248 -> 300, range 525. Ripple (GDI): range 700.
  The Indra out-ranges everything by 300.
- **Roles and mobility.** Deploy-to-fire siege artillery, hard to retreat (undeploy time unread), 2,800 HP means any
  flanker kills it. It fires blast (native armor takes 100%). Role: long-range siege; unique reach, poor damage. The
  lasso's extra effect (name suggests a slow or pull) was not decoded. **Opposing dimensions:** range advantage against
  almost no damage per dollar. A siege tool, not a balance problem on current numbers.

### 4.10 Defenses

**Ignitor** ($3,500, cap 2, 15,000 HP, armor cannon 25 / blast 60 / laser 35 / reflected 50): 1,577 single-target,
radius 100, ground **and air**, range 600, no minimum range. No research hooks. Audit 1 called it OVERPOWERED against
the Ripple (928 base). **A researched Ripple reaches 1,650**, so single-target DPS is on par (1,577 against 1,650);
what remains is splash 100 against 8, anti-air, no minimum range and 4x cannon EHP (60,000 against 20,000). Verdict
**OVERPOWERED (mild)**, medium. Roles: sits behind the Liquidation Facility ($11,700 chain) so it is a late defense; no
research cost, whereas the Ripple needs GDI research (the KW maintainer's R2 lane) for its 1,650. *Counters:* only range
(Dark Twilight 525, Indra 1,000, aircraft).

**Flame Column** ($2,500, 11,500 HP): 341 single target, range 675, **minimum range 300**, radius 60. Firestorm Ignition
($3,500) changes it to 329 DPS, range 600, radius 80, 7.0 s cycle. That is a **side-grade**: -3.5% DPS and -75 range for
+20 radius. Research of $3,500 on a $2,500 defense for no damage gain. FINE (low). No native comparator computed
cleanly (Incinerator Tower damage is a heat ray the extractor reads as 0).

**Obelisk of Revelation** ($3,000, 12,500 HP): 533 -> 583 with Purifying Laser (+9%), range 450 (native Obelisk 375),
air and ground. Native Obelisk 700 -> 910 for $2,700, but only 375 range, cannon armor 75 (EHP 13,333 against 25,000
for the import). FINE both columns. Dark Crystal ($300, 30 s) gives the native Obelisk its anti-infantry variant; the
import has no equivalent.

**Trebuchet Battery** ($1,500, 6,000 HP): 281 -> 369 with the three Tib cores ($7,500 for +31%). Ground and air, range
375, shoots over walls. Native Laser Cannon ($1,200) 133 -> 200. Native Rocket Bunker 375 -> 750 is **anti-air only**
(`ANTI_AIRBORNE_*`), not a ground peer. FINE (low side); worth its price only with the cores.

### 4.11 Templar Squad of 3 (`FSC_NODTemplarSquad`), FINE

- **Base.** $900, three Templar at 600 HP each, armor cannon 5, rocket 50, grenade 75, gun 90, blast 80, laser 100.
  Laser: ten 30-damage ticks (150 DPS each vs vehicle, 38 vs infantry per Templar), range 275, ground only = **450
  DPS vs vehicle**, 112 vs infantry.
- **Fully upgraded.** Purifying Laser ($2,500) 400 = **600 DPS**. Cybernetic Augmentation and Tiberium Infusion do **not**
  touch the Templar (verified by the unit's module list). The Multifunction aura applies.
- **Natives.** Black Hand squad $800, 1,800 HP, range 180, flamer; Pummeler squad $1,200, 4,500 HP, 508 -> 632 vs vehicle
  (Firestorm Ignition); Cyborg infantry cheap and strong against infantry. Templar is a cheap anti-armor infantry.
- **Roles and mobility.** Speed 65 to 70, range 275, **cannon 5% armor** (cannon-based enemies barely hurt them, EHP
  vs cannon 36,000 for the squad). Role: anti-vehicle infantry. Counters: flamers, guns (gun 90% is not strong),
  aircraft and grenades (75%). Cheap tech ($3,300). FINE.

### 4.12 Zone Enforcer and Zone Lancer (GDI, upgrade effects only)

- **Enforcer.** HE Ammo (`Upgrade_GDIHEAmmo`, $2,000, 60 s, Medical Bay) changes the minigun from 15 to 35 per bullet
  and range stays 275. Squad of 2: 333 -> 697 vs vehicles, 539 -> 1,206 vs infantry, 833 -> 1,979 vs air (audit 1).
  Composite Packs ($1,500) gives armor. The unit gets the Multifunction aura. **The ROLE CLASH grows with research**
  because PIERCE bypasses vehicle armor.
- **Lancer.** No research hook beyond Composite Packs and the Multifunction aura; 660 DPS squad stays. FINE.

### 4.13 Native Nod peers with every upgrade (own verdicts)

| Native | Role | Base -> full | Verdict (own merit) |
|---|---|---|---|
| Raider | light main tank | 237 -> 327, speed 85, 2,400 HP | FINE (weak); research return poor (15 per $1,000) |
| Flame Tank | anti-infantry/structure | 234 -> 346 vs vehicle; 1,406 -> 2,082 vs infantry | FINE in its role; **UNDERPOWERED against the MK.II** |
| Stealth Tank | harasser | 139 -> 250, speed 120, 2,000 HP | UNDERPOWERED against the MK.II twin (half the DPS, 2/3 the HP) |
| Avatar | warmech | 712 -> 2,091 | **Strong and cheap when upgraded**; beam tick unverified; the right Nod native to compare the Eiffel with |
| Redeemer (cap 1) | epic | 438 -> 667, EHP 45,000 | UNDERPOWERED against the Montauk at the same $5,000 (and the Montauk costs $5,500) |
| Dark Twilight (cap 1) | artillery epic | 248 -> 300, range 525 | UNDERPOWERED on damage; artillery role |
| Obelisk / Laser Cannon | defenses | 700 -> 910 / 133 -> 200 | FINE; the Obelisk is the stronger damage dealer than the import |
| Cyborg Commando | commando | 667 -> 833 + flamer | FINE, no import equivalent |
| Incinerator Tower, Specter Artillery, Beam Cannon | not computable | heat ray / spawned object / debuff | skipped, as in audit 1 |
| Attack Bike | fast raider | 328 -> 704 vs vehicle, 160 speed | FINE; strong research return |

## Part 5. Counter web, mobility and mixed-arms behaviour

1. **Damage families.** Every imported Nod weapon deals LASER, BLAST or CANNON; native vehicle, epic and defense
   armors list no LASER or BLAST row, so natives take them at 100%. Imported walkers take BLAST at 25% and LASER at
   80 to 90%, Montauk at 7% and 30%. That is why natives cannot answer the Montauk.
2. **Hard counters inside Nod.** Flame Tank MK.II (range 150) is beaten by anything with range 275 or more that it
   cannot close on: Raider, Obelisk, Eiffel (375). Eiffel and Centurion beat Flame Tank MK.II at range. Montauk beats
   everything on the ground and air at 350, but loses to artillery (Ripple, Indra, Dark Twilight) and to being
   out-flanked at speed 38.
3. **Speed classes.** Attack Bike 160 > Stealth MK.II 140 > Scorpion Buggy 135 > native Stealth 120 > Flame MK.II 90
   > Raider 85 > Flame Tank 75 > Indra 60, Scorpion MK.II 60 > Widow 55 > Eiffel 65, Avatar 50 > Underminer 45 > Centurion
   40 > Montauk 38 > Dark Twilight 35. Native turn rate and acceleration are **not in the pickle**; only the imported
   locomotors are known (appearance TREADS).
4. **Mixed army.** The Eiffel, Montauk and Underminer all carry anti-air, so a Nod imported army needs **no** dedicated
   AA unit (the native army needs Vertigo, Banshee, Rocket Bunkers or Mantis). The Flame Tank MK.II removes the need
   for a separate anti-armor unit. This pushes Nod toward a uniform "pick the imported heavy" composition, the very
   rock-paper-scissors collapse that the native counter web protects against.
5. **Upgrade asymmetry.** EM Plating (+25% EHP and EMP immunity) and Red Tiberium Core exist only for imports, and the
   Multifunction aura exists only for imports. Natives get cheaper per-unit upgrades (Avatar $800 to $1,400), but no
   armor upgrade.

## Part 6. What I could not determine

- **Tick rates and burn.** Flamer burn damage after the hit, the Ignitor's burning ticks (25/50/75 per tick), Flame
  Column burn and the Indra lasso's extra effect are not in DPS; the **native Avatar beam cannon** (1,000 per 0.7 s
  cycle as extracted) is high uncertainty and the 2,091 DPS figure could be 2x off.
- **Native locomotor details** (acceleration, turn rate) are not in the pickle.
- **Specter Artillery, Incinerator Tower, Beam Cannon** damage (spawned or debuff objects).
- **Who grants `Upgrade_CloakingFieldInvisibility`** and which units cloak for free; the Tech Assembly Plant lists it,
  every Nod unit hooks it. Needs a live test.
- **Where Tiberium Infusion is sold**, and the exact seller of Dozer Blades.
- **Native production building for the Raider.**
- **Per-unit multi-slot firing:** whether all four Eiffel blasters and six Montauk lasers fire at once (the slot data
  says independent; GDI Mastodon in the KW maintainer's lane has a similar question).
- **Crawler tiers** (Weaponized research): only price and the fact of +1,000/+1,500 health were read.
- **Stealth Generator effect on imports.**
- Nothing here was tested in game.

## Part 7. Port-error flags (not balance choices)

1. Flame Tank MK.II uses BLAST where the native flame is GRENADE; native vehicles take 100% against 25%. Carried-over
   assumption (audit 1 flag 1).
2. Charged Particle Beam fires two status bits at once on the Centurion, so the 1,800 beam tier is dead data
   (audit 1 flag 3).
3. Underminer and Indra are gated by the Infantry Uplink although they are vehicles.
4. `FSC_NODReaperSquad` payload is the native `NODReaper` (audit 1 flag 2): $1,500 for $4,400 of units; still has no
   producer.
5. `Upgrade_TiberiumInfusion` is described and wired to infantry units that are not imports; the Templar armor is named
   for it but the unit has no hook. Either the armor name is a leftover or the hook is missing.
6. Trebuchet status bits are `RIDERLESS`, `RIDER3`, `RIDER4` while the Stealth Tank uses `RIDER1/2/3`; both read the same
   three research items, so the numbers are right, but the bit mismatch should be remembered.

## Suggestions (not decisions)

Nothing below is applied. Each item respects the owner decisions of 2026-11-12: Firestorm scale for imports, Arcus stays,
multirole stays, the $2,000 uplinks stay as the only gate, LASER/BLAST rows to be restored on native armors, port bugs
fixed.

1. **Flame Tank MK.II.** If the BLAST family is mapped back to GRENADE (the port-bug fix), the research-boosted DPS
   against vehicles falls to roughly the native flamer's. If BLAST is kept, either lower the per-shot damage so that
   Purifying Flame lands near 700 to 900 DPS, or shorten range below 150. The cheapest tweak is Purifying Flame's
   150 -> about 100.
2. **Eiffel.** Keep the unit. The cleanest lever is the Blue Tiberium Catalyst boost (925 per blast): lowering it to
   about 800 puts the fully upgraded unit near the Mammoth line. Alternatively raise the native Avatar's base so the
   native Nod heavy is not the weak option.
3. **Montauk.** Restore LASER/BLAST pressure per the owner decision: either give it native-epic rows (laser/blast near
   100) or keep its armor and cut the cap. Electromagnetic Plating on a 19,500 HP epic compounds it; consider excluding
   the Montauk from EM Plating.
4. **Electromagnetic Plating.** At $3,000 it is a fair price on a cheap tank only if it stays imports-only. As-is, only
   imports can buy an armor upgrade; natives have none. Consider a native armor research (about the same price) so the
   research is not one-sided, or accept the asymmetry deliberately.
5. **Red Tiberium Core and Multifunction aura.** Both are import-only. A single decision on whether natives get them
   (or equivalents) settles two of the asymmetries in Part 5.
6. **Stealth Tank MK.II.** Lowering HP to about 2,400 or the cap on its rockets puts it nearer the native twin; the
   three cores already cost $7,500 for little.
7. **Indra.** The weak spot is damage per dollar (63 per $1,000). If a siege role is wanted, raising damage to about
   3,000 per shell would put it near a researched Ripple per dollar; otherwise leave it as a niche unit.
8. **Ignitor.** Pair the cap of 2 with a minimum range (say 150) or a splash radius nearer 40 so the researched-Ripple
   parity is not the only brake.
9. **Native Nod stealth and epic units.** The native Stealth Tank (139) and Redeemer (438) are the weak ends of the
   native lineup; raising them is cheaper than lowering the imports and respects "Firestorm scale".
10. **Flame Column's Firestorm Ignition** is a side-grade; either remove its research hook or add damage to it.
11. **Questions for the owner:** (a) Should Nod natives and imports share every upgrade, or may imports keep the
    import-only ones? (b) Is the Infantry Uplink as the Indra/Underminer gate intended? (c) Should the Underminer's
    LASER 100% armor weakness stay?
