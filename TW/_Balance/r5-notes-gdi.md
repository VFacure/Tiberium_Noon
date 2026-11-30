# R5 notes: GDI roster

Evidence and reasoning behind `r5-proposal-gdi.md`. Suggestions only; nothing in the mod was changed. Numbers come from `Unit_Stats.xlsx` and the source XML
(`_Build\source\assets`, Firestorm 1.11.12 stable streams); anything I could not read from data is marked.

## 1. How I read the owner's spirit (where the letter of a rule would have broken it)

Read first: the owner's 33 messages , `TACTICAL_OVERHAUL.md`, `Decisions Needed.md` (D1 to D6), and the `A:` answers in `Balance Decisions - Questions and Stats.md`.
The spirit is: imported units play by Firestorm's hard counters, do not drift far from Firestorm's numbers, justify their price with higher HP, never get compared across roles,
and never get a range change. Five places where the letter and the spirit pulled apart:

1. **Bulldog.** The letter ("imported armors move to the matching Firestorm class") says nothing, because the Bulldog already sits on a native class. The owner's own example (messages 19 to 22)
   was exactly that a GUN squad should not kill a light vehicle. The Resonance mirror-plating variant of the Bulldog already carries GUN 30, so the existing imported class
   `FSC_GenericLightVehicleArmor_HoverTech` (GUN 30, used by the AA Scout) is the Bulldog's real armor in spirit. No new class is needed (D5 "sparingly").
2. **Hammerhead EP1 and Arcus.** The owner wants imported air HP trimmed moderately and also wants armor on Firestorm classes. Doing both would stack two cuts. Hammerhead EP1 moves from 65% to 100% armor
   (EHP 11,538 to 7,500, a 35% cut) and keeps its HP; the Arcus moves from 35% to the epic-aircraft 50% (EHP 55,714 to 39,000, a 30% cut) and keeps its HP (the owner said "keep as is" in Q2).
   Only aircraft already on 100% armor take a plain HP trim (Hurricane, Orca EP1). The Paladin gets none: it is the weakest imported aircraft per dollar and already at the native HP scale.
3. **Mastodon.** The tactical doc notes that native vehicle armor takes 100% CANNON, so "move to the native class" would raise its CANNON damage taken from 80 to 100, against Q6. I edited the Superheavy walker class in place (Mastodon only once the Eiffel leaves) at CANNON 60 and cut HP proportionally (15,000 x 60/80 = 11,250), so its effective health against cannons is unchanged (18,750), as the owner asked,
   while it becomes weaker to everything else. The Nod lane moves the Eiffel off `FSC_GenericWalkerArmor_Superheavy`, so the Mastodon can edit it in place; if the owner keeps the Eiffel on it, use a Mastodon-only copy.
4. **Heavy aircraft and walkers keep their no-flank design.** Walkers keep side/rear 100/100 (no flank penalty); I changed only the rows the design needs.
5. **Arbalest/Arbiter/Avalanche.** Q9 numbers (CANNON 50, ROCKET 35, GUN 25, no range change, aura to 75%) are the owner's explicit decision, so they beat "match GenericBuildingArmor" (75/50/100/25).
   Anti-reflector LASER 35 is kept: the owner wants mirror plating and anti-reflector armors preserved.

## 2. Armor design used (summary; the line-by-line table is `r5-armor-rows-gdi.md`)

LASER: vehicles 100 or more, infantry 15, epics keep the Resonance value (D1 a, D3). BLAST: infantry 75, heavy trooper 60, vehicles 50 to 65, structures 75, epics 40 (D1 a, D3); shared templates are aligned with the Nod lane's `r5-armor-rows-nod.md` (Walker 50, Crawler 50, Q9 defense rows).
BLAST 75 on plain infantry (not 60) because most imported artillery already halves BLAST against INFANTRY by weapon scalar, so the effective hit on a rifle squad is about 37%, still inside the owner's 40 to 75 band.
Native `GenericArmoredSoldierArmor` (Jetpack Trooper) has a hidden Default of 50; its LASER and BLAST become explicit: LASER 15, BLAST 60.

## 3. Effective health before and after (HP / armor percent)

| Unit | Change | Against | Before | After |
|---|---|---|---|---|
| Mammoth EP1 (15,500) | Superheavy to GenericVehicleArmor | CANNON / GUN / BLAST | 19,375 / 103,333 / 62,000 | 15,500 / 62,000 / 31,000 |
| Mastodon (15,000 to 11,250) | CANNON 60, BLAST 50 | CANNON / GUN / BLAST | 18,750 / 100,000 / 60,000 | 18,750 / 75,000 / 22,500 |
| Hammerhead EP1 (7,500) | 65% to 100% | everything | 11,538 | 7,500 |
| Arcus (19,500) | 35% to 50% | CANNON / BLAST | 55,714 | 39,000 |
| Thunderhead (8,000) | BLAST 40 to 50 | BLAST | 20,000 | 16,000 |
| Crawlers (20,000) | BLAST 15 to 50, GRENADE 10 to 25 | BLAST / GRENADE | 133,333 / 200,000 | 40,000 / 80,000 |
| Arbalest (17,500) | Q9 rows | CANNON / ROCKET / GUN | 70,000 / 116,667 / 175,000 | 35,000 / 50,000 / 70,000 |
| Arbiter (15,000) | Q9 rows | CANNON / ROCKET / GUN | 60,000 / 100,000 / 150,000 | 30,000 / 42,857 / 60,000 |
| Avalanche (12,500) | Q9 rows | ROCKET / GUN | 50,000 / 125,000 | 35,714 / 50,000 |
| Bulldog (2,200) | HoverTech class | GUN / ROCKET / LASER | 4,400 / 2,933 / 2,200 | 7,333 / 2,750 / 2,000 |
| Colossus (9,000) | BLAST 35 to 50 | BLAST | 25,714 | 18,000 |
| Juggernaut EP1 (5,400) | BLAST 35 to 50 | BLAST | 15,429 | 10,800 |
| Zone Enforcer (425 each) | HeavyTrooper | GUN / LASER / BLAST | 472 / 472 / 472 | 425 / 2,833 / 708 |

Nothing ends up too fragile in the data: every large imported unit keeps at least the HP-per-dollar premium over its Firestorm peer. The crawler BLAST and GRENADE drops and the Mammoth EP1 BLAST drop are the largest and are the design's intent (BLAST is a catch-all, not a free hit, and not an immunity).
The Enforcer and Lancer become far tougher against LASER (90 to 15): imported anti-tank lasers no longer delete troopers, which is D3, but the owner should know Nod and GDI lasers will barely scratch Zone troopers.

## 4. Mammoth EP1 price (D6)

`GameObject_GDIMammothTank_EP1.xml` reads `BuildCost="3000"` and no addon script or patch changes it (I searched the build inputs for a 4,200 override and found none), so the 4,200 plan was never applied and
the "original price" is 3,000, the owner's belief. The price therefore stays; the line says so. After the armor move the EP1 is 1.35x the native Mammoth's HP (15,500 vs 11,500) with 1.19x its damage, +50 range and speed 60 vs 45
for $300 more and no Armory. That is the "justify the cost with HP" the owner accepts, but the DPS edge is not paid for; the owner said to revisit after measurement, so I did not touch damage.
I did not re-read the Resonance original separately (a search of the unpacked tree timed out); the addon object is an unmodified import.

## 5. Sonic weapons: confirm or refute "underpowered" (owner message 17, item 1)

Sweep and artillery weapons compared per target hit, nominal cycle time, scalars of the weapon applied, before and after the proposed rows
(tank = Predator armor, infantry = rifle squad). Sweeps hit each target once per pass; splash is not multiplied.

| Weapon | Cost | vs tank now / after | vs infantry now / after |
|---|---|---|---|
| Native Sonic Tank (800 GRENADE sweep) | 1,500 | 65 / 65 | 194 / 194 |
| Zone Shatterer, base (uses the native 800 GRENADE sweep) | 1,800 | 69 / 69 | 207 / 207 |
| Zone Shatterer with Harmonic Resonators (1,250 BLAST sweep) | 1,800 | 431 / 216 | 431 / 323 |
| Disruptor (30 GRENADE) | 2,200 | 65 / 65 | 194 / 194 (and 1200% vs Tiberium) |
| Native Juggernaut (750 GRENADE, to BLAST per D2) | 2,500 | 148 / 296 | 444 / 444 |
| Juggernaut EP1 (1,000 BLAST) | 3,000 | 600 / 300 | 300 / 225 |
| Mastodon, two BLAST turrets | 3,500 | 582 / 291 | 291 / 218 |
| Rhino Deployed (2,400 BLAST) | 3,000 | 296 / 148 | 148 / 111 |
| Avalanche (1,500 BLAST) | 3,000 | 300 / 150 | 300 / 225 |

Verdict, by group:
- **Native Sonic Tank and Disruptor: refuted.** They are GRENADE weapons: anti-infantry, anti-structure and anti-Tiberium by design, weak against tanks by design (25%). Per dollar they sit with the native Juggernaut against infantry. Not touched.
- **Zone Shatterer: refuted.** Its base sweep is the native Sonic Tank's (the object references the native `GDIZoneShattererSweepWeapon`); with Harmonic Resonators it is the strongest sonic unit per dollar even after BLAST rows.
- **Shockwave: cannot be confirmed from data.** Its sweep nugget is BLAST 65 plus CANNON 65 per tick but the tick rate is not in the data (the workbook's known gap). I did not propose a change; this is a live-test item.
- **Rhino Deployed: confirmed.** About half the DPS of every peer artillery at the same price, and the overhaul cuts it a further 50% against tanks. Proposed +50% damage (2,400 to 3,600) on the base and SeismicMunition variants. The deploy requirement and the $3,000 Sonic Weaponry upgrade are its cost.
- **Mastodon, Juggernaut EP1, Avalanche: the BLAST rows cut them; I did not buff them.** The owner suspected the Mastodon is too strong; its main guns also carry a 660-DPS GUN turret and a rocket pack, so its total against infantry is far above what the table shows. The Avalanche's range (1,000) is its price; Q9 forbids changing it. The Juggernaut EP1 has a second weapon.
- **Net effect worth knowing:** the native Juggernaut's damage against tanks rises from 148 to 296 per second (187 to 375 per shell on a Predator) once it becomes BLAST (D2), while its damage against infantry is unchanged (GRENADE 75 to BLAST 75). That is a large native buff to a slow artillery piece. I proposed the retype only; if the owner finds 296 too much against tanks, trim 750 to 650.

## 6. Other unit-level reasoning

- **Sheppard Tank.** The owner's first hunch (message 2) was too little damage; round 2 measured 0.76x the Predator's DPS for +15% HP and +8% price. +10% damage (450 to 500, Railgun 600 to 660) closes about half the gap and keeps the "higher HP justifies price" shape. It keeps its detection and repair.
- **Hurricane (2,800 to 2,500) and Orca EP1 (2,400 to 2,200).** Native peers are Hammerhead 2,500 at $1,500 and Orca 2,200 at $1,200. Both imported units are priced at or just above their peers, so the trim removes only the surplus (about 10%).
- **Zone Enforcer / Lancer.** Armor moves to the heavy-trooper class (TACTICAL_OVERHAUL 4.2). HP unchanged (425 and 820 per model against the Trooper's 240 per model). The PIERCE minigun nugget stays: no armor lists PIERCE, and the owner said the Enforcer is not anti-infantry. Deployed Lancer keeps its relative advantage (GRENADE 50, GUN 50 against 75 and 100).
- **Crawlers (20,000 HP) and Colossus.** Crawlers: BLAST 15 to 50 and GRENADE 10 to 25, matching the Nod lane's proposal for the shared template (GUN 10 and the others stay). Colossus: only BLAST moves.
- **Imported defenses.** Range untouched, as the owner decided. The Arbalest aura is `AttributeModifier_GDIArbalestArmorUpAura` ARMOR 50%; the proposal sets it to 75% (allies take 75% instead of 50%).
- **Arcus.** Lasers are LASER sweeps (100 per tick), GUN anti-air, ROCKET, and the Lone Harbinger special (CANNON 5,000 plus BLAST 1,000). None changes type. The two laser sweeps have no resolvable tick rate (workbook gap).
- **Flame weapons.** None in the GDI roster; nothing to convert.
- **Native artillery (D2).** The Juggernaut is the only native GDI cannon artillery. The Ripple Rocket Battery is a ROCKET defense and stays ROCKET (no change proposed); the Terraforming Station is a CANNON sweep defense, also unchanged.

## 7. Upgrades checked (damage-type and armor changes)

- **Mirror plating (`PLAYER_UPGRADE` armor sets).** Every unit whose armor changes must change its mirror-plating variant in the same step, or the upgrade becomes an armor downgrade. Affected: Bulldog (`..LightVehicleArmor_GDIMirrorPlating`), Mammoth EP1 (repointed to `..VehicleArmor_GDIMirrorPlating`), Hammerhead EP1 (repointed to `..AircraftArmor_GDIMirrorPlating`), Arcus (`GDIArcusMirrorPlatingArmor`), Arbalest (`..ArmorUP`), Zone Lancer (Deployed), Thunderhead, Rhino, Armadillo Deployed, Juggernaut EP1. The LASER 75 to 90 values and REFLECTED 50 rows are kept, so the laser resistance and reflection the owner wants preserved still work.
- **Adaptive Armor (`Upgrade_AdaptiveArmor`, ARMOR multipliers).** Multiplies percent taken, independent of the base class; it fits all the new rows. It also removes the aircraft armor-ladder oddity (Q13) because Hammerhead EP1's base and variant both land at 100.
- **GDI Overkill, HE Ammo, Railgun Tech, Enhanced Resonance Tech (+25% damage), Sonic Weaponry.** Weapon-variant or damage-multiplier upgrades; none touches damage type or armor. The weapon edits above (Sheppard Railgun 660, Rhino SeismicMunition 3,600) must be applied to the variant templates as well as the base.
- **Weaponized crawler upgrades (ARMOR 85/75%).** Multiply percent taken; compatible with the new BLAST rows.
- **Mastodon.** Its object lists the Superheavy armor under both the base and the `PLAYER_UPGRADE` condition; both must point to the new Mastodon class.
- **REFLECTED rows (Inductor Amplifiers, pilot railgun reflection).** The REFLECTED damage type is not listed in any native armor (Default 100), so these are unchanged by the overhaul.

## 8. Dependencies, gaps and live tests

- Templates shared with Nod (Walker, Crawler, Superheavy, AdvancedDefenseStructure and AntiReflector, HeavyAircraft) hold one row set for both factions. I aligned with the TW maintainer's `r5-armor-rows-nod.md` (Walker 50, Crawler 50 and GRENADE 25, Q9 defenses, HeavyAircraft untouched, Eiffel off Superheavy so the Mastodon edits it in place). Still different: epic vehicle BLAST (mine 40, his Nod epic range 7 to 40).
- Unresolved in the workbook, so not valued: Shockwave sweep tick rate, Arcus laser tick rate, Zone Shatterer base-weapon tick, Arbalest laser tick. Live tests belong to the owner.
- Not buildable: Mammoth MKIV and Titan EP1 (no construct command or retired, owner "these were deleted"); the Colossus, Juggernaut EP1, Paladin Tank, Rhino, Thunderhead and Zone Shatterer have no `Command_FSC_Construct_*` file in the addon data. Their lines are kept because the owner listed them in the roster rule, but I could not confirm in the data how a player obtains them (drop pods and summons exist for several).
- The workbook's `Imported` origin includes eight non-FSC ids (Armadillo, Commando, Disruptor, Jetpack Trooper, MCV, Orca Battle Fortress, Titan 1.12, Zone Defender Squad). Their values equal the native 1.12 rows, so I treated them as Firestorm natives, not imports.
