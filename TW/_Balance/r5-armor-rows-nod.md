# R5 armor rows: Nod roster

Proposed LASER and BLAST percent (percent of damage taken) for every armor template the Nod roster uses. One line each.
Principle (owner D3): LASER is anti-vehicle, about 15 to 20 on infantry and 100 on vehicles; BLAST is the catch-all, 40 to 75 on every armor, no hard counter and no free hit.
Epics keep Resonance LASER (D1). "Changed" lists other rows that move with the class change; everything not listed stays. Suggestions only.

## Native Firestorm armors (these gain LASER and BLAST rows they never had; today both read 100 by Default)

GenericInfantryArmor | LASER 15, BLAST 60 | (CANNON 15 is the model for LASER)
GenericLightInfantryArmor | LASER 20, BLAST 65 | (CANNON 20)
GenericArmoredSoldierArmor | LASER 15, BLAST 60 | today both land at 50 through its hidden Default; Default 50 stays for other types
GenericHeavyTrooperArmor (and the TiberiumInfused variant) | LASER 10, BLAST 50 | (CANNON 5)
NODCyborgInfantryArmor | LASER 60, BLAST 75 | (CANNON 60, cyborgs resist anti-vehicle types)
NODHeavyCyborgArmor | LASER 60, BLAST 75 | Obliterator, Reaper, Cyborg Commando, Enlightened
GenericLightVehicleArmor (and _NoDA) | LASER 100, BLAST 60 | Terror Drone, Mantis
GenericVehicleArmor (and _DozerBlade, _NoDA, _TiberiumInfused) | LASER 100, BLAST 50 | the tank class; Widow, Raider, Scorpion, Stealth, Indra, Specter, Flame Tanks and every imported tank landing here
GenericMCVArmor | LASER 100, BLAST 50 | MCV
GenericAircraftArmor | LASER 100, BLAST 75 | Cobra, Harpy, Siren, Viper, Mantis and every native aircraft
NODEpicVehicleUnitArmor | LASER 30, BLAST 40 | Redeemer; also becomes the Montauk's class; epics keep the Resonance LASER 30 (D1), BLAST at the low end of the catch-all band
GenericBuildingArmor | LASER 75, BLAST 75 | Incinerator Tower and every native structure; Trebuchet joins it

## Imported (FSC_) armors the roster uses

FSC_GenericHeavyAircraftArmor | LASER 75, BLAST 65 (unchanged) | Basilisk, Salamander; Q13 ladder stays open, HP is trimmed instead
FSC_GenericWalkerArmor | retired: units move to GenericVehicleArmor, so LASER 100, BLAST 50 | Purifier (only BLAST changes, 35 to 50)
FSC_GenericWalkerArmor_NODCenturion | retired: Centurion moves to GenericVehicleArmor, so LASER 100, BLAST 50 | changed CANNON 90 to 100, ROCKET 65 to 75, GRENADE and GUN 15 to 25, Default 105 to 100
FSC_GenericWalkerArmor_Superheavy | retired for the Eiffel: GenericVehicleArmor, so LASER 100, BLAST 50 | changed CANNON 80 to 100, ROCKET 65 to 75, GRENADE and GUN 15 to 25 (the Mastodon is the GDI lane's)
FSC_GenericVehicleArmor_NODUnderminer | LASER 85, BLAST 50 | changed from 100 and 35; all other rows already equal GenericVehicleArmor (owner N3: "reasonable %")
FSC_NODMontaukArmor | retired: NODEpicVehicleUnitArmor, so LASER 30, BLAST 40 | changed CANNON 28 to 30, ROCKET 20 to 22, GRENADE 5 to 7, GUN 5 to 4, side/rear 100/150 to 110/150
FSC_NODMontaukArmor_SPUltimateDefence | LASER 24, BLAST 32 | 80% of the Epic rows: CANNON 24, ROCKET 18, GRENADE 6, GUN 3 (today 22/10/4/3)
FSC_NODRedeemerArmor | LASER 30 (unchanged), BLAST 40 | only BLAST changes, from 7; Meta Unit
FSC_GenericCrawlerArmor | LASER 60 (unchanged), BLAST 50 | changed BLAST 15 to 50, GRENADE 10 to 25; the three Nod crawlers (and the GDI crawlers, which are the GDI lane's)
FSC_GenericAdvancedDefenseStructureArmor | LASER 60 (unchanged), BLAST 60 (unchanged) | changed ROCKET 25 to 35, GUN 10 to 25 (owner's Q9); Obelisk, Flame Column
FSC_GenericAdvancedDefenseStructureAntiReflectorArmor | LASER 35 (unchanged), BLAST 60 (unchanged) | changed CANNON 25 to 50, ROCKET 15 to 35, GUN 10 to 25 (owner's Q9); REFLECTED 50 and FORCE 50 stay; Ignitor
FSC_GenericDefenseStructureArmor | retired: GenericBuildingArmor, so LASER 75, BLAST 75 | changed BLAST 90 to 75; Trebuchet
FSC_GenericMediumInfantryArmor_NODTiberiumInfusion | retired: GenericArmoredSoldierArmor, so LASER 15, BLAST 60 | changed CANNON 5 to 10, ROCKET 50 to 15; TIBERIUM 0 stays (use the TiberiumInfused variant of the native armor); Templar
FSC_NODCyborgCommandoArmor, FSC_NODHighConfessorArmor (and its TiberiumInfusion variant) | unchanged | retired units (Q14), no line proposed

## Not changed on purpose

FSC_GenericAircraftArmor_GDIMirrorPlating and the other mirror or anti-reflector rows (LASER 90, REFLECTED 50) are untouched: the owner wants LASER resistance and reflection kept.
