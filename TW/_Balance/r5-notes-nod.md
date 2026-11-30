# R5 notes: Nod roster

Reasoning and evidence behind `r5-proposal-nod.md`. Survey only; no mod file touched. The owner decides every number.

## 1. Sources and what I could not verify

Read first: `TACTICAL_OVERHAUL.md` (D1 to D6), the owner's 33 messages, `Decisions Needed.md`, the owner's `A:` answers in `Balance Decisions - Questions and Stats.md`, `matrix.md`, `owner-answers-r3.md`, `BALANCE_REPORT_v2.md`, `Armor_Pairings.xlsx`, `Unit_Stats.xlsx`.
Weapon facts were re-read from the source XML (`_Build\source\assets\WeaponTemplate_*`, native templates in `Firestorm Unpacked\...\WeaponTemplate`), because `Unit_Stats.xlsx` shows infantry squads with only a range-finder and shows the CANNON+BLAST projectile weapons (Centurion, Eiffel, Ignitor, Flame Column) as one number.

- Dual-type warheads, verified: Centurion 1,150 CANNON + 65 BLAST; Eiffel plasma 650 CANNON + 75 BLAST; Ignitor 800/500 plus small ticks, CANNON and BLAST pairs; Flame Column 2,000 + 300, both BLAST.
- Templar: ten 30-damage LASER nuggets per volley (40 with Millennium Lasers), each at a 50% scalar with no target filter, range 275, 1.75 s fire plus 2 s reload, 3 per squad.
- Not resolved from the data (never guessed): Siren and Viper laser tick rates and the Siren laser's damage type (damage lives in separate laser objects; it is assumed LASER, as the owner's list says); the target filters behind the Basilisk 125%/150% and Eiffel 150%/80% scalars; Specter's Firestorm Ignition variant damage. Q15 already says tick rates are open data questions, not game faults.
- Live test needed (owner): Basilisk after retype, Specter against infantry, Templar GUN against vehicles, flame units after GRENADE, Montauk against artillery.

## 2. How I read "the spirit" (and where the letter would have broken it)

The owner wants imported units to play by Firestorm's hard counters, with HP left alone (they justify their cost with HP), and to be judged on the whole role. Applied:

- **Only change what breaks a counter.** Widow, Raider MK.II, Scorpion MK.II, Indra and Mantis already sit on native tank or light armor; once the native armors gain LASER 100 and BLAST 50 or 60 they play by the counters with no line of their own.
- **Retired units (Q14).** Cyborg Commando MK.II, Enlightened Squad, High Confessor and Reaper Squad cannot be built ("these were deleted"). They get "No modifications necessary" instead of work that could never be played. If one is ever revived, its LASER 50 row (Commando, Confessor) should drop to about 15 to 20 like every infantry armor.
- **Letter versus spirit, five places** (the owner can overrule each):
  1. Basilisk retype. The letter is "Basilisk lasers to BLAST". Against a tank that is a cut: 900 LASER at 100% becomes 900 BLAST at 50%. The owner's intent is "it would instantly make it no longer underpowered", so I add 900 to 1,200 (Millennium 1,000 to 1,300). Result: vs tanks 900 to 600 per shot (it is no longer the best tank killer, which was never its role), vs infantry 135 to 720, vs structures 900 to 900, vs native aircraft 900 to 900. Without the damage raise the retype alone would make it weaker, the opposite of the intent.
  2. Montauk. Q8 says Option A, native epic weaknesses (LASER 100, BLAST 80 to 100) plus "a little" resistance. D1, later, says epics keep the Resonance LASER and take the catch-all BLAST. They disagree on LASER (30 versus 100). I followed D1 because it is the newer answer and because the native epic armors resist cannons at 30 too (LASER is the cannon-like type): LASER 30 equals the native epic class. The weakness Q8 wanted comes through BLAST 7 to 40, the 7 being the real "no weak spot" (EHP vs BLAST 278,571 to 48,750). The "little resistance" is BLAST 40 against 50 on tanks. If the owner meant LASER 100 as well, change one number in the armor-rows file.
  3. Underminer (N3 "fix to a reasonable %"). Under the new rows every tank takes LASER 100, so the Underminer would stop being special at all and the fix would vanish. I keep its own template and set LASER 85 (it is a 9,000 HP support unit, so a small edge is reasonable), BLAST 35 to 50. Alternative: 100 like every tank, simplest.
  4. Flame Column. D4 says every flame weapon goes GRENADE, and the Column was on the earlier "stays BLAST" list. D4 is later, so its fireball becomes GRENADE. Consequence the owner should see: it hits tanks at 25% (575 per shot instead of 2,300) and infantry or structures at 75% to 100%. It becomes the flame defense it is named after, an anti-infantry and anti-structure tower, in line with the native Incinerator Tower.
  5. Specter. Retyped to BLAST as the owner said, damage kept at 1,200. Against tanks that halves it (1,200 to 600); against infantry it quadruples it (180 to 720, with splash 60). That is the "catch-all, not a free hit" intent working both ways. I did not trim the damage; the owner may want 1,000 if infantry blobs die too fast in play.

## 3. Unit by unit (only the units that change)

### Aircraft (owner request: imported air HP lowered "moderately")
Native peers are Venom 1,800 (800), Mantis 1,800 (1,500), Vertigo 3,000 (1,600), Banshee 4,200 (2,000), all at 100% armor. Imported heavy aircraft sit at 65%. I trimmed each by about 8 to 13%, nearer 10% where the unit has the most surplus over its native peer, and left the armor ladder alone (Q13 is open and the owner did not understand it).

| Unit | HP | EHP (own armor) | Why that size |
|---|---|---|---|
| Basilisk (3,300) | 8,000 to 7,000 (-12.5%) | 12,308 to 10,769 | vs Banshee 4,200 at 2,000 it still has 2.6x EHP |
| Salamander (3,000) | 7,500 to 6,500 (-13.3%) | 11,538 to 10,000 | 2.4x the Banshee's EHP for 1.5x the price |
| Cobra (1,600) | 3,750 to 3,400 (-9.3%) | 3,750 to 3,400 | Vertigo 3,000 at the same price; ground-only cannon |
| Harpy (1,000) | 2,000 to 1,800 (-10%) | same | now level with the Mantis (1,800 at 1,500), still cheaper, speed 190 |
| Siren (1,800) | 2,600 to 2,400 (-7.7%) | same | already below the Vertigo; smallest trim |
| Viper (1,300) | 2,200 to 2,000 (-9.1%) | same | Venom 1,800 at 800; fastest air unit (220) |

Viper stays LASER. With the new rows it is the anti-vehicle laser the owner wants (tank LASER 100, infantry 15, aircraft 100) with no change to the weapon. Its Thermal Projector (spitfire FX, BLAST 5) is a flame effect, so D4 puts it on GRENADE.

### Walkers and epics (owner: effective health falls on purpose; the round measures it)
EHP before to after, per damage family (HP unchanged):

| Unit | CANNON | ROCKET | GRENADE/GUN | LASER | BLAST |
|---|---|---|---|---|---|
| Centurion 8,500 | 9,444 to 8,500 | 13,077 to 11,333 | 56,667 to 34,000 | 9,444 to 8,500 | 34,000 to 17,000 |
| Eiffel 14,000 | 17,500 to 14,000 | 21,538 to 18,667 | 93,333 to 56,000 | 17,500 to 14,000 | 56,000 to 28,000 |
| Purifier 11,000 | same | same | same | same | 31,429 to 22,000 |
| Underminer 9,000 | same | same | same | 9,000 to 10,588 | 25,714 to 18,000 |
| Montauk 19,500 | 69,643 to 65,000 | 97,500 to 88,636 | GRENADE 390,000 to 278,571, GUN 390,000 to 487,500 | 65,000 same | 278,571 to 48,750 |
| Meta Unit 14,250 | same | same | same | same | 203,571 to 35,625 |

Nothing becomes fragile. The largest single drop is the Centurion's and Eiffel's EHP against BLAST (halved), which is the point of D1's audit ("check what units have too high Blast resistance"). The Eiffel against its native peer, the Avatar (10,800 HP, GenericVehicleArmor, 2,500), keeps 1.3x the HP at the same armor; the earlier "mild OVERPOWERED" verdict shrinks without touching the weapon or the price. The Purifier is an Avatar clone (11,000 against 10,800, 2,700 against 2,500): only its BLAST row moves.

BLAST audit (D1), every Nod unit, percent taken: Montauk 7 and Meta Unit 7 (far too resistant), crawlers 15, Centurion 25, Eiffel 25, Purifier 35, Underminer 35, Templar 80, Commando and Confessor 50, defenses 60 to 90. After the proposal everything sits between 32 (Montauk with Ultimate Defence) and 100, inside the 40 to 75 band on its own armor.

### Flame (D4: every flame weapon to GRENADE)
Flame inventory (all Nod): Flame Tank MK.II (BLAST), Devil's Tongue (BLAST), Flame Column (BLAST), Viper Thermal Projector (BLAST), Offensive Crawler flamer incl. Firestorm Ignition variant (FLAME), Purifier flamer (already GRENADE), native Flame Tank, Black Hand, Cyborg Commando flamer, Avatar and Redeemer flamers, Incinerator Tower (all already GRENADE). Ignitor is not a flame weapon (plasma CANNON+BLAST) and stays.
Effect: Flame Tank MK.II raw 941 DPS (two slots); against a tank at 25% about 235, close to the native flamer's 346 less the nerf below (Q7 "roughly the native flamer's"). Against infantry it takes 75% instead of 100, so it stays a flame tank. Devil's Tongue raw 857 DPS becomes about 214 against tanks. Purifying Flame variants keep their garrison-kill nugget (already GRENADE).
Native Flame Tank (Q7: "also nerf the vanilla one against vehicles"): a 75% VEHICLE scalar takes about 346 to 260 DPS against vehicles. The Purifying Flame variants of the native tank need the same scalar so the upgrade does not undo it.

### Defenses (Q9 "resistance fix, no range changes")
Ignitor takes the owner's Q9 numbers (CANNON 25 to 50, ROCKET 15 to 35, GUN 10 to 25): EHP vs cannon 60,000 to 30,000, vs rocket 100,000 to 42,857, vs gun 150,000 to 60,000. Obelisk and Flame Column take the rocket and gun halves only (the Obelisk sits on a weaker class than the Ignitor already): rocket 50,000 to 35,714, gun 125,000 to 50,000. Trebuchet is a plain native structure: BLAST 90 to 75. Range, damage and aura are untouched everywhere.

### Crawlers
Armor 50/25/10/10, LASER 60, BLAST 15 at 20,000 HP and 4,500. BLAST 15 is the most extreme resistance in the roster and GRENADE 10 would make every flame weapon useless against them after D4. BLAST 50 and GRENADE 25 make them a tank-grade mobile base: EHP vs BLAST 133,333 to 40,000, vs GRENADE 200,000 to 80,000. The offensive crawler flamer (FLAME 500, range 400) goes to GRENADE. Weaponized crawler upgrades (ARMOR 85% and 75% modifiers) still work, as they are multipliers on the armor.

### Infantry
Templar: GUN is anti-infantry (owner message 25). It outranges rifles (275 against 180) and costs 900 for three at 600 HP each, so it should beat rifles, lose to flamers and aircraft, and not chew tanks: GUN 25% on tanks gives about 37 per volley instead of 150. Armor to the native armored-soldier class: GUN 90, GRENADE 75 stay; ROCKET 50 to 15 (rockets are anti-vehicle in Firestorm); CANNON 5 to 10; LASER 100 to 15; BLAST 80 to 60. EHP vs cannon 12,000 to 6,000, vs rocket 1,200 to 4,000, vs LASER 600 to 4,000 per model. It remains 8x the HP of a native militant (70). Retyping to GUN removes mirror-plating reflection from it, which the owner wants.
Black Hand: flamethrower already GRENADE (owner message 29), so nothing to do.

### Specter, Juggernaut note
Specter is in this roster; the native Juggernaut (D2) belongs to GDI's list. Other native Nod artillery: none beyond the Specter. The Indra (BLAST 1,800, range 400 to 1,000) already stays BLAST and needs no line: vs tank 900, vs infantry 1,080, vs structure 1,350, so it is the catch-all artillery the owner described.

## 4. Upgrade checks (risk 2 of the overhaul)

- Millennium Lasers (Templar, Basilisk, Montauk, Eiffel, Underminer, Widow, Scorpion, Raider, Siren, Viper, Purifier, Obelisk): the Templar and Basilisk Millennium variants must be retyped with their base weapons, or the upgrade would silently restore LASER; the rest keep LASER, which the new vehicle rows leave at 100.
- Purifying Laser (reaches 21 units incl. Templar, Basilisk, Montauk): same list, adds the EM Plating ARMOR 79.99999% modifier, a multiplier; it composes with any new armor.
- Electromagnetic Plating (17 imported Nod units, ARMOR x0.8 or 0.9 plus EMP): a multiplier, unaffected by the class change.
- Montauk Ultimate Defence: armor alt rows rebuilt at 80% of the Epic rows (BLAST 32), so the upgrade still improves the unit.
- Firestorm Ignition (Cobra, Indra, Avenger, Specter, Vertigo, Flame Column): the Specter and Flame Column variants are retyped with their base weapons; Cobra's Ignitor Rounds are CANNON and untouched.
- Purifying Flame (Black Hand Shrine; native Flame Tank, Avatar, Redeemer, Cyborg Commando): the native Flame Tank scalar must also be written on its upgraded variants.
- Tiberium Infusion (Black Hand, Confessor, Commando, High Confessor): untouched; the Templar keeps TIBERIUM 0 through the TiberiumInfused variant of the native armor.
- Multifunction Upgrade Center (+15% damage and speed, ARMOR 85%) and Cybernetic Augmentation: multipliers, unaffected.

## 5. Decided items checked

Mastodon, Mammoth EP1, Bulldog, sonic weapons, GDI imported defenses and the Shard Walker belong to the other factions. Mine: Montauk (a little resistance, section 2), Flame Tanks (section 3), Stealth Tank MK.II (Q10 Option B, price 2,200, HP unchanged), Underminer (N3), imported air HP (section 3), defenses Q9 (no range changes), N1 (the existing Nod armor upgrade, if ever extended, should reach vanilla units; not part of these lines), PIERCE untouched, retired units left out (Q14), veterancy ignored (Q16).
Not applied: any range change, any price change except the Stealth Tank's decided one, any HP change except the air trim.
