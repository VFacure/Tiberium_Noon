"""Hand decisions for GDI and neutral structures, crates, crystals and destroyed tech buildings (TW port).
Extends SPEC of curation_gdi_neutral_fixes (same field meaning).  Stock structures have no XML: 'Built at' is the Construction Yard tree."""
from curation_gdi_neutral_fixes import SPEC, U, CYBASE

S = lambda type, abil, **kw: dict(type=type, abil=abil, **kw)

SPEC.update({
    'FSC_GDIArbalest': S('Elite Base Defense', ['Detects Stealth'], dmg=['LASER'], strong=['Vehicles', 'Aircraft', 'Structures'], upg=[]),
    'FSC_GDIArbiter': S('Elite Base Defense', ['Detects Stealth'], upg=[]),
    'FSC_GDIAvalanche': S('Advanced Base Defense', ['Detects Stealth'], upg=[]),
    'FSC_GDIDefensiveCrawler_Deployed': S('Armed Production Structure', ['Can pack up into a Crawler'], upg=[('Weaponized Crawlers (Defensive)', 'Deployed crawler')]),
    'FSC_GDIOffensiveCrawler_Deployed': S('Armed Production Structure', ['Can pack up into a Crawler'], upg=[('Weaponized Crawlers (Offensive)', 'Deployed crawler'), 'SONICW']),
    'FSC_GDISupportCrawler_StructureAircraft': S('Armed Production Structure', ['Can pack up into a Crawler'], upg=[('Weaponized Crawlers (Support)', 'Deployed crawler')]),
    'FSC_GDISupportCrawler_StructureVehicle': S('Armed Production Structure', ['Can pack up into a Crawler'], upg=[('Weaponized Crawlers (Support)', 'Deployed crawler')]),
    'FSC_GDIThunderhead_Deployed': S('Base Defense', [], dmg=['LASER'], strong=['Aircraft'], upg=['NANO', 'THERMO', 'AA']),
    'GDIAABattery': S('Base Defense', ['Detects Stealth'], upg=['HE'], built=CYBASE),
    'GDIAdvancedLab': S('Advanced Tech Structure', ['Support Power: Supersonic Air Attack', 'Support Power: Orbital Bombardment', 'Only one may be built at a time'], upg=['SRF'], built=CYBASE),
    'GDIAirfield': S('Production Structure', ['Repairs nearby Aircraft', 'Support Power: Bloodhounds', 'Support Power: GDI Airborne', 'Enables Call for Transport'], upg=['BD', 'SRF'], built=CYBASE),
    'GDITechCenter': S('Advanced Tech Structure', ['Support Power: Colossus Strike Team', 'Only one may be built at a time'], upg=['SRF'], built=CYBASE),
    'GDIBarracks': S('Production Structure', ['Replenishes Infantry Squads'], upg=['TFS', 'SRF'], built=CYBASE),
    'GDICommandPost': S('Support Structure', ['Enables Radar', 'Support Power: Satellite Recon', 'Support Power: Orca Strike'], upg=['TFS', 'COMP', 'EMPG', 'SRF'], built=CYBASE),
    'GDIConstructionYard': S('Production Structure', ['Enables Radar'], upg=['SRF'], power='+15', built=[]),
    'GDICrane': S('Support Structure', ['Adds a structure production queue'], upg=['SRF'], built=['Construction Yard']),
    'GDIDigInBuilding': S('Support Structure', [], upg=[]),
    'GDIMedicHospital': S('Support Structure', ['Heals nearby allied Infantry', 'Replenishes Infantry Squads'], upg=[]),
    'GDIArmory': S('Support Structure', ['Repairs nearby Vehicles', 'Support Power: Sharpshooter Team', 'Support Power: Medic Support Team'], upg=['BD', 'SRF'], built=CYBASE),
    'GDIOutpost': S('Support Structure', ['Detects Stealth', 'Repairs nearby Vehicles', 'Provides additional Ground Control', 'Can pack up into a Surveyor'], upg=[]),
    'GDIMissileBattery': S('Base Defense', ['Select Loadout', 'Detects Stealth'], dmg=['ROCKET'], air=True, upg=['THERMO'], built=CYBASE, res=['Missile Storm Loadout', 'Sonic Hailstorm Loadout']),
    'GDIPowerPlant': S('Power Structure', [], upg=[('Advanced Turbines', 'Command Post'), 'SRF'], built=CYBASE),
    'GDIPowerPlantPVEGameMode': S('Power Structure', [], upg=[('Advanced Turbines', 'Command Post'), 'SRF'], built=['Construction Yard']),
    'GDIReclamatorHub': S('Advanced Production Structure', ['Repairs nearby Vehicles', 'Only one may be built at a time'], upg=['BD', 'SRF'], built=CYBASE),
    'GDIRefinery': S('Resource Structure', ['Comes with a Heavy Harvester', 'Processes Tiberium', 'Stores 3000 Tiberium'], upg=['SRF'], built=CYBASE),
    'GDIRefineryPVEGameMode': S('Resource Structure', ['Comes with a Heavy Harvester', 'Processes Tiberium', 'Stores 3000 Tiberium'], upg=['SRF'], built=['Construction Yard']),
    'GDIRippleRocketBattery': S('Advanced Artillery Base Defense', ['Select Loadout', 'Detects Stealth', 'Only one may be built at a time'], dmg=['ROCKET'], air=False, upg=['THERMO', 'SONICW'], built=CYBASE, res=['Missile Storm Loadout', 'Sonic Hailstorm Loadout']),
    'GDISpaceCommandUplink': S('Advanced Tech Structure', ['Support Power: Zone Trooper Drop Pod', 'Support Power: Shockwave Artillery', 'Support Power: Call In Kodiak', 'Only one may be built at a time'], upg=['SRF'], built=CYBASE),
    'GDITerraformingStation': S('Advanced Base Defense', ['Detects Stealth'], dmg=['CANNON'], air=False, upg=['RESAMP'], built=CYBASE),
    'GDITiberiumProcessingPlant': S('Advanced Resource Structure', ['Increases all income by 10%', 'Stores 30000 Tiberium', 'Only one may be built at a time'], upg=['SRF'], built=CYBASE),
    'GDITiberiumSilo': S('Resource Structure', ['Stores Tiberium', 'Generates $40 per second'], upg=[], built=CYBASE),
    'GenericWallHub': S('Base Defense', ['Enables wall construction'], upg=[]),
    'GenericWallSegment': S('Base Defense', [], upg=[]),
    'GDIWarFactory': S('Production Structure', ['Repairs nearby Vehicles'], upg=['BD', 'SRF'], built=CYBASE),
    'GDIWatchTower': S('Base Defense', ['Detects Stealth'], upg=['HE'], built=CYBASE),
    'GDI_ASATDefense': S('Strategic Structure', ['Global Stealth Scan', 'Reveals the whole map', 'Only one may be built at a time'], upg=['SRF'], built=CYBASE),
    'GDIIonCannon': S('Strategic Structure', ['Charges the Ion Cannon superweapon', 'Only one may be built at a time'], upg=['SRF'], built=CYBASE),
    'GDIGolumCannon': S('Base Defense', ['Select Loadout', 'Detects Stealth'], upg=['RAIL', 'SONICW'], built=CYBASE, res=['Rail Gun Loadout', 'Sonic Cannon Loadout']),
    'GDIForwardBattleBase': S('Advanced Base Defense', ['Select Loadout', 'Detects Stealth', 'Repairs nearby Vehicles and Aircraft', 'Can pack up into a Rig'], upg=['HE', 'BD', 'THERMO', 'RAIL', 'AA'], res=['Rail Gun Loadout', 'Sonic Cannon Loadout']),
    'PlayerMoneyCrate': S('Crate', ['Donates resources to allies in need'], upg=[], built=['Crane']),
    # ---------------------------------------------------------------- neutral tech buildings
    'TechBuildingDropshipBay': S('Tech Structure', ['Trains reinforcements for the capturing faction'], upg=[], prod=['Units of the capturing faction']),
    'TechBuildingDefensiveTower': S('Tech Structure', [], upg=[]),
    'EMPControlCenter': S('Tech Structure', [], upg=[]),
    'TechBuildingMutantHovel': S('Production Structure', ['Strengthens nearby allied mutant Infantry', 'Replenishes Mutant Infantry Squads'], upg=[]),
    'TechBuildingExpansionPoint': S('Tech Structure', ['Capturing it provides ground control nearby', 'Ground control allows structure placement'], upg=[]),
    'NeutralObservationPost': S('Tech Structure', ['Capturing it provides vision and stealth detection'], upg=[]),
    'TechBuildingReinforcementBay': S('Tech Structure', ['Trains reinforcements for the capturing faction'], upg=[], prod=['Units of the capturing faction']),
    'SatelliteLaunchFacility': S('Tech Structure', ['Capturing it provides global upgrades', 'Only 2 upgrades at a time, lost if destroyed'], upg=[]),
    'TechBuildingSubwayHub': S('Tech Structure', ['Required for Subway Entrances to link up'], upg=[]),
    'TechBuildingSubwayNode': S('Tech Structure', ['Infantry and light Vehicles travel between Nodes', 'Excludes Harvesters and expansion units'], upg=[]),
    'FSC_TiberiumSiloIncome': S('Resource Structure', ['Capturing it generates $20 per second'], upg=[]),
    'FSC_TiberiumSiloPVEGameModeIncome': S('Resource Structure', ['Capturing it generates $50 per second'], upg=[]),
    'TechBuildingTiberiumSpike': S('Resource Structure', ['Capturing it provides a constant flow of resources'], upg=[]),
})

CRATE = lambda s: U('Crate', [s], dmg=[], strong=[], upg=[])
SPEC.update({
    'ArmorCrate': CRATE('Grants extra armor to the unit that grabs it'),
    'AttackRangeCrate': CRATE('Grants extra vision and range to the unit'),
    'CloakingCrate': CRATE('Grants stealth to the unit that grabs it'),
    'FirepowerCrate': CRATE('Grants extra firepower to the unit'),
    'MoneyCrate': CRATE('Gives $1,000 to the player'),
    'FSC_SupplyRequisitionCrate': CRATE('Gives resources to the player'),
    'HealingCrate': CRATE('Heals all units and Structures of the player'),
    'ROFCrate': CRATE('Grants extra rate of fire to the unit'),
    'ShroudCrate': CRATE('Reveals the whole map for a while, to allies too'),
    'SpeedCrate': CRATE('Grants extra mobility to the unit'),
    'TibFieldCrate': CRATE('Spawns a small Tiberium Field for the player'),
    'UnitCrate': CRATE('Gives a bonus unit to the player'),
    'VeterancyCrate': CRATE('Grants veterancy to the units of the player'),
    'GreenTiberiumCrystal': U('Tiberium Crystal', ['Harvest to generate resources', 'Standard value'], dmg=[], strong=[], upg=[]),
    'BlueTiberiumCrystal': U('Tiberium Crystal', ['Harvest to generate resources', 'High value'], dmg=[], strong=[], upg=[]),
    'RedTiberiumCrystal': U('Tiberium Crystal', ['Harvest to generate resources', 'Very high value'], dmg=[], strong=[], upg=[]),
})

DESTROYED = lambda what: U('Tech Structure', ['Can be recaptured to recover the %s' % what], dmg=[], strong=[], upg=[])
SPEC.update({
    'TechBuildingDropshipBayDestroyed': DESTROYED('Dropship Bay'),
    'TechBuildingEMPCenterDestroyed': DESTROYED('EMP Control Center'),
    'TechBuildingMutantHovelDestroyed': DESTROYED('Mutant Hovel'),
    'TechBuildingExpansionPointDestroyed': U('Utility Platform', ['Can be recaptured to recover the Outpost'], dmg=[], strong=[], upg=[]),
    'TechBuildingObservationPostDestroyed': DESTROYED('Observation Post'),
    'TechBuildingReinforcementBayDestroyed': DESTROYED('Reinforcement Bay'),
    'SatelliteLaunchFacilityDestroyed': DESTROYED('Research Facility'),
    'TechBuildingTiberiumSiloDestroyed': DESTROYED('Tiberium Silo'),
    'TechBuildingTiberiumSpikeDestroyed': DESTROYED('Tiberium Spike'),
})

# player powers and the two stock objects without XML (hand curation from their current strings)
SPEC.update({
    'GDIBattleship': U('Armored Ship', ['Bombard Spotted Target'], dmg=['CANNON'], strong=['Infantry', 'Vehicles', 'Structures'], upg=[]),
    'GDIHovercraft': U('Transport Vehicle', [], dmg=[], strong=[], upg=[]),
})

SPEC.update({
    'GDIColossus': U('Heavy Walker', ['Select Loadout'], upg=['HE', 'NANO', 'LRF', 'THERMO', 'RAIL', 'AA']),
})
for _n in ('Defensive', 'Intelligence', 'Offensive', 'Reinforcement', 'Reinforcements', 'Resource', 'Superweapon', 'Utility'):
    SPEC[_n + 'PlayerPower'] = U('Support Power', [], dmg=[], strong=[], upg=[])
