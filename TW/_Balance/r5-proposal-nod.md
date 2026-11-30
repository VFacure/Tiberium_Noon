# R5 proposal: Nod roster

One line per unit, every unit of the Nod roster named once. Format: `Unit (id) | proposed change`. Suggestions only; the owner approves every line.
Evidence is in `r5-notes-nod.md`. The LASER and BLAST rows these lines rely on are in `r5-armor-rows-nod.md`.
No range is changed anywhere. No base HP is changed except the imported-aircraft trim the owner decided.
"Armor to GenericVehicleArmor" means: the unit's armor becomes the native tank armor, with the new LASER 100 and BLAST 50 rows.

## Imported Nod aircraft

Basilisk (FSC_NODBasilisk) | Both laser weapons (A and B, incl. Millennium Lasers variants) LASER to BLAST; damage 900 to 1,200 (Millennium 1,000 to 1,300) so it still hurts tanks after the BLAST 50 row; HP 8,000 to 7,000
Cobra (FSC_NODCobra) | HP 3,750 to 3,400
Harpy (FSC_NODHarpy) | HP 2,000 to 1,800
Salamander (FSC_NODSalamander) | HP 7,500 to 6,500
Siren (FSC_NODSiren) | HP 2,600 to 2,400
Viper (FSC_NODViper) | HP 2,200 to 2,000; Thermal Projector (flame variant) BLAST 5 to GRENADE; laser stays LASER
Supply Airlift / Supply Departure (FSC_SupplyAirliftNOD, FSC_SupplyDepartureNOD) | No modifications necessary

## Imported Nod vehicles and walkers

Centurion (FSC_NODCenturion) | Armor to GenericVehicleArmor (BLAST 25 to 50, LASER 90 to 100, CANNON 90 to 100); no HP, weapon or price change
Eiffel (FSC_NODEiffel) | Armor to GenericVehicleArmor (EHP vs cannon 17,500 to 14,000, BLAST 25 to 50); no HP, weapon or price change
Montauk (FSC_NODMontauk) | Armor to NODEpicVehicleUnitArmor rows (30/22/7/4, LASER 30), BLAST 7 to 40; Ultimate Defence variant to 80% of those rows (BLAST 32); no HP change
Meta Unit (FSC_NODMetaUnit) | Armor BLAST 7 to 40 (its LASER 30 and 30/22/7/4 rows already match the native Nod epic)
Purifier (FSC_NODPurifier) | Armor to GenericVehicleArmor (only BLAST 35 to 50 changes); Millennium Lasers LASER weapon stays
Underminer (FSC_NODUnderminer) | Armor rows rebased on GenericVehicleArmor: LASER 100 to 85, BLAST 35 to 50; weapons stay LASER and ROCKET
Widow (FSC_NODWidow) | No modifications necessary
Raider Tank MK.II (FSC_NODRaiderTank_EP1) | No modifications necessary
Scorpion Tank MK.II (FSC_NODScorpionTank_EP1) | No modifications necessary
Stealth Tank MK.II (FSC_NODStealthTank_EP1) | Price 2,000 to 2,200 (owner's Q10 Option B); no HP change
Flame Tank MK.II (FSC_NODFlameTank_EP1) | Flamer BLAST to GRENADE, incl. Purifying Flame variant (damage unchanged; vs vehicles DPS 941 to about 235)
Devil's Tongue (FSC_NODDevilsTongue) | Flame weapon BLAST to GRENADE, incl. Purifying Flame variant (damage unchanged)
Indra (FSC_NODIndra) | No modifications necessary
Mantis (FSC_NODMantis) | No modifications necessary
Bunker Truck (FSC_NODBunkerTruck) | No modifications necessary
Offensive Crawler (FSC_NODOffensiveCrawler, incl. TransformingToVehicle) | Flame weapon FLAME to GRENADE (both variants); crawler armor BLAST 15 to 50, GRENADE 10 to 25
Defensive Crawler (FSC_NODDefensiveCrawler, incl. TransformingToVehicle) | Crawler armor BLAST 15 to 50, GRENADE 10 to 25
Support Crawler (FSC_NODSupportCrawler, incl. both VehicleToStructure forms) | Crawler armor BLAST 15 to 50, GRENADE 10 to 25

## Imported Nod defenses

Flame Column (FSC_NODFlameColumn) | Launcher BLAST to GRENADE, both nuggets, incl. Firestorm Ignition variant; armor ROCKET 25 to 35, GUN 10 to 25
Ignitor (FSC_NODIgnitor) | Armor CANNON 25 to 50, ROCKET 15 to 35, GUN 10 to 25 (owner's Q9 numbers); weapon stays CANNON+BLAST
Obelisk of Revelation (FSC_NODObeliskOfRevelation) | Armor ROCKET 25 to 35, GUN 10 to 25 (owner's Q9 numbers); weapon stays LASER
Trebuchet Battery (FSC_NODTrebuchetBattery) | Armor to GenericBuildingArmor (BLAST 90 to 75, all else equal); weapon stays ROCKET

## Imported Nod infantry

Templar Squad (FSC_NODTemplarSquad, soldier FSC_NODTemplar) | Laser LASER to GUN (all ten nuggets, incl. Millennium Lasers variant); armor to GenericArmoredSoldierArmor rows (CANNON 5 to 10, ROCKET 50 to 15, LASER 100 to 15, BLAST 80 to 60); no HP change
Cyborg Commando MK.II (FSC_NODCyborgCommando_EP1) | No modifications necessary
Enlightened Squad (FSC_NODEnlightenedSquad, soldier FSC_NODEnlightened) | No modifications necessary
High Confessor (FSC_NODHighConfessor) | No modifications necessary
Reaper Squad (FSC_NODReaperSquad) | No modifications necessary

## Native Nod units the overhaul names or touches

Specter (NODSpecterArtillery) | Cannon CANNON to BLAST, incl. the Firestorm Ignition variant (damage 1,200 unchanged; vs tanks 1,200 to 600, vs infantry 180 to 720)
Flame Tank (NODFlameTank) | Add a 75% scalar against VEHICLE on both flamers (vs vehicles about 346 to 260 DPS); stays GRENADE
Black Hand Squad (NODBlackHandSquad) | No modifications necessary

## Native Nod units re-declared in the imported content (same id, identical)

Avenger Tank (NODAvengerTank) | No modifications necessary
Toxin Tank (NODToxinTank) | No modifications necessary
Spider Drone (NODSpiderDrone) | No modifications necessary
Terror Drone (NODTerrorDrone) | No modifications necessary
Obliterator (NODObliterator) | No modifications necessary
Decimator Squad (NODDecimatorSquad) | No modifications necessary
MCV (NODMCV) | No modifications necessary
Mantis aircraft (NODMantis) | No modifications necessary
