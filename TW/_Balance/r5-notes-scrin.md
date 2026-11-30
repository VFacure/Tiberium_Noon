# Round 5 notes: Scrin

Reasoning and evidence behind `r5-proposal-scrin.md` and `r5-armor-rows-scrin.md`. Sources: addon XML (`_Build\source\assets`, imports and overrides) and native Firestorm 1.11.12 XML (`Firestorm Unpacked\...\StableGameplay`). Read first: the owner's 33 messages, `TACTICAL_OVERHAUL.md`, `Decisions Needed.md` (D1 to D6), the owner's N4 answer. Nothing was changed in the mod.

## 1. The Scrin roster, and the Unit_Stats gap

The workbook missed Scrin because its builder compares `Side` with "Alien" while the data says `ALIEN`. The Scrin imports, read from source:

| Unit (id) | Price | HP | Speed | Weapon (type, damage, range) | Armor |
|---|---|---|---|---|---|
| Shard Walker (FSC_AlienShardWalker) | 900 | 2,850 | 75 | GUN 160 x5 per clip (0.4 s, reload 0.6 s), range 300; Blue Ichor 220; AIRCRAFT scalar 200%, no vehicle or structure scalar | FSC_GenericAlienVehicleArmor 100/75/25/25, BLAST 45, LASER 90; shield state FSC_GenericAlienUnit_ShieldBody 50/30/15/15, BLAST 20, LASER 40 |
| Phantasm (FSC_AlienPhantasm) | 2,400 | 7,000 | 50 | LASER sweep 115 per tick, radius 10 (140 Planetary Devastation, 175 Ion EMP Storm), beam 1 s per 3.5 s, range 375; hits ground, structures, air | FSC_GenericAlienVehicleArmor (same as above); no armor swap |
| Dominator Ravager (AlienDominatorRavager) | 5,500 | 16,500 | n/a | ROCKET 200 (disk, clip 3, range 375; shard, clip 6, range 300; Blue 250); LASER arrays 15 per tick plus REFLECTED 5; LASER blaster 3,250 (3,500) per 6 s, range 375; Descent summon | FSC_AlienDominatorRavagerArmor 29/23/7/7, SNIPER 1, BLAST 10, LASER 24 |
| Demeter Tank (AlienDemeterTank) | 1,100 | 3,000 | 90 (wheeled) | CANNON 175 per shot, 6 per clip (0.1 s, reload 1.8 s), range 300; disk variant clip 3; INFANTRY 25%, AIRCRAFT 150% | FSC_GenericAlienVehicleArmor; shield state ShieldBody |

Native peers used: Gun Walker 700/2,500 (GUN 70, GenericVehicleArmor), Seeker 800/2,100 (ROCKET 80), Annihilator Tripod 3,000/7,500 (CANNON 37 per tick, ground and structure only), Eradicator 5,000/15,000 (ROCKET 650 x7), Planetary Annihilator 5,000/15,000 (CANNON 3,000), Devastator Warship 2,500/6,250 (GRENADE 450 to 475, range 600).

## 2. The spirit, applied

Owner's words that govern this roster: imported units must play by Firestorm's hard counters; do not deviate a lot from Firestorm's balance because imports already justify their price with HP; never change a range; judge on the whole role; new armor classes sparingly (D5); trim the Shard Walker's anti-air bonus (N4, no tick test); epics take the catch-all BLAST and keep Resonance LASER (D1).

**Scrin has no light-vehicle armor.** Every native Scrin wheeled or walker vehicle, including the 900-price Razorback and the 800-price Seeker, uses GenericVehicleArmor. So "the Firestorm class that matches the role" for the Shard Walker, Phantasm and Demeter is GenericVehicleArmor, with no new class. FSC_GenericAlienVehicleArmor already equals it on the four physical rows and side/rear scalars, so only BLAST (45 to 55) and LASER (90 to 100) move.

**The Shard Walker was already inside the counter system on armor, but its weapon was not.** The three native Scrin GUN weapons (Gun Walker, Hunter, Scourge) all carry AIRCRAFT 150% and STRUCTURE VEHICLE 30%, so a native Scrin gun walker bounces off tanks and buildings (70 x 25% x 30% = about 5 per hit). The Shard Walker has AIRCRAFT 200% and no vehicle scalar, so it deals 160 x 25% = 40 to a tank. Adding the native 30% brings it to 12, in line with "an infantry gun should not hurt a tank". The anti-air trim follows your N4 answer: 200% to 125% (inside the 100 to 125 range you were offered). Effect: anti-air DPS 614 to about 384 (846 to about 529 with Blue Ichor); the native Stingray ($1,200) does 666 to 1,000 against air and infantry, so the Walker no longer out-damages every native Scrin anti-air unit. The native convention is 150%; I stayed with 125% because you chose the lower range and the Walker's base DPS is about 1.9 times the Gun Walker's. Base DPS is not touched (not requested; see section 5).

**The Phantasm is the anti-vehicle laser walker.** LASER stays LASER (anti-vehicle, per D3), and at LASER 100 on GenericVehicleArmor it keeps its role against tanks. Against infantry, LASER about 20 turns a 115 tick into about 23, so it stops deleting squads. Its native peer, the Tripod, and the Devourer both have `AntiMask = ANTI_GROUND ANTI_STRUCTURE`: they cannot shoot air. The Phantasm also hits airborne vehicles. That breaks "a tank-killer needs a dedicated anti-air partner", and the v2 report already named the imported-anti-air collapse. I list it as an optional line because it is a weapon-mask change, not a damage type or armor change; you decide. Tick rate stays unmeasured (live test).

**The Dominator Ravager (epic) takes the catch-all BLAST.** BLAST 10 means artillery does 10% to a 16,500-HP epic. D1 and your remark "check what units have too high Blast resistance" make 10 wrong. I propose 50, the same as the native Scrin epic row, with LASER kept at the Resonance 24 (D1). I kept its own template instead of moving it to AlienEpicVehicleUnitArmor, because that template is shared with the native Eradicator and Annihilator and your D1 only says imported epics keep Resonance LASER; moving it would either change the Dominator's LASER (24 to 33) or give the natives 24. The four physical rows (29/23/7/7 against 33/25/12/8) already sit within a few points, so no change there. Its weapons stay: the LASER blaster does 3,250 per 6 s, the same kind of one-shot as the native Planetary Annihilator's 3,000 CANNON megalaser, so it is not a catch-all-breaking free hit; its ROCKET and LASER sweep types already resolve through Firestorm rows.

**The Demeter Tank is already counter-correct.** CANNON with INFANTRY 25% and AIRCRAFT 150% is the Firestorm pattern. Only the armor moves.

**Native Scrin flame and artillery (D2, D4).** No Scrin flame weapon needs switching: Corrupter, Contaminator, Irradiator, Spore Pod and Wraith are already GRENADE; no imported Scrin weapon is BLAST. Native Scrin artillery candidates, listed for your approval: the Devastator Warship (GRENADE 450 to 475, range 600, ground and structure only) is the only real one; the Ground Shaker (GRENADE 300 sweep) is a short-range sonic unit. I recommend leaving the Devastator on GRENADE: it already hurts tanks at 25%, infantry at 75% and structures at 100%, so it is not a free hit. That line reads "No modifications necessary"; say so if you want it as BLAST.

## 3. Effective health, before and after (HP unchanged)

| Unit | vs BLAST | vs LASER | vs CANNON, ROCKET, GRENADE, GUN |
|---|---|---|---|
| Shard Walker | 6,333 to 5,182 | 3,167 to 2,850 | unchanged |
| Shard Walker, shield state | 14,250 to 11,400 | 7,125 to 6,333 | unchanged |
| Phantasm | 15,556 to 12,727 | 7,778 to 7,000 | unchanged |
| Demeter Tank | 6,667 to 5,455 | 3,333 to 3,000 | unchanged |
| Demeter Tank, shield state | 15,000 to 12,000 | 7,500 to 6,667 | unchanged |
| Dominator Ravager | 165,000 to 33,000 | 68,750 (unchanged) | unchanged |

Only the Dominator moves a lot, on purpose (D1); at 33,000 effective BLAST HP it is still the sturdiest unit in the game against artillery by a wide margin. The other three lose 10 to 20 percent against the two new damage types, which is the small, intended effect of moving to the native class.

## 4. Upgrades and abilities checked

- **Minor Forcefield** (`Upgrade_AlienMinorForcefieldGenerator`) sets SHIELDBODY_ENABLED, which swaps the Shard Walker and Demeter to the ShieldBody armor set: that set must keep its ratio to the new base rows, hence LASER 45, BLAST 25. The Phantasm and Dominator have no armor swap (the Phantasm's Reactor Forcefield sets the same flag but only drives the shield pool). Native Scrin units use the shield pool only; the imports get pool plus armor swap. That doubled benefit is an existing difference I did not change.
- **Blue Ichor** raises Shard Walker GUN 160 to 220 and Demeter shards; types unchanged.
- **Planetary Devastation / Ion EMP Storm** raise the Phantasm's LASER 115 to 140 and 175 and add gravity slows; types unchanged, so the new rows apply.
- **Multifunction Upgrade Center** armor modifier is a flat damage-taken multiplier, independent of type.
- **Mirror plating** reflects LASER on GDI targets (REFLECTED 50 rows); Phantasm and Dominator lasers stay LASER, so the interaction is preserved.
- **Dominator's Descent** summons Demeter Tanks (`OCL_SummonDominatorsDescentAlienDemeterTank`): the Demeter is reachable only through the Dominator, which nothing builds. The meteor's own damage type was not extracted.

## 5. Open points for the owner (not blocking)

1. Dominator Ravager and Demeter Tank have no producer, so they are unreachable in play. The earlier "retired units" answer stands; I did not propose giving them one.
2. Shard Walker base DPS (about 307) is about 1.9 times the Gun Walker's at 1.29 times the price. Your N4 answer covers only the anti-air bonus; say so if you want base damage trimmed too.
3. The Phantasm sweep tick rate and whether Descent's meteor deals damage are untested; both need a live test.
4. Native Scrin units pick up the new BLAST and LASER rows through shared armor templates (GenericVehicleArmor BLAST 55 makes every native Scrin vehicle sturdier against imported artillery). The merge reconciles the shared rows with GDI and Nod.
