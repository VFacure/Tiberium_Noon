"""The master build order of Tiberium Noon TW (owner's order of 2026-11-21): one order per faction; every build queue lists its units as a
subsequence of it; the vanilla (stock Tiberium Wars) units of a faction come first, the added units (Firestorm / Noon additions, Kane's
Wrath imports, Zone units that are not stock) after all of them. Inside each of the two blocks the order is: infantry, vehicles
(light to heavy, epic last), aircraft.

Used by author_b12_072.py (to reorder the queues) and tools/validate_queue_order.py (to prove it).
Unit ids are GameObject ids; a PVEGameMode copy of a unit has the rank of its base unit.
"""

# 'vanilla' = the GameObject exists in the stock Tiberium Wars 1.0-1.9 data (by asset key; _Build/reports/b12/vanilla-units.json).
GDI = [
    # vanilla infantry
    'GDIRifleSoldierSquad', 'GDIMissileSoldierSquad', 'GDIEngineer', 'GDIGrenadeSoldierSquad', 'GDISniperSquad', 'GDIZoneTrooperSquad', 'GDICommando',
    # vanilla vehicles
    'GDISurveyor', 'GDIPitbull', 'GDIAPC', 'GDIPredator', 'GDIHarvester', 'GDIMCV', 'GDIRig', 'GDIMammoth', 'GDIJuggernaught',
    # vanilla aircraft
    'GDIOrca', 'GDIFireHawk',
    # added infantry
    'GDIMedicSquad', 'GDIZoneRaiderSquad', 'FSC_GDIZoneEnforcerSquad', 'GDIZoneDefenderSquad', 'FSC_GDIZoneLancerSquad', 'GDIJetpackTrooper', 'GDICommando_EA',
    # added vehicles
    'GDIFalcon', 'GDIWolverine', 'GDIMRT', 'GDISonicTank', 'GDISandstorm', 'GDIMobileEMP', 'FSC_GDIBulldog', 'FSC_GDIHunterTank', 'FSC_GDIMastodon',
    'FSC_GDISheppardTank', 'FSC_GDIShockwave', 'FSC_GDIWolf', 'GDITitan', 'GDIArmadillo', 'GDIDisruptor', 'FSC_GDIRhino', 'FSC_GDIThunderhead',
    'GDIOrcaBattleFortress', 'FSC_GDIMammothTank_EP1', 'GDIMammothMK2', 'GDIMARV', 'GDIColossus', 'GDIPaladinTank',
    # added aircraft
    'GDIHammerhead', 'FSC_GDIArcus', 'FSC_GDIHammerhead_EP1', 'FSC_GDIHurricane', 'FSC_GDIOrca_EP1', 'FSC_GDIPaladin', 'GDIKodiak',
]
NOD = [
    'NODMilitantSquad', 'NODMilitantRocketSquad', 'NODSaboteur', 'NODFanaticSquad', 'NODBlackHandSquad', 'NODShadowSquad', 'NODCommando', 'NODEmissary',
    'NODAttackBike', 'NODScorpionBuggy', 'NODRaiderTank', 'NODHarvester', 'NODMCV', 'NODFlameTank', 'NODStealthTank', 'NODBeamCannon', 'NODAvatar',
    'NODVenom', 'NODVertigo',
    'NODConfessorSquad', 'FSC_NODTemplarSquad', 'NODDecimatorSquad', 'NODObliterator', 'NODCyborgInfantrySquad', 'NODTiberiumTrooperSquad',
    'NODPummelerSquad', 'NODReaper', 'NODCyborgCommando',
    'NODReckoner', 'NODPhantom', 'NODSpecterArtillery', 'NODSpiderDrone', 'NODTerrorDrone', 'NODAvengerTank', 'NODToxinTank', 'FSC_NODIndra',
    'FSC_NODUnderminer', 'FSC_NODMantis', 'FSC_NODCenturion', 'FSC_NODFlameTank_EP1', 'FSC_NODMontauk', 'FSC_NODScorpionTank_EP1',
    'FSC_NODStealthTank_EP1', 'FSC_NODWidow', 'FSC_NODEiffel', 'NODRedeemer', 'NODDarkTwilight', 'NODLeviathan',
    'NODBanshee', 'FSC_NODBasilisk', 'FSC_NODCobra', 'FSC_NODHarpy', 'FSC_NODSalamander', 'FSC_NODSiren', 'FSC_NODViper',
]
ALIEN = [
    'AlienBuzzers', 'AlienRazorDroneSquad', 'AlienAssimilator', 'AlienShockTrooperSquad', 'AlienMastermind', 'AlienExplorer',
    'AlienHarvester', 'AlienMCV', 'AlienSeekerTank', 'AlienDevourerTank', 'AlienCorrupter', 'AlienAnnihilatorTripod',
    'AlienStormrider', 'AlienDevastatorWarship', 'AlienPlanetaryAssaultCarrier',
    'AlienHunterSquad', 'AlienCultistSquad', 'AlienGroundShakerSquad', 'AlienRavagerSquad', 'AlienHiveStalkerSquad',
    'AlienContaminator', 'AlienRazorback', 'AlienRazorbackDummySpawnerObject', 'AlienStingray', 'AlienMechapede', 'AlienMobileWarpBeacon',
    'FSC_AlienPhantasm', 'FSC_AlienShardWalker', 'AlienGuardianTank', 'AlienIrradiator', 'AlienEradicatorHexapod', 'AlienPlanetaryAnnihilator',
    'AlienReaver', 'AlienScourgeGunship', 'AlienWraith', 'AlienConquerorBattleship',
]
MUTANT = [
    'MutantMarauderSquad', 'MutantFiendSquad', 'MutantSalvager', 'MutantViceroidSquad', 'MutantSkirmisherSquad', 'MutantGhostStalker',
    'MutantPitbull', 'MutantHumvee', 'MutantAPC', 'MutantDevilsTongue', 'MutantMammoth', 'MutantMLRS',
]
MASTER = GDI + NOD + ALIEN + MUTANT
RANK = {u: i for i, u in enumerate(MASTER)}


def base(u):
    return u[:-len('PVEGameMode')] if u.endswith('PVEGameMode') else u


def rank(u):
    return RANK[base(u)]
