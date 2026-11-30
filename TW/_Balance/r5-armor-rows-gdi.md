# R5 armor rows: GDI roster

Proposed LASER and BLAST percent (damage taken) for every armor template the GDI roster uses, native and imported, one line each. Suggestions only.
Format: `Template | LASER | BLAST | note`. ">" means "from today's value to the proposal"; "keep" means the row already fits the design.

Design anchors used for every line (owner decisions D1 to D3): LASER is anti-vehicle (vehicles 100 or more, infantry 15 to 20, epics keep the Resonance value);
BLAST is the artillery catch-all (infantry 75, heavy trooper 60, vehicles 50 to 65, structures 75, epics 40, nothing below 40 except where the unit is a deliberate exception);
mirror-plating and anti-reflector rows keep their resistance and their REFLECTED row, and each variant tracks its base so the upgrade still means "a bit better than base".

## Native Firestorm armors (new rows; today both default to 100)

GenericVehicleArmor | 100 keep | 50 | tanks and most imported tanks (Hunter, Sheppard, Wolf, Paladin Tank, Rhino, Armadillo, Disruptor, Titan, Mammoth EP1 after the move)
GenericLightVehicleArmor | 100 keep | 60 | native light vehicles (Pitbull, APC, MRT, Wolverine); the Bulldog leaves it
GenericMCVArmor | 100 keep | 50 | MCV; same row as the tank class
GenericAircraftArmor | 100 keep | 100 keep | all aircraft take everything at 100 in Firestorm; no counter row needed (BLAST artillery cannot target air)
GDIAircraftCeramicArmor | 85 | 85 | the upgrade's own pattern is 85 everywhere, so the two new types follow it (Orca Battle Fortress and native GDI air)
GenericHeavyTrooperArmor | 15 | 60 | Zone Enforcer and Zone Lancer after the move; LASER about a cannon's 5 to 15 so anti-tank lasers do not delete troopers
GDICommandoArmor | 15 | 60 | Commando; today both default to 100
GenericArmoredSoldierArmor and _TiberiumInfused | 15 | 60 | Jetpack Trooper; today both land at the hidden Default of 50
GDIEpicVehicleUnitArmor | 42 | 40 | Mammoth MK2, MARV; LASER keeps the Resonance Mammoth MKIV value (D1 option A); BLAST 40 is a little tougher than a tank's 50
EpicAircraftUnitArmor | 50 | 50 | Kodiak and the Arcus; same as its other rows (the class is flat 50)

## Imported armors used only by GDI units

FSC_GenericLightVehicleArmor_HoverTech | 110 keep | 65 keep | AA Scout and the Bulldog after the move; GUN 30 already gives the light-vehicle counter to rifles
FSC_GenericLightVehicleArmor_GDIMirrorPlating | 90 keep | 65 | Bulldog mirror-plating variant (BLAST 60>65 to track its new base); REFLECTED 50 keep
FSC_GenericVehicleArmor_MediumHoverTech | 110 keep | 50 keep | Shockwave and Zone Shatterer; BLAST 50 is already inside the catch-all band
FSC_GenericVehicleArmor_MediumHoverTech_GDIMirrorPlating | 90 keep | 50 keep | Shockwave variant
FSC_GenericVehicleArmor_HeavyHoverTech | 105 keep | 50 | Thunderhead; BLAST 40>50 (resistance not justified by role, D1 audit)
FSC_GenericVehicleArmor_GDIMirrorPlating_HeavyHoverTech | 90 keep | 50 | Thunderhead variant; BLAST 40>50
FSC_GenericVehicleArmor_GDIMirrorPlating | 90 keep | 50 | Hunter, Sheppard, Wolf, Mammoth EP1 (after the move); BLAST 35>50
FSC_GenericVehicleArmor_GDIMirrorPlating_FL | 85 keep | 50 | Armadillo Deployed; BLAST 35>50
FSC_GenericVehicleArmor_GDIMirrorPlating_GDIRhino | 85 keep | 50 | Rhino; BLAST 35>50
FSC_GenericVehicleArmor_Superheavy | 80 keep | 25 keep | no GDI unit uses it after Mammoth EP1 leaves; the Nod lane retires it for the Eiffel
FSC_GenericVehicleArmor_Superheavy_GDIMirrorPlating_GDIMammothTank_EP1 | 75 | 25 | retired when Mammoth EP1 repoints to FSC_GenericVehicleArmor_GDIMirrorPlating
FSC_GenericWalkerArmor | 100 keep | 50 | Colossus, Juggernaut EP1 (shared with Nod Purifier, whose lane proposes the same 50); BLAST 35>50
FSC_GenericWalkerArmor_GDIMirrorPlating | 90 keep | 50 | Juggernaut EP1 variant; BLAST 35>50
FSC_GenericWalkerArmor_Superheavy (Mastodon only once the Nod lane moves the Eiffel off it; otherwise a Mastodon copy) | 80 keep | 50 | CANNON 80>60, ROCKET 65, GRENADE 15, GUN 15 keep; BLAST 25>50
FSC_GDIMammothMKIVArmor | 42 keep | 40 | BLAST 10>40; not buildable today
FSC_GenericCrawlerArmor | 60 keep | 50 | Support, Offensive, Defensive crawlers (shared with Nod crawlers); BLAST 15>50 and GRENADE 10>25, both as the Nod lane proposes
FSC_GenericStructureArmor | 75 keep | 75 | deployed crawlers; BLAST 90>75 (same as the Nod lane's GenericBuildingArmor row)
FSC_GenericHeavyAircraftArmor | 75 | 65 | no GDI unit uses it after Hammerhead EP1 leaves; Nod Basilisk and Salamander still do, so the Nod lane owns its rows
FSC_GenericHeavyAircraftArmor_GDIMirrorPlating_GDIHammerheadMKII | 75 | 80 | retired when Hammerhead EP1 repoints to FSC_GenericAircraftArmor_GDIMirrorPlating
FSC_GenericAircraftArmor_GDIMirrorPlating | 75 keep | 100 keep | Hurricane, Orca EP1, Paladin and (after the move) Hammerhead EP1; REFLECTED 50 keep
FSC_GDIArcusArmor | 50 keep | 50 | every row 35>50 (epic-aircraft class); BLAST 35>50
FSC_GDIArcusMirrorPlatingArmor | 25 keep | 50 | every other row 35>50; REFLECTED 50 keep
FSC_GenericAdvancedDefenseStructureAntiReflectorArmor | 35 keep | 60 keep | Arbalest, Arbiter (shared with Nod Ignitor); CANNON 25>50, ROCKET 15>35, GUN 10>25 (Q9); LASER and REFLECTED rows kept (owner: anti-reflector armor preserved)
FSC_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP | 25 keep | 50 | Arbalest upgrade; BLAST 25>50; other rows follow the new base at about 80% (CANNON 40, ROCKET 28, GRENADE 40, GUN 20)
FSC_GenericAdvancedDefenseStructureArmor | 60 keep | 60 keep | Avalanche (shared with Nod Flame Column and Obelisk); ROCKET 25>35, GUN 10>25 (Q9)
FSC_GenericHeavyInfantryArmor | 15 | 60 | Zone Enforcer, Zone Lancer; retired (no user) when both repoint to GenericHeavyTrooperArmor
FSC_GenericHeavyInfantryArmor_GDIZoneLancerDeployed | 10 | 45 | Zone Lancer Deployed variant; LASER 65>10, BLAST 65>45, GRENADE 50 and GUN 50 keep

## Cross-lane flags

I aligned the shared templates with `r5-armor-rows-nod.md` (Walker BLAST 50, Crawler BLAST 50 and GRENADE 25, the Q9 defense rows, HeavyAircraft untouched). Where the two lanes still differ (epic vehicle BLAST: GDI 40, Nod range 7 to 40), the merge shows both and the owner picks;
if a shared template cannot take both, or the template splits into a GDI copy (new classes are allowed sparingly, D5).
