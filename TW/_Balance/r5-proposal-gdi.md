# R5 proposal: GDI roster

One line per unit, format `Unit (id) | proposed change`. Suggestions only; the owner approves every line. No range is changed anywhere.
Armor class rows (LASER/BLAST per template) are in `r5-armor-rows-gdi.md`; reasoning and evidence are in `r5-notes-gdi.md`.
Variants (Elite, Heroic, Deployed) are listed under their base unit. A unit that only gains the shared LASER/BLAST rows of a native class reads
"No modifications necessary": the class rows are one line each in the armor-rows file, so they are not repeated per unit.

## Imported GDI units (FSC_)

Arbalest (FSC_GDIArbalest) | Armor: CANNON 25>50, ROCKET 15>35, GUN 10>25 (Q9, no range change); Arbalest ArmorUP variant follows (see armor rows); ally aura AttributeModifier_GDIArbalestArmorUpAura ARMOR 50%>75% (allies take 75% instead of 50%, Q9); LASER 35 and BLAST 60 stay.
Arbiter (FSC_GDIArbiter) | Armor: CANNON 25>50, ROCKET 15>35, GUN 10>25 (Q9, no range change); LASER 35 and BLAST 60 stay; weapon unchanged.
Arcus (FSC_GDIArcus) | Armor class moves to the epic-aircraft class: CANNON/ROCKET/GRENADE/GUN 35>50, BLAST 35>50, LASER 50 stays; HP 19,500 stays (the armor move already cuts its EHP 30%); mirror-plating variant follows.
Armadillo (FSC_GDIArmadillo, _Elite, _Heroic) | No modifications necessary
Armadillo Deployed (FSC_GDIArmadillo_Deployed, _Elite, _Heroic) | No modifications necessary
Avalanche (FSC_GDIAvalanche) | Armor: ROCKET 25>35, GUN 10>25 (Q9, no range change); CANNON 50, GRENADE 50, LASER 60, BLAST 60 stay; weapon unchanged (BLAST).
AA Scout (FSC_GDIAAScout) | No modifications necessary
Bulldog (FSC_GDIBulldog) | Armor GenericLightVehicleArmor > FSC_GenericLightVehicleArmor_HoverTech (existing class): GUN 50>30, ROCKET 75>80, LASER 100>110, BLAST new 65; mirror-plating variant follows its base; HP, price, weapons unchanged.
Colossus (FSC_GDIColossus) | Armor FSC_GenericWalkerArmor (shared): BLAST 35>50; LASER 100 stays.
Defensive Crawler (FSC_GDIDefensiveCrawler, _TransformingToVehicle, _Deployed) | Armor FSC_GenericCrawlerArmor (shared): BLAST 15>50, GRENADE 10>25 (as the Nod lane proposes for the shared class), LASER 60 stays; deployed form FSC_GenericStructureArmor: BLAST 90>75.
Offensive Crawler (FSC_GDIOffensiveCrawler, _TransformingToVehicle, _Deployed) | Armor FSC_GenericCrawlerArmor (shared): BLAST 15>50, GRENADE 10>25, LASER 60 stays; deployed form FSC_GenericStructureArmor: BLAST 90>75; weapon stays BLAST.
Support Crawler (FSC_GDISupportCrawler, _TransformingToVehicle, _VehicleToStructureAircraft, _VehicleToStructureVehicle, _StructureAircraft, _StructureVehicle) | Armor FSC_GenericCrawlerArmor (shared): BLAST 15>50, GRENADE 10>25, LASER 60 stays; deployed forms FSC_GenericStructureArmor: BLAST 90>75.
Hammerhead EP1 (FSC_GDIHammerhead_EP1) | Armor FSC_GenericHeavyAircraftArmor (65% everywhere) > GenericAircraftArmor (100%); mirror-plating variant (80%) > FSC_GenericAircraftArmor_GDIMirrorPlating; HP 7,500 stays (the armor move is already a 35% EHP trim; no second trim).
Hunter Tank (FSC_GDIHunterTank) | No modifications necessary
Hurricane (FSC_GDIHurricane) | HP 2,800>2,500 (moderate air trim; matches the native Hammerhead at the same price); armor already native 100%.
Juggernaut EP1 (FSC_GDIJuggernaught_EP1) | Armor FSC_GenericWalkerArmor (shared): BLAST 35>50; mirror-plating variant BLAST 35>50; weapons stay BLAST/CANNON.
Mammoth MKIV (FSC_GDIMammothMKIV) | Armor FSC_GDIMammothMKIVArmor: BLAST 10>40, LASER 42 stays (epic, D1); no construct command exists, so no in-game effect today.
Mammoth Tank EP1 (FSC_GDIMammothTank_EP1) | Armor FSC_GenericVehicleArmor_Superheavy > GenericVehicleArmor (CANNON 80>100, ROCKET 65>75, GRENADE 15>25, GUN 15>25, LASER 80>100, BLAST 25>50); mirror-plating variant > FSC_GenericVehicleArmor_GDIMirrorPlating; price stays 3,000 (original verified in the data; the 4,200 plan was never applied); HP 15,500 stays.
Mastodon (FSC_GDIMastodon) | Armor FSC_GenericWalkerArmor_Superheavy (the Nod lane moves the Eiffel off it; if the owner keeps the Eiffel there, use a Mastodon-only copy): CANNON 80>60, BLAST 25>50, others unchanged; HP 15,000>11,250 (same effective health against cannons, Q6).
Orca EP1 (FSC_GDIOrca_EP1) | HP 2,400>2,200 (moderate air trim; matches the native Orca); armor already native 100%.
Paladin, aircraft (FSC_GDIPaladin) | No modifications necessary
Paladin Tank (FSC_GDIPaladinTank) | No modifications necessary
Rhino (FSC_GDIRhino, _Elite, _Heroic) | No modifications necessary
Rhino Deployed (FSC_GDIRhino_Deployed, _Elite, _Heroic) | BLAST 2,400>3,600 on RhinoArtilleryCannon and its SeismicMunition variant (sonic artillery confirmed weak per dollar); splash radius and range unchanged.
Sheppard Tank (FSC_GDISheppardTank) | CANNON 450>500 and the Railgun variant 600>660 (about +10%, closes half of the damage gap to the Predator the owner suspected); HP, price, range unchanged.
Shockwave (FSC_GDIShockwave) | No modifications necessary
Thunderhead (FSC_GDIThunderhead, _Elite, _Heroic, _Deployed) | Armor FSC_GenericVehicleArmor_HeavyHoverTech: BLAST 40>50 (D1 audit: resistance not justified); mirror-plating variant BLAST 40>50; LASER 105 stays; weapons stay LASER/ROCKET.
Titan EP1 (FSC_GDITitan_EP1) | No modifications necessary (retired and deleted per the owner)
Wolf (FSC_GDIWolf) | No modifications necessary
Zone Enforcer Squad (FSC_GDIZoneEnforcerSquad, FSC_GDIZoneEnforcer) | Armor FSC_GenericHeavyInfantryArmor > GenericHeavyTrooperArmor (GUN 90>100, ROCKET 15>10, SNIPER 85>75, GRENADE 75 and CANNON 5 stay, LASER 90>15, BLAST 90>60); HP unchanged; PIERCE minigun nugget untouched.
Zone Lancer Squad (FSC_GDIZoneLancerSquad, FSC_GDIZoneLancer) | Armor > GenericHeavyTrooperArmor as the Enforcer (LASER 90>15, BLAST 90>60); Deployed variant rows: LASER 65>10, BLAST 65>45, GRENADE 50 and GUN 50 stay; HP unchanged.
Zone Shatterer (FSC_GDIZoneShatterer) | No modifications necessary
Supply Airlift (FSC_SupplyAirliftGDI) | No modifications necessary
Supply Departure (FSC_SupplyDepartureGDI) | No modifications necessary

## GDI units that are Firestorm 1.12 natives carried in the addon (not imported from Resonance)

Armadillo, base (GDIArmadillo) | No modifications necessary
Commando (GDICommando_EA) | No modifications necessary
Disruptor (GDIDisruptor) | No modifications necessary
Jetpack Trooper (GDIJetpackTrooper) | No modifications necessary
MCV (GDIMCV) | No modifications necessary
Orca Battle Fortress (GDIOrcaBattleFortress) | No modifications necessary
Titan 1.12 (GDITitan) | No modifications necessary
Zone Defender Squad (GDIZoneDefenderSquad) | No modifications necessary

## Native GDI units the overhaul or the owner's decisions name

Juggernaut (GDIJuggernaught) | Weapon GDIJuggernaughtArtillery damage type GRENADE>BLAST (D2); damage 750, range and splash stay.
Sonic Tank (GDISonicTank) | No modifications necessary
Predator (GDIPredator) | No modifications necessary
Falcon (GDIFalcon) | No modifications necessary
Kodiak (GDIKodiak) | No modifications necessary
Mammoth MK2 (GDIMammothMK2) | No modifications necessary
MARV (GDIMARV) | No modifications necessary
Ripple Rocket Battery (GDIRippleRocketBattery) | No modifications necessary

## Flame weapons

The GDI roster has no flame weapon; there is nothing to convert to GRENADE (D4).
