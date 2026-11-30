"""Hand decisions for the GDI and neutral objects (TW port), read by curate_gdi_neutral.py.

SPEC key: the object's description label tail (Desc:<tail>), or the Type: tail when the object has no Desc label.
SPEC value: dict with
  type    one entry of the closed Type list (or a step-2 addition, see TYPE_EXTRA in the curator)
  abil    full Abilities list (strings; '(Where)' written out), replaces the carried-over and derived ones
  dmg     list of damage types, overrides the data draft (use only when the data draft is empty or wrong)
  strong  list of armor classes, overrides the data draft
  air     True/False: the weapon can hit air (only used when strong is computed from dmg)
  upg     list of upgrade tokens, replaces the data-derived upgrades
  built, power, req, prod, res, unl   structure fields, replace the derived ones
  note    judgement call for the notes file
"""

# upgrade tokens -> (display name, research building)
UPG = {
    'HE': ('HE Ammo', 'Tank Armory'), 'NANO': ('Nano-Repair Systems', 'Tank Armory'), 'LRF': ('Laser Range-Finder', 'Tank Armory'),
    'THERMO': ('Thermobaric Missiles', 'Tank Armory'), 'CERAMIC': ('Ceramic Plating', 'Tank Armory'),
    'SRF': ('Sonic Repulsion Field', 'Tank Armory'),
    'TFS': ('Tiberium Field Suits', 'Command Post'), 'COMP': ('Composite Packs', 'Command Post'), 'EMPG': ('EMP Grenades', 'Command Post'),
    'AIRSUP': ('Air Supremacy', 'Airfield'), 'BD': ('Battle Drones', 'Command Post'),
    'AA': ('Adaptive Armor', 'Advanced Battle Lab'), 'OVK': ('Overkill', 'Advanced Battle Lab'), 'RAIL': ('Rail Accelerators', 'Advanced Battle Lab'),
    'SONICW': ('Sonic Weaponry', 'Space Command Uplink'), 'RESAMP': ('Resonance Amplifiers', 'Space Command Uplink'),
}

CALL = 'Call for Transport (Airfield)'
SPOT = 'Spots targets for Behemoth, Specter, Devastator'
ZONE = ['Jump Jets', 'Immune to Suppression', 'Immune to Tiberium Radiation', CALL, SPOT]
BENEFIT = "Benefits from its controller's upgrades"

CYBASE = ['Construction Yard', 'Crane']

# strings that are too long for a bullet (52 characters) or that the standard rewords
SHORT = {
    'Can benefit from upgrades of the respective controlling faction': BENEFIT,
    'Spots targets for Behemoth Walkers, Specter Artilleries, and Devastator Warships': SPOT,
    'Spots Targets for Behemoth Walkers, Specter Artilleries, and Devastator Warships': SPOT,
    'Weapon can heal allied Tiberium-Based Units and Structures': 'Weapon heals allied Tiberium-Based Units',
    'Weapon slows down enemy Treaded Vehicles and Walkers': 'Weapon slows enemy Treaded Vehicles and Walkers',
    'Fires an EMP Blast at a specified target causing mechanical units and Structures in the target area to become temporarily disabled': 'Fires an EMP Blast disabling Vehicles, Structures',
    'Gathers and deposits Tiberium at a nearby Tiberium Refinery': 'Gathers Tiberium for a nearby Refinery',
    'Stores 30000 units of Tiberium, allowing for a greater maximum reserve': 'Stores 30000 Tiberium',
    'Multiplies all sources of income by 10%': 'Increases all income by 10%',
    'Removes the shroud and Reveals the whole map': 'Reveals the whole map',
    'Increases the combat effectiveness of nearby allied mutant Infantry': 'Strengthens nearby allied mutant Infantry',
    'Destroys incoming missile and plasma disc projectiles': 'Shoots down missiles and plasma discs',
    'Capture or Repair Structure': 'Capture or Repair Structure',
    'Call for Transport (Air Tower/Airfield)': CALL,
    'Call For Transport (Airfield)': CALL,
    'Call for Transport': CALL,
}

U = lambda type, abil, **kw: dict(type=type, abil=abil, **kw)

SPEC = {
    # ---------------------------------------------------------------- GDI imported (FSC_) units
    'FSC_GDIAAScout': U('Light Vehicle', [], upg=['HE', 'NANO', 'AA']),
    'FSC_GDIArcus': U('Superheavy Capital Ship', [], upg=['OVK', 'AA']),
    'FSC_GDIBulldog': U('Light Vehicle', ['Detects Stealth'], upg=['NANO', 'AA', 'OVK']),
    'FSC_GDIColossus': U('Heavy Walker', [], upg=['HE', 'NANO', 'THERMO', 'AA', 'RAIL']),
    'FSC_GDIDefensiveCrawler': U('Construction Vehicle', ['Deploys to produce infantry and defenses', 'Researches Orbital Command Uplink (Defensive)'], dmg=[], strong=[],
                                 upg=['NANO', ('Weaponized Crawlers (Defensive)', 'Deployed crawler')]),
    'FSC_GDIHammerhead_EP1': U('Heavy Aircraft', [], upg=['HE', 'AA', 'OVK']),
    'FSC_GDIHunterTank': U('Medium Tank', [], upg=['NANO', 'AA', 'OVK']),
    'FSC_GDIHurricane': U('Medium Aircraft', [], upg=['HE', 'AA']),
    'FSC_GDIJuggernaught_EP1': U('Heavy Artillery Walker', ['Sticky Bombs'], upg=['NANO', 'AA', 'RESAMP']),
    'FSC_GDIMammothMKIV': U('Superheavy Tank', [], upg=['HE', 'NANO', 'AA', 'OVK', 'RAIL']),
    'FSC_GDIMammothTank_EP1': U('Superheavy Tank', [], upg=['NANO', 'AA', 'OVK', 'RAIL']),
    'FSC_GDIMastodon': U('Superheavy Walker', [], upg=['HE', 'NANO', 'AA', 'OVK', 'RESAMP']),
    'FSC_GDIOffensiveCrawler': U('Construction Vehicle', ['Deploys to produce vehicles', 'Builds Tiberium Silos when deployed', 'Researches Orbital Command Uplink (Offensive)'], dmg=[], strong=[],
                                 upg=['NANO', ('Weaponized Crawlers (Offensive)', 'Deployed crawler'), 'SONICW']),
    'FSC_GDIOrca_EP1': U('Medium Aircraft', [], upg=['AA', 'OVK']),
    'FSC_GDIPaladin': U('Medium Aircraft', [], upg=['AA']),
    'FSC_GDIPaladinTank': U('Heavy Tank', [], upg=['HE', 'NANO', 'RAIL', 'AA']),
    'FSC_GDIRhino': U('Medium Artillery', ['Deploys to bombard distant ground targets'], dmg=['BLAST'], strong=['Infantry', 'Structures'], upg=['NANO', 'AA', 'SONICW']),
    'FSC_GDIRhino_Deployed': U('Medium Artillery', ['Bombards distant ground targets'], dmg=['BLAST'], strong=['Infantry', 'Structures'], upg=['NANO', 'AA', 'SONICW']),
    'FSC_GDISheppardTank': U('Medium Tank', ['Detects Stealth'], upg=['NANO', 'AA', 'RAIL']),
    'FSC_GDIShockwave': U('Medium Hovercraft', [], dmg=['BLAST'], air=False, upg=['NANO', 'AA', 'RESAMP']),
    'FSC_GDISupportCrawler': U('Construction Aircraft', ['Deploys to produce aircraft and vehicles', 'Researches Orbital Command Uplink (Support)'], dmg=[], strong=[],
                               upg=['NANO', ('Weaponized Crawlers (Support)', 'Deployed crawler')]),
    'FSC_GDIThunderhead': U('Heavy Anti-Air', ['Deploys to engage aircraft'], upg=['NANO', 'THERMO', 'AA']),
    'FSC_GDITitan_EP1': U('Heavy Walker', [], dmg=['CANNON', 'LASER'], upg=['NANO', 'RAIL', 'AA']),
    'FSC_GDIWolf': U('Medium Tank', ['Select Minigun or Autocannon Loadout'], dmg=['GUN', 'CANNON'], air=True, upg=['HE', 'NANO', 'AA', 'SONICW']),
    'FSC_GDIZoneEnforcer': U('Advanced Infantry', [], dmg=['GRENADE'], strong=['Infantry', 'Aircraft'], upg=['COMP', 'HE']),
    'FSC_Unit_GDIZoneEnforcerSquad': U('Advanced Infantry', [], dmg=['GRENADE'], strong=['Infantry', 'Aircraft'], upg=['COMP', 'HE']),
    'FSC_GDIZoneLancer': U('Heavy Infantry', ['Detects Stealth (100m)', CALL], dmg=['CANNON'], strong=['Vehicles', 'Aircraft', 'Structures'], upg=['COMP']),
    'FSC_Unit_GDIZoneLancerSquad': U('Heavy Infantry', ['Detects Stealth (100m)', CALL], dmg=['CANNON'], strong=['Vehicles', 'Aircraft', 'Structures'], upg=['COMP']),
    'FSC_GDIZoneShatterer': U('Medium Hovercraft', ['Fire Overload Beam'], dmg=['BLAST'], air=False, upg=['NANO', 'AA', 'RESAMP']),

    # ---------------------------------------------------------------- GDI native units
    'GDIArmadillo': U('Transport Vehicle', ['Garrison Infantry', 'Can heal garrisoned Infantry', 'Deploy into a permanent Bunker', CALL], upg=['HE', 'NANO', 'AA']),
    'GDIArmadilloDeployed': U('Bunker Vehicle', ['Garrison Infantry', 'Can heal garrisoned Infantry', 'Immune to Hallucinogenic effects'], upg=['HE', 'NANO', 'AA']),
    'GDIAPC': U('Transport Vehicle', ['Lay Minefield', 'Garrison Infantry', 'Can heal garrisoned Infantry', CALL], upg=['HE', 'NANO', 'AA']),
    'GDIZoneCommando': U('Commando', ['Jump Jets', 'Immune to Suppression', 'Immune to Mind Control', 'Immune to Tiberium Radiation', CALL, SPOT, 'Only one may be trained at a time'], upg=['COMP']),
    'GDICommando': U('Commando', ['Jump Jets', 'Destroy Vehicle', 'Destroy Structure', 'Immune to Mind Control', 'Immune to Tiberium Radiation', CALL, SPOT, 'Only one may be trained at a time'], upg=['COMP', 'HE']),
    'GDIDisruptorTank': U('Heavy Tank', ['Can clear garrisoned Structures', 'Immune to Tiberium slow-down effects'], upg=['NANO', 'AA']),
    'GDIEngineer': U('Utility Infantry', ['Lay Mines', 'Repair Bridge', 'Capture Walker Husk', 'Capture or Repair Structure', 'Repairs nearby Vehicles and Structures', CALL], upg=['TFS', 'BD', 'HE']),
    'GDIFalcon': U('Hovercraft', ['Toggle Amphibious Mode', 'Detects Stealth', 'Immune to Tiberium slow-down effects', CALL], upg=['NANO', 'THERMO', 'AA']),
    'GDIFirehawk': U('Heavy Aircraft', ['Select Loadout', 'Stratofighter'], dmg=['GRENADE', 'ROCKET'], air=True, upg=['CERAMIC', 'THERMO', 'AIRSUP']),
    'GDIGrenadierSquad': U('Advanced Infantry', ['Fire EMP Grenades', 'Can clear garrisoned Structures', CALL], upg=['TFS', 'EMPG', 'SONICW']),
    'GDIHammerhead': U('Assault Aircraft', ['Garrison Infantry', 'Can heal garrisoned Infantry'], upg=['HE', 'CERAMIC', 'AIRSUP']),
    'GDIHarvester': U('Utility Vehicle', ['Garrison Infantry', 'Can heal garrisoned Infantry', CALL, 'Gathers Tiberium for a nearby Refinery'], upg=['NANO', 'AA']),
    'GDIJetpackTrooper': U('Airborne Infantry', ['Detects Stealth'], upg=['TFS', 'COMP', 'HE']),
    'GDIJuggernaught': U('Heavy Artillery Walker', ['Select Upgrade Modules', 'Bombard Spotted Target'], upg=['NANO', 'THERMO', 'AA', 'OVK', 'COMP']),
    'GDIKodiak': U('Superheavy Airship', [], upg=['HE', 'AA', 'OVK']),
    'GDIMARV': U('Superheavy Tank', ['Immune to Tiberium slow-down effects', 'Harvests Tiberium Crystals when driving over them'], upg=['NANO', 'LRF', 'THERMO', 'AA']),
    'GDIMCV': U('Construction Vehicle', ['Unpacks into a Construction Yard'], dmg=[], strong=[], upg=['NANO']),
    'GDIMRT': U('Transport Vehicle', ['Lay Minefield', 'Garrison Infantry', 'Can heal garrisoned Infantry', 'Repairs nearby Vehicles and Structures', CALL], dmg=[], strong=[], upg=['NANO', 'BD', 'AA']),
    'GDIMammothTank': U('Heavy Tank', ['Select Loadout'], upg=['NANO', 'LRF', 'THERMO', 'RAIL', 'AA']),
    'GDIMammothMK2': U('Superheavy Walker', [], upg=['HE', 'NANO', 'THERMO', 'AA', 'RAIL']),
    'GDIMedicSquad': U('Support Infantry', ['Heals nearby allied Infantry', 'Deploy into a Combat Support Hospital'], upg=['TFS', 'HE']),
    'GDIMissileSquad': U('Basic Infantry', ['Dig In', CALL], upg=['TFS', 'THERMO']),
    'GDIMobileEMP': U('Medium Tank', ['Fires an EMP Blast disabling Vehicles, Structures', 'Only two may be deployed at a time'], dmg=[], strong=[], upg=['NANO', 'AA']),
    'GDIOrca': U('Assault Aircraft', ['Pulse Scan', 'Deploy Sensor Pod'], upg=['CERAMIC', 'THERMO', 'AIRSUP']),
    'GDIOrcaRig': U('Utility Aircraft', ['Repairs nearby Aircraft', 'Deploy into a Battle Fortress'], dmg=[], strong=[], upg=['CERAMIC']),
    'GDIOrcaBattleFortressDeployed': U('Heavy Utility Platform', ['Detects Stealth', 'Repairs nearby Vehicles', 'Can Pack up into an Orca Rig'], upg=['CERAMIC', 'THERMO', 'BD']),
    'GDIPaladinTank': U('Medium Tank', ['Select Loadout', CALL], upg=['HE', 'NANO', 'LRF', 'RAIL', 'AA']),
    'GDIPitbull': U('Light Vehicle', ['Detects Stealth', CALL], upg=['NANO', 'THERMO', 'AA']),
    'GDIPredatorTank': U('Medium Tank', ['Select Loadout', CALL], upg=['NANO', 'LRF', 'THERMO', 'RAIL', 'AA']),
    'GDIRiflemanSquad': U('Basic Infantry', ['Dig In', CALL], upg=['TFS', 'HE']),
    'GDIRig': U('Utility Vehicle', ['Deploy into a Battle Base', CALL], dmg=[], strong=[], upg=['NANO', 'AA']),
    'GDISandstorm': U('Hovercraft', ['Toggle Amphibious Mode', 'Immune to Tiberium slow-down effects', CALL], upg=['NANO', 'THERMO', 'AA']),
    'GDISniperTeam': U('Advanced Infantry', ['Stealthed', 'Select Loadout', 'Detects Stealth', CALL], upg=['TFS', 'HE']),
    'GDISonicTank': U('Hovercraft', ['Toggle Amphibious Mode', 'Immune to Tiberium slow-down effects', CALL], dmg=['BLAST'], air=False, upg=['NANO', 'AA', 'RESAMP']),
    'GDISurveyor': U('Utility Vehicle', ['Unpacks into an Outpost', CALL], dmg=[], strong=[], upg=['NANO']),
    'GDITitan': U('Armored Walker', ['Select Loadout'], upg=['NANO', 'LRF', 'RAIL', 'AA']),
    'GDIWolverine': U('Light Walker', ['Jump Jets', CALL, 'Shoots down missiles and plasma discs'], upg=['HE', 'NANO', 'AA']),
    'GDIZoneDefender': U('Heavy Infantry', list(ZONE[:3]) + [CALL, SPOT], upg=['COMP']),
    'GDIZoneRaider': U('Heavy Infantry', ZONE, dmg=['GRENADE', 'ROCKET'], upg=['COMP', 'THERMO', 'RESAMP']),
    'GDIZoneTrooper': U('Heavy Infantry', ZONE, upg=['COMP']),
    'GDIOx': U('Transport Aircraft', ['Garrison Infantry', 'Can heal garrisoned Infantry'], dmg=[], strong=[], upg=[]),
    'GDIOxVehicle': U('Transport Aircraft', ['Garrison Vehicle'], dmg=[], strong=[], upg=[]),
    'NODUnmannedAircraft': U('Light Aircraft', [], dmg=[], strong=[], upg=[]),
    'GDIBattleBase': U('Heavy Utility Platform', ['Select Loadout', 'Detects Stealth', 'Repairs nearby Vehicles and Aircraft', 'Can Pack up into a Rig'], upg=['HE', 'THERMO', 'RAIL', 'AA']),

    # ---------------------------------------------------------------- mutants (side GDI in the data)
    'MutantAPC': U('Transport Vehicle', ['Garrison Infantry', 'Can heal garrisoned Infantry', 'Deploy into a Bunker'], dmg=[], strong=[], upg=['NANO', ('Propaganda Speakers', 'Operations Center')]),
    'MutantAPCDeployed': U('Support Structure', ['Detects Stealth', 'Garrison Infantry', 'Can heal garrisoned Infantry', 'Can Pack up into a Salvaged APC'], dmg=[], strong=[], upg=['NANO', ('Propaganda Speakers', 'Operations Center')]),
    'MutantDevilsTongue': U('Medium Tank', ['Garrison Infantry', 'Can heal garrisoned Infantry', 'Can clear garrisoned Structures', 'Weapon can spawn Visceroids', 'Weapon slows enemy Treaded Vehicles and Walkers', 'Weapon heals allied Tiberium-Based Units'], upg=['NANO', ('Liquefied Contamination Mix', 'Chemical Plant'), ('Blue Ichor Agglutination', 'Technology Assembler')]),
    'MutantFiend': U('Feral Unit', ['Immune to Suppression', 'Immune to Tiberium Radiation', 'Heals in Tiberium', 'Heals itself when attacking enemy Infantry'], upg=[]),
    'TamedMutantFiend': U('Feral Unit', ['Detects Stealth', 'Heals in Tiberium', 'Immune to Suppression', 'Immune to Tiberium Radiation', 'Stealthed in Tiberium Fields', CALL], dmg=['ROCKET'], air=False, upg=[('Composite Packs', 'Command Post'), ('Cybernetic Augmentation', 'Hand of Nod'), ('Advanced Articulators', 'Stasis Chamber')]),
    'MutantGhostStalker': U('Commando', ['Detects Stealth', 'Heals in Tiberium', 'Immune to Mind Control', 'Immune to Tiberium Radiation', 'Stealthed in Tiberium Fields', CALL, 'Strengthens nearby allied mutant Infantry'], upg=['COMP', ('Cybernetic Augmentation', 'Hand of Nod'), ('Ichor Plating', 'Stasis Chamber')]),
    'MutantHarrier': U('Transport Aircraft', ['Garrison Infantry', 'Can heal garrisoned Infantry'], dmg=[], strong=[], upg=[]),
    'MutantHarrierVehicle': U('Transport Aircraft', ['Garrison Vehicle'], dmg=[], strong=[], upg=[]),
    'MutantHumvee': U('Light Vehicle', ['Garrison Infantry', 'Can heal garrisoned Infantry', 'Repairs nearby Vehicles and Structures', CALL], upg=['NANO', ('Charged Particle Beams', 'Secret Shrine'), ('Blue Ichor Agglutination', 'Technology Assembler')]),
    'MutantMLRS': U('Heavy Artillery Tank', ['Can clear garrisoned Structures', 'Weapon can spawn Visceroids', 'Weapon slows enemy Treaded Vehicles and Walkers', 'Weapon heals allied Tiberium-Based Units'], upg=['NANO', ('Liquefied Contamination Mix', 'Chemical Plant'), ('Blue Ichor Agglutination', 'Technology Assembler')]),
    'MutantMammothTank': U('Heavy Tank', ['Garrison Infantry', 'Can heal garrisoned Infantry'], upg=['LRF', ('Propaganda Speakers', 'Operations Center'), ('Blue Ichor Agglutination', 'Technology Assembler')]),
    'NeutralMutantMarauder': U('Basic Infantry', ['Heals in Tiberium', 'Immune to Tiberium Radiation', 'Stealthed in Tiberium Fields', CALL], dmg=['GUN'], air=True, upg=['HE', ('Black Templars', 'Secret Shrine'), ('Ichor Plating', 'Stasis Chamber')]),
    'MutantPitbull': U('Light Vehicle', ['Detects Stealth', 'Fire EMP Mortar', CALL], upg=['NANO', ('Blue Ichor Agglutination', 'Technology Assembler')]),
    'MutantSalvager': U('Special Infantry', ['Place Booby Trap', 'Repair Bridge', 'Capture Vehicle', 'Capture Walker Husk', 'Capture or Repair Structure', 'Heals in Tiberium', 'Immune to Tiberium Radiation', 'Stealthed in Tiberium Fields', CALL], dmg=[], strong=[], upg=['COMP', ('Cybernetic Augmentation', 'Hand of Nod'), ('Ichor Plating', 'Stasis Chamber')]),
    'MutantSkirmisher': U('Advanced Infantry', ['Heals in Tiberium', 'Immune to Tiberium Radiation', 'Stealthed in Tiberium Fields', CALL], dmg=['GRENADE'], upg=['COMP', ('Black Templars', 'Secret Shrine'), ('Blue Ichor Agglutination', 'Technology Assembler')]),
    'MutantViceroid': U('Suicide Infantry', ['Detects Stealth', 'Heals in Tiberium', 'Immune to Suppression', 'Immune to Tiberium Radiation', 'Stealthed in Tiberium Fields', CALL], upg=['COMP', ('Cybernetic Augmentation', 'Hand of Nod'), ('Advanced Articulators', 'Stasis Chamber')]),
    'TiberiumFloater': U('Feral Unit', ['Detects Stealth', 'Heals in Ion Storms'], upg=[]),
    'Visceroid': U('Feral Unit', ['Immune to Suppression', 'Immune to Tiberium Radiation', 'Heals in Tiberium'], upg=[]),
}
