# Unit Overhaul Proposal (Round 5)

Merged by the reviewer from `r5-proposal-gdi.md`, `r5-proposal-nod.md` and `r5-proposal-scrin.md`. Suggestions only: nothing is implemented until you approve a line. Fill the Approve column (Y or N). Reasoning is in the `r5-notes-*.md` files in `Tiberium_Noon/TW\_Balance\`. No range is changed anywhere.

105 lines: GDI 50, Nod 45, Scrin 10; 54 read "No modifications necessary".

## ADDENDUM: owner decisions after reading this proposal (2026-11-12)

1. **Sonic weapons change from GRENADE to BLAST** (mid-term, "it makes more sense considering the tactical element, and it makes all-sonic playstyles possible for GDI players"). Applies to the native Sonic Tank,
   Disruptor and every other GRENADE sonic weapon, including the sonic weapons and variants on the Mammoth, Predator and other units; the Zone Shatterer's base sweep (the native Sonic Tank's 800 GRENADE sweep) and its variants follow.
   **Not yet listed line by line**: the next pass finds every sonic weapon and proposes its line. The native Juggernaut to BLAST is already in this file.
2. **Juggernaut BLAST: intended.** Damage against tanks rises from 148 to 296 per second (187 to 375 per shell on a Predator). No trim to 650.
3. **Flame weapons: the GRENADE switch is REVERSED.** Flame weapons stay BLAST ("this is really an armor-focused meta right now"). The lines marked **[SUPERSEDED]** below, the "Flame weapons switched to GRENADE" table and
   summary item 4 are cancelled. Native flame weapons (already GRENADE) are not touched by this note. The other changes on those units (armor rows, HP, the native Flame Tank's 75% vehicle scalar) are unchanged.
   **Native flame weapons become BLAST too** (owner, later note): the native Flame Tank (Mk I), the Black Hand's flamethrower, the Avatar's flame upgrade and every other native flame weapon move from GRENADE to BLAST, so all flame is BLAST. Not yet listed line by line; the next pass finds every flame weapon and proposes its line. This replaces the sentence above saying native flame weapons are not touched.
   Consequence to check: Flame Tank MK.II against vehicles stays about half of today's damage (BLAST 55 on vehicles instead of 100) rather than falling to about 235.
4. **FINAL PASS before approval: BLAST resistance up by 10 points across the board** (owner: "since a lot of units now do blast, we want to increase blast resistance in general to favour the tactical elements"),
   done by changing the default armor classes, so a 50 becomes 40 (damage taken falls by 10 points). Not yet applied to the lines below: a last pass recomputes every BLAST figure in this file (armor rows, the imported armors that carry BLAST rows,
   and the unit lines that quote a BLAST number) and re-checks any damage figure raised to compensate (Basilisk, Rhino Deployed). Expected result on the reconciled native rows:

   | Native armor | BLAST now proposed | BLAST after the pass |
   |---|---|---|
   | GenericInfantryArmor, GDICommandoArmor, GenericArmoredSoldierArmor | 60 | 50 |
   | GenericLightInfantryArmor | 65 | 55 |
   | GenericHeavyTrooperArmor | 55 | 45 |
   | NODCyborgInfantryArmor, NODHeavyCyborgArmor | 75 | 65 |
   | AlienBuzzer / Hunter / Ravager | 65 / 60 / 70 | 55 / 50 / 60 |
   | GenericLightVehicleArmor, hover (Scrin) | 60 | 50 |
   | GenericVehicleArmor, GenericMCVArmor | 55 | 45 |
   | GenericAircraftArmor | 75 | 65 |
   | GDIAircraftCeramicArmor | 85 | 75 |
   | Epic vehicle armors (GDI, Nod, Scrin), EpicAircraftUnitArmor | 50 | 40 |
   | GenericBuildingArmor, GenericMediumBuildingArmor | 75 | 65 |

   Imported armors with BLAST rows move by the same 10 points. Effect on the examples quoted here: the Specter against a tank drops from about 600 to about 540 (1,200 x 45%), a Juggernaut shell on a Predator from 375 to about 340.
   **The pass stacks on top of the proposed changes, it does not replace them** (owner). Worked example, the Centurion: its BLAST goes from 25 (Superheavy-style walker armor) to the Vehicle class value when it moves to GenericVehicleArmor (its line says 50; the reconciled class row is 55), which lowers its BLAST resistance, and then the +10 pass brings the class to 45. Net 25 to 45: still less resistant than today, but the class itself is tougher against BLAST by 10 than the proposal first said. The same stacking applies to every unit that changes class. The pass will quote one final BLAST figure per unit line.
   Watch that no hard counter reappears (very low BLAST rows such as the Zone Lancer Deployed 45 to 35); the pass reports any row that ends up below 30.

## Summary: the ten biggest changes

1. **LASER and BLAST rows for every Firestorm armor.** LASER follows the armor's cannon row (about 100 on vehicles, 15 to 20 on infantry, epics keep their Resonance LASER); BLAST becomes the 50 to 75 catch-all. Imported tanks no longer delete infantry; artillery is no longer a free hit.
2. **Imported armors move to native classes** (HP unchanged): Mammoth EP1, Eiffel, Centurion, Purifier, Shard Walker, Phantasm and Demeter to GenericVehicleArmor; Zone Enforcer and Lancer to GenericHeavyTrooperArmor; Templar to GenericArmoredSoldierArmor; Montauk to the Nod epic class; Hammerhead EP1 to native aircraft; Arcus to the epic-aircraft class. Effective health falls on many of them, as intended.
3. **Retypes:** Specter, native Juggernaut and Basilisk lasers become BLAST; Templar laser becomes GUN (Viper stays LASER).
4. **[CANCELLED, see Addendum] Flame weapons to GRENADE:** Flame Tank MK.II, Devil's Tongue, Offensive Crawler, Flame Column, Viper Thermal Projector (all Nod; GDI and Scrin have none). The native Flame Tank gains a 75% vehicle scalar.
5. **Mastodon:** its own armor class, CANNON 80 to 60, HP 15,000 to 11,250 (same cannon effective health).
6. **Mammoth EP1** stays at its original 3,000 and moves to GenericVehicleArmor.
7. **Imported aircraft HP trim:** Hurricane, Orca EP1, Basilisk, Cobra, Harpy, Salamander, Siren, Viper.
8. **Q9 defenses:** Arbalest, Arbiter, Avalanche, Ignitor, Obelisk, Flame Column get native-like physical resistance, no range changes.
9. **Scrin:** Shard Walker anti-air scalar 200% to 125% plus the native Scrin 30% vehicle/structure scalar; Dominator Ravager BLAST 10 to 50.
10. **Smaller number moves:** Sheppard CANNON +10%, Rhino Deployed BLAST 2,400 to 3,600, Stealth Tank MK.II 2,000 to 2,200, Underminer LASER 100 to 85, epic BLAST rows set to 50.

## Unit lines

| Faction | Unit | Proposed change | Approve |
|---|---|---|---|
| GDI | Arbalest (FSC_GDIArbalest) | Armor: CANNON 25>50, ROCKET 15>35, GUN 10>25 (Q9, no range change); Arbalest ArmorUP variant follows (see armor rows); ally aura AttributeModifier_GDIArbalestArmorUpAura ARMOR 50%>75% (allies take 75% instead of 50%, Q9); LASER 35 and BLAST 60 stay. | |
| GDI | Arbiter (FSC_GDIArbiter) | Armor: CANNON 25>50, ROCKET 15>35, GUN 10>25 (Q9, no range change); LASER 35 and BLAST 60 stay; weapon unchanged. | |
| GDI | Arcus (FSC_GDIArcus) | Armor class moves to the epic-aircraft class: CANNON/ROCKET/GRENADE/GUN 35>50, BLAST 35>50, LASER 50 stays; HP 19,500 stays (the armor move already cuts its EHP 30%); mirror-plating variant follows. | |
| GDI | Armadillo (FSC_GDIArmadillo, _Elite, _Heroic) | No modifications necessary | |
| GDI | Armadillo Deployed (FSC_GDIArmadillo_Deployed, _Elite, _Heroic) | No modifications necessary | |
| GDI | Avalanche (FSC_GDIAvalanche) | Armor: ROCKET 25>35, GUN 10>25 (Q9, no range change); CANNON 50, GRENADE 50, LASER 60, BLAST 60 stay; weapon unchanged (BLAST). | |
| GDI | AA Scout (FSC_GDIAAScout) | No modifications necessary | |
| GDI | Bulldog (FSC_GDIBulldog) | Armor GenericLightVehicleArmor > FSC_GenericLightVehicleArmor_HoverTech (existing class): GUN 50>30, ROCKET 75>80, LASER 100>110, BLAST new 65; mirror-plating variant follows its base; HP, price, weapons unchanged. | |
| GDI | Colossus (FSC_GDIColossus) | Armor FSC_GenericWalkerArmor (shared): BLAST 35>55; LASER 100 stays. | |
| GDI | Defensive Crawler (FSC_GDIDefensiveCrawler, _TransformingToVehicle, _Deployed) | Armor FSC_GenericCrawlerArmor (shared): BLAST 15>55, LASER 60 stays; deployed form FSC_GenericStructureArmor: BLAST 90>70. | |
| GDI | Offensive Crawler (FSC_GDIOffensiveCrawler, _TransformingToVehicle, _Deployed) | Armor FSC_GenericCrawlerArmor (shared): BLAST 15>55, LASER 60 stays; deployed form FSC_GenericStructureArmor: BLAST 90>70; weapon stays BLAST. | |
| GDI | Support Crawler (FSC_GDISupportCrawler, _TransformingToVehicle, _VehicleToStructureAircraft, _VehicleToStructureVehicle, _StructureAircraft, _StructureVehicle) | Armor FSC_GenericCrawlerArmor (shared): BLAST 15>55, LASER 60 stays; deployed forms FSC_GenericStructureArmor: BLAST 90>70. | |
| GDI | Hammerhead EP1 (FSC_GDIHammerhead_EP1) | Armor FSC_GenericHeavyAircraftArmor (65% everywhere) > GenericAircraftArmor (100%); mirror-plating variant (80%) > FSC_GenericAircraftArmor_GDIMirrorPlating; HP 7,500 stays (the armor move is already a 35% EHP trim; no second trim). | |
| GDI | Hunter Tank (FSC_GDIHunterTank) | No modifications necessary | |
| GDI | Hurricane (FSC_GDIHurricane) | HP 2,800>2,500 (moderate air trim; matches the native Hammerhead at the same price); armor already native 100%. | |
| GDI | Juggernaut EP1 (FSC_GDIJuggernaught_EP1) | Armor FSC_GenericWalkerArmor (shared): BLAST 35>55; mirror-plating variant BLAST 35>55; weapons stay BLAST/CANNON. | |
| GDI | Mammoth MKIV (FSC_GDIMammothMKIV) | Armor FSC_GDIMammothMKIVArmor: BLAST 10>55, LASER 42 stays (epic, D1); no construct command exists, so no in-game effect today. | |
| GDI | Mammoth Tank EP1 (FSC_GDIMammothTank_EP1) | Armor FSC_GenericVehicleArmor_Superheavy > GenericVehicleArmor (CANNON 80>100, ROCKET 65>75, GRENADE 15>25, GUN 15>25, LASER 80>100, BLAST 25>55); mirror-plating variant > FSC_GenericVehicleArmor_GDIMirrorPlating; price stays 3,000 (original verified in the data; the 4,200 plan was never applied); HP 15,500 stays. | |
| GDI | Mastodon (FSC_GDIMastodon) | New Mastodon-only armor class (copy of Superheavy walker): CANNON 80>60, BLAST 25>55, others unchanged; HP 15,000>11,250 (same effective health against cannons, Q6). | |
| GDI | Orca EP1 (FSC_GDIOrca_EP1) | HP 2,400>2,200 (moderate air trim; matches the native Orca); armor already native 100%. | |
| GDI | Paladin, aircraft (FSC_GDIPaladin) | No modifications necessary | |
| GDI | Paladin Tank (FSC_GDIPaladinTank) | No modifications necessary | |
| GDI | Rhino (FSC_GDIRhino, _Elite, _Heroic) | No modifications necessary | |
| GDI | Rhino Deployed (FSC_GDIRhino_Deployed, _Elite, _Heroic) | BLAST 2,400>3,600 on RhinoArtilleryCannon and its SeismicMunition variant (sonic artillery confirmed weak per dollar); splash radius and range unchanged. [re-check after the sonic change] | |
| GDI | Sheppard Tank (FSC_GDISheppardTank) | CANNON 450>500 and the Railgun variant 600>660 (about +10%, closes half of the damage gap to the Predator the owner suspected); HP, price, range unchanged. | |
| GDI | Shockwave (FSC_GDIShockwave) | No modifications necessary | |
| GDI | Thunderhead (FSC_GDIThunderhead, _Elite, _Heroic, _Deployed) | Armor FSC_GenericVehicleArmor_HeavyHoverTech: BLAST 40>55 (D1 audit: resistance not justified); mirror-plating variant BLAST 40>55; LASER 105 stays; weapons stay LASER/ROCKET. | |
| GDI | Titan EP1 (FSC_GDITitan_EP1) | No modifications necessary (retired and deleted per the owner) | |
| GDI | Wolf (FSC_GDIWolf) | No modifications necessary | |
| GDI | Zone Enforcer Squad (FSC_GDIZoneEnforcerSquad, FSC_GDIZoneEnforcer) | Armor FSC_GenericHeavyInfantryArmor > GenericHeavyTrooperArmor (GUN 90>100, ROCKET 15>10, SNIPER 85>75, GRENADE 75 and CANNON 5 stay, LASER 90>15, BLAST 90>60); HP unchanged; PIERCE minigun nugget untouched. | |
| GDI | Zone Lancer Squad (FSC_GDIZoneLancerSquad, FSC_GDIZoneLancer) | Armor > GenericHeavyTrooperArmor as the Enforcer (LASER 90>15, BLAST 90>60); Deployed variant rows: LASER 65>10, BLAST 65>45, GRENADE 50 and GUN 50 stay; HP unchanged. | |
| GDI | Zone Shatterer (FSC_GDIZoneShatterer) | No modifications necessary | |
| GDI | Supply Airlift (FSC_SupplyAirliftGDI) | No modifications necessary | |
| GDI | Supply Departure (FSC_SupplyDepartureGDI) | No modifications necessary | |
| GDI | Armadillo, base (GDIArmadillo) | No modifications necessary | |
| GDI | Commando (GDICommando_EA) | No modifications necessary | |
| GDI | Disruptor (GDIDisruptor) | No modifications necessary | |
| GDI | Jetpack Trooper (GDIJetpackTrooper) | No modifications necessary | |
| GDI | MCV (GDIMCV) | No modifications necessary | |
| GDI | Orca Battle Fortress (GDIOrcaBattleFortress) | No modifications necessary | |
| GDI | Titan 1.12 (GDITitan) | No modifications necessary | |
| GDI | Zone Defender Squad (GDIZoneDefenderSquad) | No modifications necessary | |
| GDI | Juggernaut (GDIJuggernaught) | Weapon GDIJuggernaughtArtillery damage type GRENADE>BLAST (D2); damage 750, range and splash stay. | |
| GDI | Sonic Tank (GDISonicTank) | No modifications necessary | |
| GDI | Predator (GDIPredator) | No modifications necessary | |
| GDI | Falcon (GDIFalcon) | No modifications necessary | |
| GDI | Kodiak (GDIKodiak) | No modifications necessary | |
| GDI | Mammoth MK2 (GDIMammothMK2) | No modifications necessary | |
| GDI | MARV (GDIMARV) | No modifications necessary | |
| GDI | Ripple Rocket Battery (GDIRippleRocketBattery) | No modifications necessary | |
| Nod | Basilisk (FSC_NODBasilisk) | Both laser weapons (A and B, incl. Millennium Lasers variants) LASER to BLAST; damage 900 to 1,200 (Millennium 1,000 to 1,300) so it still hurts tanks after the BLAST 50 row; HP 8,000 to 7,000 | |
| Nod | Cobra (FSC_NODCobra) | HP 3,750 to 3,400 | |
| Nod | Harpy (FSC_NODHarpy) | HP 2,000 to 1,800 | |
| Nod | Salamander (FSC_NODSalamander) | HP 7,500 to 6,500 | |
| Nod | Siren (FSC_NODSiren) | HP 2,600 to 2,400 | |
| Nod | Viper (FSC_NODViper) | HP 2,200 to 2,000; Thermal Projector (flame variant) BLAST 5 to GRENADE; laser stays LASER **[SUPERSEDED for the Thermal Projector retype only: stays BLAST; HP change stands]** | |
| Nod | Supply Airlift / Supply Departure (FSC_SupplyAirliftNOD, FSC_SupplyDepartureNOD) | No modifications necessary | |
| Nod | Centurion (FSC_NODCenturion) | Armor to GenericVehicleArmor (BLAST 25 to 50, LASER 90 to 100, CANNON 90 to 100); no HP, weapon or price change | |
| Nod | Eiffel (FSC_NODEiffel) | Armor to GenericVehicleArmor (EHP vs cannon 17,500 to 14,000, BLAST 25 to 50); no HP, weapon or price change | |
| Nod | Montauk (FSC_NODMontauk) | Armor to NODEpicVehicleUnitArmor rows (30/22/7/4, LASER 30), BLAST 7 to 40; Ultimate Defence variant to 80% of those rows (BLAST 32); no HP change | |
| Nod | Meta Unit (FSC_NODMetaUnit) | Armor BLAST 7 to 40 (its LASER 30 and 30/22/7/4 rows already match the native Nod epic) | |
| Nod | Purifier (FSC_NODPurifier) | Armor to GenericVehicleArmor (only BLAST 35 to 50 changes); Millennium Lasers LASER weapon stays | |
| Nod | Underminer (FSC_NODUnderminer) | Armor rows rebased on GenericVehicleArmor: LASER 100 to 85, BLAST 35 to 50; weapons stay LASER and ROCKET | |
| Nod | Widow (FSC_NODWidow) | No modifications necessary | |
| Nod | Raider Tank MK.II (FSC_NODRaiderTank_EP1) | No modifications necessary | |
| Nod | Scorpion Tank MK.II (FSC_NODScorpionTank_EP1) | No modifications necessary | |
| Nod | Stealth Tank MK.II (FSC_NODStealthTank_EP1) | Price 2,000 to 2,200 (owner's Q10 Option B); no HP change | |
| Nod | Flame Tank MK.II (FSC_NODFlameTank_EP1) | Flamer BLAST to GRENADE, incl. Purifying Flame variant (damage unchanged; vs vehicles DPS 941 to about 235) **[SUPERSEDED: flame stays BLAST, see Addendum]** | |
| Nod | Devil's Tongue (FSC_NODDevilsTongue) | Flame weapon BLAST to GRENADE, incl. Purifying Flame variant (damage unchanged) **[SUPERSEDED: flame stays BLAST, see Addendum]** | |
| Nod | Indra (FSC_NODIndra) | No modifications necessary | |
| Nod | Mantis (FSC_NODMantis) | No modifications necessary | |
| Nod | Bunker Truck (FSC_NODBunkerTruck) | No modifications necessary | |
| Nod | Offensive Crawler (FSC_NODOffensiveCrawler, incl. TransformingToVehicle) | Flame weapon FLAME to GRENADE (both variants); crawler armor BLAST 15 to 50, GRENADE 10 to 25 **[SUPERSEDED for the flame retype only: weapon stays as it is today; armor change stands]** | |
| Nod | Defensive Crawler (FSC_NODDefensiveCrawler, incl. TransformingToVehicle) | Crawler armor BLAST 15 to 50, GRENADE 10 to 25 | |
| Nod | Support Crawler (FSC_NODSupportCrawler, incl. both VehicleToStructure forms) | Crawler armor BLAST 15 to 50, GRENADE 10 to 25 | |
| Nod | Flame Column (FSC_NODFlameColumn) | Launcher BLAST to GRENADE, both nuggets, incl. Firestorm Ignition variant; armor ROCKET 25 to 35, GUN 10 to 25 **[SUPERSEDED for the weapon retype only: stays BLAST; armor change stands]** | |
| Nod | Ignitor (FSC_NODIgnitor) | Armor CANNON 25 to 50, ROCKET 15 to 35, GUN 10 to 25 (owner's Q9 numbers); weapon stays CANNON+BLAST | |
| Nod | Obelisk of Revelation (FSC_NODObeliskOfRevelation) | Armor ROCKET 25 to 35, GUN 10 to 25 (owner's Q9 numbers); weapon stays LASER | |
| Nod | Trebuchet Battery (FSC_NODTrebuchetBattery) | Armor to GenericBuildingArmor (BLAST 90 to 75, all else equal); weapon stays ROCKET | |
| Nod | Templar Squad (FSC_NODTemplarSquad, soldier FSC_NODTemplar) | Laser LASER to GUN (all ten nuggets, incl. Millennium Lasers variant); armor to GenericArmoredSoldierArmor rows (CANNON 5 to 10, ROCKET 50 to 15, LASER 100 to 15, BLAST 80 to 60); no HP change | |
| Nod | Cyborg Commando MK.II (FSC_NODCyborgCommando_EP1) | No modifications necessary | |
| Nod | Enlightened Squad (FSC_NODEnlightenedSquad, soldier FSC_NODEnlightened) | No modifications necessary | |
| Nod | High Confessor (FSC_NODHighConfessor) | No modifications necessary | |
| Nod | Reaper Squad (FSC_NODReaperSquad) | No modifications necessary | |
| Nod | Specter (NODSpecterArtillery) | Cannon CANNON to BLAST, incl. the Firestorm Ignition variant (damage 1,200 unchanged; vs tanks 1,200 to 600, vs infantry 180 to 720) | |
| Nod | Flame Tank (NODFlameTank) | Add a 75% scalar against VEHICLE on both flamers (vs vehicles about 346 to 260 DPS); stays GRENADE | |
| Nod | Black Hand Squad (NODBlackHandSquad) | No modifications necessary | |
| Nod | Avenger Tank (NODAvengerTank) | No modifications necessary | |
| Nod | Toxin Tank (NODToxinTank) | No modifications necessary | |
| Nod | Spider Drone (NODSpiderDrone) | No modifications necessary | |
| Nod | Terror Drone (NODTerrorDrone) | No modifications necessary | |
| Nod | Obliterator (NODObliterator) | No modifications necessary | |
| Nod | Decimator Squad (NODDecimatorSquad) | No modifications necessary | |
| Nod | MCV (NODMCV) | No modifications necessary | |
| Nod | Mantis aircraft (NODMantis) | No modifications necessary | |
| Scrin | Shard Walker (FSC_AlienShardWalker) | Armor FSC_GenericAlienVehicleArmor becomes native GenericVehicleArmor (LASER 90 to 100, BLAST 45 to 55); shielded armor LASER 40 to 45, BLAST 20 to 25; weapon AIRCRAFT scalar 200% to 125% (your N4); add the native Scrin gun scalar STRUCTURE VEHICLE 30% | |
| Scrin | Phantasm (FSC_AlienPhantasm) | Armor FSC_GenericAlienVehicleArmor becomes native GenericVehicleArmor (LASER 90 to 100, BLAST 45 to 55); sweep stays LASER (anti-vehicle); optional, your call: sweep AntiMask loses ANTI_AIRBORNE_VEHICLE, as on the native Tripod | |
| Scrin | Dominator Ravager (AlienDominatorRavager) | Armor FSC_AlienDominatorRavagerArmor BLAST 10 to 50 (your D1); LASER 24 and the other rows stay | |
| Scrin | Demeter Tank (AlienDemeterTank) | Armor FSC_GenericAlienVehicleArmor becomes native GenericVehicleArmor (LASER 90 to 100, BLAST 45 to 55); shielded armor LASER 40 to 45, BLAST 20 to 25; weapons unchanged | |
| Scrin | Annihilator Tripod (AlienAnnihilatorTripod) | No modifications necessary | |
| Scrin | Gun Walker (AlienGunWalker) | No modifications necessary | |
| Scrin | Eradicator Hexapod (AlienEradicatorHexapod) | No modifications necessary | |
| Scrin | Planetary Annihilator (AlienPlanetaryAnnihilator) | No modifications necessary | |
| Scrin | Devastator Warship (AlienDevastatorWarship) | No modifications necessary | |
| Scrin | Corrupter (AlienCorrupter) | No modifications necessary | |

## Reconciled armor rows

One row set per shared armor template. LASER and BLAST are percent of damage taken; other rows move only where noted. Where the three factions' files differed, the choice and reason are given.

### Native Firestorm armors (gain rows they never had)

| Armor | LASER | BLAST | Note |
|---|---|---|---|
| GenericInfantryArmor (and _TiberiumInfused) | 15 | 60 | GDI/Nod 15/60; Scrin asked 20/65, set to match (follows CANNON 15) |
| GenericLightInfantryArmor | 20 | 65 | follows CANNON 20 |
| GenericArmoredSoldierArmor (and _TiberiumInfused) | 15 | 60 | replaces the hidden Default 50 for these two types; Scrin's 10/55 raised to match |
| GenericHeavyTrooperArmor (and _TiberiumInfused) | 15 | 55 | reconciled: GDI 15/60, Nod 10/50, Scrin 10/55; LASER 15 keeps the owner's 15 to 20 infantry band, BLAST 55 is the middle |
| GDICommandoArmor | 15 | 60 | |
| NODCyborgInfantryArmor / NODHeavyCyborgArmor | 60 | 75 | cyborgs resist like their CANNON 60 |
| AlienBuzzerArmor / AlienHunterArmor / AlienRavagerArmor | 20 / 15 / 15 | 65 / 60 / 70 | Scrin walkers; follow their CANNON rows |
| GenericLightVehicleArmor (and _NoDA) | 100 | 60 | GDI and Nod agree |
| GenericVehicleArmor (and _NoDA, _DozerBlade, _TiberiumInfused) | 100 | 55 | reconciled: GDI 55, Scrin 55, Nod 50; 55 chosen (two of three, mid-band) |
| GenericHoverVehicleArmor_NoDA | 120 | 60 | Scrin hovers; their CANNON is 150 |
| GenericMCVArmor | 100 | 55 | same as the tank class |
| GenericHarvesterArmor / GenericExpansionUnitArmor | 90 / 100 | 55 / 75 | Scrin only |
| GenericAircraftArmor | 100 | 75 | reconciled: GDI 100, Nod 75, Scrin 70; 75 so no armor is a free hit |
| GDIAircraftCeramicArmor | 85 | 85 | follows the upgrade's own 85 pattern |
| EpicAircraftUnitArmor | 50 | 50 | flat class |
| GDIEpicVehicleUnitArmor | 42 | 50 | Mammoth MK2, MARV; epic BLAST reconciled: GDI 55, Scrin 50, Nod 40, all set to 50 (D1: catch-all, no unjustified resistance) |
| NODEpicVehicleUnitArmor | 30 | 50 | Redeemer, Montauk, Meta Unit; BLAST 40 raised to 50 as above |
| AlienEpicVehicleUnitArmor | 33 | 50 | Eradicator, Planetary Annihilator |
| GenericBuildingArmor | 75 | 75 | follows CANNON 75 |
| GenericMediumBuildingArmor | 100 | 75 | Scrin Portal, Reactor |

### Imported armors

| Armor | LASER | BLAST | Note |
|---|---|---|---|
| FSC_GenericAlienVehicleArmor | retired | retired | Shard Walker, Phantasm, Demeter use GenericVehicleArmor |
| FSC_GenericAlienUnit_ShieldBody | 45 | 25 | shielded state keeps its ratio to the new base rows |
| FSC_AlienDominatorRavagerArmor | 24 | 50 | BLAST from 10 (D1) |
| FSC_GDIMammothMKIVArmor | 42 | 50 | BLAST from 10; GDI proposed 55, set to 50 with the epics |
| FSC_NODMontaukArmor / FSC_NODRedeemerArmor | retired / 30 | retired / 50 | Montauk uses NODEpicVehicleUnitArmor; Ultimate Defence variant 24 / 40 (80% of the epic rows) |
| FSC_GenericVehicleArmor_NODUnderminer | 85 | 55 | owner N3 "reasonable %" |
| FSC_GenericWalkerArmor (and mirror plating) | 100 / 90 | 55 | Colossus, Juggernaut EP1; Purifier leaves for GenericVehicleArmor |
| FSC_GenericWalkerArmor_NODCenturion, _Superheavy (Eiffel) | retired | retired | those units use GenericVehicleArmor |
| FSC_GenericWalkerArmor_GDIMastodon (new) | 80 | 55 | the one new class; copy of Superheavy with CANNON 80 to 60 |
| FSC_GenericVehicleArmor_GDIMirrorPlating and variants (_FL, _GDIRhino, _HeavyHoverTech) | 85 to 90 (unchanged) | 55 | REFLECTED 50 kept |
| FSC_GenericVehicleArmor_MediumHoverTech (and mirror plating) | 110 / 90 | 50 | already in band |
| FSC_GenericVehicleArmor_HeavyHoverTech | 105 | 55 | Thunderhead; BLAST from 40 |
| FSC_GenericLightVehicleArmor_HoverTech / _GDIMirrorPlating | 110 / 90 | 65 | Bulldog, AA Scout |
| FSC_GenericCrawlerArmor | 60 | 55 | shared GDI and Nod crawlers (GDI 55, Nod 50; 55 chosen); Nod GRENADE 10 to 25 as proposed |
| FSC_GenericStructureArmor | 75 | 70 | deployed crawlers |
| FSC_GenericDefenseStructureArmor | retired | retired | Trebuchet moves to GenericBuildingArmor |
| FSC_GenericAdvancedDefenseStructureArmor | 60 | 60 | ROCKET 25 to 35, GUN 10 to 25 (Q9) |
| FSC_GenericAdvancedDefenseStructureAntiReflectorArmor (and Arbalest ArmorUP) | 35 (25) | 60 (50) | CANNON 25 to 50, ROCKET 15 to 35, GUN 10 to 25 (Q9); REFLECTED kept |
| FSC_GenericHeavyAircraftArmor | 75 | 65 | Basilisk, Salamander (GDI Hammerhead leaves it) |
| FSC_GenericAircraftArmor_GDIMirrorPlating | 75 | 100 | Hurricane, Orca EP1, Paladin, Hammerhead EP1 |
| FSC_GDIArcusArmor / FSC_GDIArcusMirrorPlatingArmor | 50 / 25 | 50 | every other row 35 to 50 |
| FSC_GenericHeavyInfantryArmor (and Lancer Deployed) | retired / 10 | retired / 45 | Enforcer and Lancer use GenericHeavyTrooperArmor |
| FSC_GenericMediumInfantryArmor_NODTiberiumInfusion | retired | retired | Templar uses GenericArmoredSoldierArmor |

Choices you may want to overrule: the single epic BLAST of 50 (files said 40, 50, 55); GenericAircraftArmor BLAST 75 (GDI said 100); GenericHeavyTrooperArmor LASER 15 (Nod said 10). Mirror-plating and anti-reflector resistance and REFLECTED rows are kept in intent.

## Native weapons retyped

| Weapon | From | To | Decision |
|---|---|---|---|
| Specter artillery cannon (NODSpecterArtillery, incl. Firestorm Ignition) | CANNON | BLAST | D4 |
| Juggernaut artillery (GDIJuggernaughtArtillery) | GRENADE | BLAST | D2 |

No other native artillery is proposed. The Scrin Devastator Warship (GRENADE 450 to 475, range 600) is listed for your approval and recommended to stay GRENADE.

## Imported weapons retyped

| Weapon | From | To |
|---|---|---|
| Basilisk lasers (both, incl. Millennium Lasers); damage raised to 900 to 1,200 (1,000 to 1,300) | LASER | BLAST |
| Templar laser (all ten nuggets, incl. Millennium Lasers) | LASER | GUN |

The Viper laser stays LASER (anti-vehicle).

## Flame weapons switched to GRENADE [CANCELLED, see Addendum: flame stays BLAST]

| Weapon | From |
|---|---|
| Flame Tank MK.II flamer (incl. Purifying Flame) | BLAST |
| Devil's Tongue (incl. Purifying Flame) | BLAST |
| Flame Column launcher, both nuggets (incl. Firestorm Ignition) | BLAST |
| Offensive Crawler flamer, both variants | FLAME |
| Viper Thermal Projector | BLAST |

Native flame weapons are already GRENADE; the native Nod Flame Tank also gains a 75% scalar against vehicles. GDI and Scrin have no flame weapon.

## New armor classes

Only one, in the spirit of "sparingly": **FSC_GenericWalkerArmor_GDIMastodon**, a Mastodon-only copy of the Superheavy walker armor (CANNON 80 to 60, BLAST 55). Everything else moves to an existing Firestorm class or keeps an existing template; Scrin needs none.

## Items for your attention

1. The Scrin Phantasm anti-air mask removal (like the native Tripod) is listed as your call.
2. The shared-template choices above.
3. Dominator Ravager has no producer; its Descent ability summons Demeter Tanks, so both are unreachable in play today.
4. Live tests still needed: Phantasm sweep tick, Shard Walker anti-air trim, Mastodon turrets, Basilisk as BLAST, Specter and Juggernaut as BLAST, upgrade interactions (Millennium Lasers, mirror plating, Minor Forcefield armor swap).
