# Round 5 armor rows needed by the Scrin roster

Proposed LASER and BLAST percent of damage taken, one line per armor template the Scrin units (imported and native) use. Format: `Armor | LASER | BLAST | note`. Existing CANNON, ROCKET, GRENADE, GUN and SNIPER rows are untouched. Design: LASER follows the armor's CANNON row (anti-vehicle, low against infantry); BLAST sits in the 50 to 75 catch-all band. Shared native armors are used by GDI and Nod too, so the merge reconciles them with the other two files.

## Imported Scrin armors

FSC_GenericAlienVehicleArmor | retired | retired | Shard Walker, Phantasm and Demeter move to GenericVehicleArmor; the template already equals it (100/75/25/25, side/rear 110/150), so it can be deleted
FSC_GenericAlienUnit_ShieldBody | 45 | 25 | shield-state armor (Minor Forcefield); keeps its old ratio of about 0.45 to the new base rows (was LASER 40, BLAST 20); other rows 50/30/15/15 stay
FSC_AlienDominatorRavagerArmor | 24 (unchanged) | 50 (was 10) | epic; Resonance LASER kept (D1); BLAST becomes the catch-all; 29/23/7/7 already sit within 4 points of AlienEpicVehicleUnitArmor

## Native armors the roster uses

GenericVehicleArmor | 100 | 55 | Shard Walker, Phantasm, Demeter (after move) and the native Seeker, Gun Walker, Tripod, Corrupter, Razorback, Stingray, Contaminator, Mobile Warp Beacon; 100/75/25/25
GenericHoverVehicleArmor_NoDA | 120 | 60 | Guardian, Devourer, Reaver; CANNON is 150, so LASER sits a little above 100
AlienEpicVehicleUnitArmor | 33 | 50 | Eradicator, Planetary Annihilator; LASER follows its CANNON 33; epics take the catch-all BLAST (D1)
GenericAircraftArmor | 100 | 70 | Stormrider, Devastator, Carrier, Scourge, Wraith, Mothership; aircraft take 100 of everything today
EpicAircraftUnitArmor | 50 | 50 | Conqueror; flat 50 on every other row
AlienBuzzerArmor | 20 | 65 | Buzzers; like light infantry (CANNON 20, GRENADE 75)
AlienHunterArmor | 15 | 60 | Hunter; CANNON 15, GRENADE 75
AlienRavagerArmor | 15 | 70 | Ravager; CANNON 15, GRENADE 100
GenericInfantryArmor_TiberiumInfused | 20 | 65 | Razor Drones, Assimilator; same as GenericInfantryArmor
GenericHeavyTrooperArmor_TiberiumInfused | 10 | 55 | Shock Trooper, Cultist, Ground Shaker, Mastermind; CANNON 5
GenericArmoredSoldierArmor_TiberiumInfused | 10 | 55 | Hive Stalker; replaces the hidden Default 50% with real rows (CANNON 10)
GenericBuildingArmor | 75 | 75 | Scrin structures; follows CANNON 75
GenericMediumBuildingArmor | 100 | 75 | Portal, Reactor, Storm Obelisk; CANNON 100
GenericMCVArmor | 100 | 55 | Scrin MCV; same as GenericVehicleArmor
GenericHarvesterArmor | 90 | 55 | Scrin Harvester; CANNON 90
GenericExpansionUnitArmor | 100 | 75 | Explorer, Mini MCV Outpost; CANNON 100
