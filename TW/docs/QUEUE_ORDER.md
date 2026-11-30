# Build queue order (TW 0.1.9)

One master order per faction; every queue lists its units as a subsequence of it; vanilla (stock Tiberium Wars) units first, then ours;
inside each block: infantry, vehicles light to heavy, aircraft. Validator: `tools/validate_queue_order.py` (run on the decompile of the stream by `verify_b12_072.py`).
The master lists are in `_Build/tools/queue_master.py`; vanilla = `_Build/reports/b12/vanilla-units.json`.

## Master order GDI

`GDIRifleSoldierSquad`, `GDIMissileSoldierSquad`, `GDIEngineer`, `GDIGrenadeSoldierSquad`, `GDISniperSquad`, `GDIZoneTrooperSquad`, `GDICommando`, `GDISurveyor`, `GDIPitbull`, `GDIAPC`, `GDIPredator`, `GDIHarvester`, `GDIMCV`, `GDIRig`, `GDIMammoth`, `GDIJuggernaught`, `GDIOrca`, `GDIFireHawk`, `GDIMedicSquad`, `GDIZoneRaiderSquad`, `FSC_GDIZoneEnforcerSquad`, `GDIZoneDefenderSquad`, `FSC_GDIZoneLancerSquad`, `GDIJetpackTrooper`, `GDICommando_EA`, `GDIFalcon`, `GDIWolverine`, `GDIMRT`, `GDISonicTank`, `GDISandstorm`, `GDIMobileEMP`, `FSC_GDIBulldog`, `FSC_GDIHunterTank`, `FSC_GDIMastodon`, `FSC_GDISheppardTank`, `FSC_GDIShockwave`, `FSC_GDIWolf`, `GDITitan`, `GDIArmadillo`, `GDIDisruptor`, `FSC_GDIRhino`, `FSC_GDIThunderhead`, `GDIOrcaBattleFortress`, `FSC_GDIMammothTank_EP1`, `GDIMammothMK2`, `GDIMARV`, `GDIColossus`, `GDIPaladinTank`, `GDIHammerhead`, `FSC_GDIArcus`, `FSC_GDIHammerhead_EP1`, `FSC_GDIHurricane`, `FSC_GDIOrca_EP1`, `FSC_GDIPaladin`, `GDIKodiak`

## Master order NOD

`NODMilitantSquad`, `NODMilitantRocketSquad`, `NODSaboteur`, `NODFanaticSquad`, `NODBlackHandSquad`, `NODShadowSquad`, `NODCommando`, `NODEmissary`, `NODAttackBike`, `NODScorpionBuggy`, `NODRaiderTank`, `NODHarvester`, `NODMCV`, `NODFlameTank`, `NODStealthTank`, `NODBeamCannon`, `NODAvatar`, `NODVenom`, `NODVertigo`, `NODConfessorSquad`, `FSC_NODTemplarSquad`, `NODDecimatorSquad`, `NODObliterator`, `NODCyborgInfantrySquad`, `NODTiberiumTrooperSquad`, `NODPummelerSquad`, `NODReaper`, `NODCyborgCommando`, `NODReckoner`, `NODPhantom`, `NODSpecterArtillery`, `NODSpiderDrone`, `NODTerrorDrone`, `NODAvengerTank`, `NODToxinTank`, `FSC_NODIndra`, `FSC_NODUnderminer`, `FSC_NODMantis`, `FSC_NODCenturion`, `FSC_NODFlameTank_EP1`, `FSC_NODMontauk`, `FSC_NODScorpionTank_EP1`, `FSC_NODStealthTank_EP1`, `FSC_NODWidow`, `FSC_NODEiffel`, `NODRedeemer`, `NODDarkTwilight`, `NODLeviathan`, `NODBanshee`, `FSC_NODBasilisk`, `FSC_NODCobra`, `FSC_NODHarpy`, `FSC_NODSalamander`, `FSC_NODSiren`, `FSC_NODViper`

## Master order Scrin

`AlienBuzzers`, `AlienRazorDroneSquad`, `AlienAssimilator`, `AlienShockTrooperSquad`, `AlienMastermind`, `AlienExplorer`, `AlienHarvester`, `AlienMCV`, `AlienSeekerTank`, `AlienDevourerTank`, `AlienCorrupter`, `AlienAnnihilatorTripod`, `AlienStormrider`, `AlienDevastatorWarship`, `AlienPlanetaryAssaultCarrier`, `AlienHunterSquad`, `AlienCultistSquad`, `AlienGroundShakerSquad`, `AlienRavagerSquad`, `AlienHiveStalkerSquad`, `AlienContaminator`, `AlienRazorback`, `AlienRazorbackDummySpawnerObject`, `AlienStingray`, `AlienMechapede`, `AlienMobileWarpBeacon`, `FSC_AlienPhantasm`, `FSC_AlienShardWalker`, `AlienGuardianTank`, `AlienIrradiator`, `AlienEradicatorHexapod`, `AlienPlanetaryAnnihilator`, `AlienReaver`, `AlienScourgeGunship`, `AlienWraith`, `AlienConquerorBattleship`

## Master order Mutants

`MutantMarauderSquad`, `MutantFiendSquad`, `MutantSalvager`, `MutantViceroidSquad`, `MutantSkirmisherSquad`, `MutantGhostStalker`, `MutantPitbull`, `MutantHumvee`, `MutantAPC`, `MutantDevilsTongue`, `MutantMammoth`, `MutantMLRS`

## Before and after, every queue that changed (units only; other buttons keep their kind and order)

### AlienGatewayCommandSet
- before: AlienContaminator, AlienRazorback, AlienHarvester, AlienDevourerTank, AlienCorrupter, AlienStingray, AlienMechapede, AlienMobileWarpBeacon, AlienAnnihilatorTripod, FSC_AlienPhantasm, FSC_AlienShardWalker
- after: AlienHarvester, AlienDevourerTank, AlienCorrupter, AlienAnnihilatorTripod, AlienContaminator, AlienRazorback, AlienStingray, AlienMechapede, AlienMobileWarpBeacon, FSC_AlienPhantasm, FSC_AlienShardWalker

### AlienGatewayPVEGameModeCommandSet
- before: AlienContaminator, AlienRazorback, AlienHarvesterPVEGameMode, AlienDevourerTank, AlienCorrupter, AlienStingray, AlienMechapede, AlienMobileWarpBeaconPVEGameMode, AlienAnnihilatorTripod, FSC_AlienPhantasm, FSC_AlienShardWalker
- after: AlienHarvesterPVEGameMode, AlienDevourerTank, AlienCorrupter, AlienAnnihilatorTripod, AlienContaminator, AlienRazorback, AlienStingray, AlienMechapede, AlienMobileWarpBeaconPVEGameMode, FSC_AlienPhantasm, FSC_AlienShardWalker

### AlienMobileWarpBeaconCommandSet
- before: AlienRazorbackDummySpawnerObject, AlienMCV, AlienHiveStalkerSquad, AlienWraith
- after: AlienMCV, AlienDevastatorWarship, AlienPlanetaryAssaultCarrier, AlienHiveStalkerSquad, AlienRazorbackDummySpawnerObject, AlienWraith

### AlienMobileWarpBeaconPVEGameModeCommandSet
- before: AlienRazorbackDummySpawnerObject, AlienMCVPVEGameMode, AlienHiveStalkerSquad, AlienWraith
- after: AlienMCVPVEGameMode, AlienDevastatorWarship, AlienPlanetaryAssaultCarrier, AlienHiveStalkerSquad, AlienRazorbackDummySpawnerObject, AlienWraith

### AlienPortalCommandSet
- before: AlienBuzzers, AlienRazorDroneSquad, AlienAssimilator, AlienShockTrooperSquad, AlienRavagerSquad, AlienMastermind
- after: AlienBuzzers, AlienRazorDroneSquad, AlienAssimilator, AlienShockTrooperSquad, AlienMastermind, AlienRavagerSquad

### AlienPortalPVEGameModeCommandSet
- before: AlienBuzzers, AlienRazorDroneSquad, AlienAssimilatorPVEGameMode, AlienShockTrooperSquad, AlienRavagerSquad, AlienMastermindPVEGameMode
- after: AlienBuzzers, AlienRazorDroneSquad, AlienAssimilatorPVEGameMode, AlienShockTrooperSquad, AlienMastermindPVEGameMode, AlienRavagerSquad

### AlienWarpBeaconCommandSet
- before: AlienRazorbackDummySpawnerObject, AlienStormrider, AlienMCV, AlienDevastatorWarship, AlienPlanetaryAssaultCarrier, AlienConquerorBattleship
- after: AlienMCV, AlienStormrider, AlienDevastatorWarship, AlienPlanetaryAssaultCarrier, AlienRazorbackDummySpawnerObject, AlienConquerorBattleship

### AlienWarpBeaconPVEGameModeCommandSet
- before: AlienRazorbackDummySpawnerObject, AlienStormrider, AlienMCVPVEGameMode, AlienDevastatorWarship, AlienPlanetaryAssaultCarrier, AlienConquerorBattleship
- after: AlienMCVPVEGameMode, AlienStormrider, AlienDevastatorWarship, AlienPlanetaryAssaultCarrier, AlienRazorbackDummySpawnerObject, AlienConquerorBattleship

### AlienWarpChasmCommandSet
- before: AlienContaminator, AlienRazorback, AlienHarvester, AlienDevourerTank, AlienCorrupter, AlienStingray, AlienMechapede, AlienMobileWarpBeacon, AlienAnnihilatorTripod, FSC_AlienPhantasm, FSC_AlienShardWalker, AlienEradicatorHexapod, AlienPlanetaryAnnihilator
- after: AlienHarvester, AlienDevourerTank, AlienCorrupter, AlienAnnihilatorTripod, AlienContaminator, AlienRazorback, AlienStingray, AlienMechapede, AlienMobileWarpBeacon, FSC_AlienPhantasm, FSC_AlienShardWalker, AlienEradicatorHexapod, AlienPlanetaryAnnihilator

### AlienWarpChasmPVEGameModeCommandSet
- before: AlienContaminator, AlienRazorback, AlienHarvesterPVEGameMode, AlienDevourerTank, AlienCorrupter, AlienStingray, AlienMechapede, AlienMobileWarpBeaconPVEGameMode, AlienAnnihilatorTripod, FSC_AlienPhantasm, FSC_AlienShardWalker, AlienEradicatorHexapod, AlienPlanetaryAnnihilator
- after: AlienHarvesterPVEGameMode, AlienDevourerTank, AlienCorrupter, AlienAnnihilatorTripod, AlienContaminator, AlienRazorback, AlienStingray, AlienMechapede, AlienMobileWarpBeaconPVEGameMode, FSC_AlienPhantasm, FSC_AlienShardWalker, AlienEradicatorHexapod, AlienPlanetaryAnnihilator

### AllUnitsConstruct_CommandSet
- before: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIEngineerPVEGameMode, GDIGrenadeSoldierSquad, GDISniperSquad, GDIMedicSquad, GDIZoneTrooperSquad, GDIZoneRaiderSquad, GDICommando, GDIFalcon, GDIPredator, GDIWolverine, GDIHarvester, GDIHarvesterPVEGameMode, GDIMCV, GDIMCVPVEGameMode, GDIMRT, GDISonicTank, GDIRig, GDISandstorm, GDIMobileEMP, GDIMammoth, GDIJuggernaught, GDIJetpackTrooper, GDIZoneDefenderSquad, GDICommando_EA, GDIPitbull, GDIAPC, GDITitan, GDIArmadillo, GDIDisruptor, GDIMARV, GDIMammothMK2, GDISurveyor, GDIOrca, GDIHammerhead, GDIFireHawk, GDIKodiak, GDIOrcaBattleFortress, NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODSaboteurPVEGameMode, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, NODCommando, NODConfessorSquad, NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODCyborgInfantrySquad, NODTiberiumTrooperSquad, NODPummelerSquad, NODReaper, NODCyborgCommando, NODHarvester, NODHarvesterPVEGameMode, NODMCV, NODMCVPVEGameMode, NODFlameTank, NODReckoner, NODBeamCannon, NODPhantom, NODStealthTank, NODSpecterArtillery, NODAvatar, NODTerrorDrone, NODDecimatorSquad, NODObliterator, NODAvengerTank, NODToxinTank, NODSpiderDrone, NODRedeemer, NODDarkTwilight, NODEmissary, NODVenom, NODVertigo, NODBanshee, NODLeviathan, NODMantis, MutantPitbull, MutantHumvee, MutantAPC, MutantDevilsTongue, MutantMammoth, MutantMLRS, AlienBuzzers, AlienRazorDroneSquad, AlienAssimilator, AlienAssimilatorPVEGameMode, AlienShockTrooperSquad, AlienRavagerSquad, AlienMastermind, AlienMastermindPVEGameMode, AlienContaminator, AlienRazorback, AlienHarvester, AlienHarvesterPVEGameMode, AlienCorrupter, AlienStingray, AlienMechapede, AlienMobileWarpBeacon, AlienMobileWarpBeaconPVEGameMode, AlienAnnihilatorTripod, AlienEradicatorHexapod, AlienPlanetaryAnnihilator, AlienHunterSquad, AlienCultistSquad, AlienGroundShakerSquad, AlienGuardianTank, AlienIrradiator, AlienReaver, AlienScourgeGunship, AlienExplorer, AlienStormrider, AlienMCV, AlienMCVPVEGameMode, AlienDevastatorWarship, AlienPlanetaryAssaultCarrier, AlienConquerorBattleship, AlienSeekerTank, MutantMarauderSquad, MutantFiendSquad, MutantSalvager, MutantSalvagerPVEGameMode, MutantViceroidSquad, MutantSkirmisherSquad, MutantGhostStalker
- after: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIEngineerPVEGameMode, GDIGrenadeSoldierSquad, GDISniperSquad, GDIZoneTrooperSquad, GDICommando, GDISurveyor, GDIPitbull, GDIAPC, GDIPredator, GDIHarvester, GDIHarvesterPVEGameMode, GDIMCV, GDIMCVPVEGameMode, GDIRig, GDIMammoth, GDIJuggernaught, GDIOrca, GDIFireHawk, GDIMedicSquad, GDIZoneRaiderSquad, GDIZoneDefenderSquad, GDIJetpackTrooper, GDICommando_EA, GDIFalcon, GDIWolverine, GDIMRT, GDISonicTank, GDISandstorm, GDIMobileEMP, GDITitan, GDIArmadillo, GDIDisruptor, GDIOrcaBattleFortress, GDIMammothMK2, GDIMARV, GDIHammerhead, GDIKodiak, NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODSaboteurPVEGameMode, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, NODCommando, NODEmissary, NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODHarvesterPVEGameMode, NODMCV, NODMCVPVEGameMode, NODFlameTank, NODStealthTank, NODBeamCannon, NODAvatar, NODVenom, NODVertigo, NODConfessorSquad, NODDecimatorSquad, NODObliterator, NODCyborgInfantrySquad, NODTiberiumTrooperSquad, NODPummelerSquad, NODReaper, NODCyborgCommando, NODReckoner, NODPhantom, NODSpecterArtillery, NODSpiderDrone, NODTerrorDrone, NODAvengerTank, NODToxinTank, NODRedeemer, NODDarkTwilight, NODLeviathan, NODBanshee, AlienBuzzers, AlienRazorDroneSquad, AlienAssimilator, AlienAssimilatorPVEGameMode, AlienShockTrooperSquad, AlienMastermind, AlienMastermindPVEGameMode, AlienExplorer, AlienHarvester, AlienHarvesterPVEGameMode, AlienMCV, AlienMCVPVEGameMode, AlienSeekerTank, AlienCorrupter, AlienAnnihilatorTripod, AlienStormrider, AlienDevastatorWarship, AlienPlanetaryAssaultCarrier, AlienHunterSquad, AlienCultistSquad, AlienGroundShakerSquad, AlienRavagerSquad, AlienContaminator, AlienRazorback, AlienStingray, AlienMechapede, AlienMobileWarpBeacon, AlienMobileWarpBeaconPVEGameMode, AlienGuardianTank, AlienIrradiator, AlienEradicatorHexapod, AlienPlanetaryAnnihilator, AlienReaver, AlienScourgeGunship, AlienConquerorBattleship, MutantMarauderSquad, MutantFiendSquad, MutantSalvager, MutantSalvagerPVEGameMode, MutantViceroidSquad, MutantSkirmisherSquad, MutantGhostStalker, MutantPitbull, MutantHumvee, MutantAPC, MutantDevilsTongue, MutantMammoth, MutantMLRS

### FR_AI_FSC_GDIDefensiveCrawler_DeployedCommandSet
- before: GDIFalcon, GDIPredator, GDIHarvester, GDIMCV, GDIMRT, GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIGrenadeSoldierSquad, GDISniperSquad, GDIMedicSquad, GDIZoneTrooperSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, FSC_GDIRhino, FSC_GDIThunderhead, GDIJetpackTrooper, GDITitan, GDIArmadillo, GDICommando, GDICommando_EA, GDIDisruptor, GDIOrcaBattleFortress
- after: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIGrenadeSoldierSquad, GDISniperSquad, GDIZoneTrooperSquad, GDICommando, GDIPredator, GDIHarvester, GDIMCV, GDIMedicSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, GDIJetpackTrooper, GDICommando_EA, GDIFalcon, GDIMRT, GDITitan, GDIArmadillo, GDIDisruptor, GDIOrcaBattleFortress

### FR_AI_FSC_GDIOffensiveCrawler_DeployedCommandSet
- before: GDIFalcon, GDIPredator, GDIWolverine, GDIHarvester, GDIMCV, GDIMRT, GDISonicTank, GDIRig, GDISandstorm, GDIMobileEMP, GDIMammoth, GDIJuggernaught, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf, GDIMARV, GDIMammothMK2
- after: GDIPredator, GDIHarvester, GDIMCV, GDIRig, GDIMammoth, GDIJuggernaught, GDIFalcon, GDIWolverine, GDIMRT, GDISonicTank, GDISandstorm, GDIMobileEMP, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf

### FR_AI_FSC_GDISupportCrawler_StructureAircraftCommandSet
- before: GDIOrca, GDIHammerhead, GDIFireHawk, FSC_GDIArcus, FSC_GDIHammerhead_EP1, FSC_GDIHurricane, FSC_GDIOrca_EP1, FSC_GDIPaladin, GDIFalcon, GDIPredator, GDIHarvester, GDIMCV, GDIMRT
- after: GDIPredator, GDIHarvester, GDIMCV, GDIOrca, GDIFireHawk, GDIFalcon, GDIMRT, GDIHammerhead, FSC_GDIArcus, FSC_GDIHammerhead_EP1, FSC_GDIHurricane, FSC_GDIOrca_EP1, FSC_GDIPaladin

### FR_AI_FSC_NODDefensiveCrawler_DeployedCommandSet
- before: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator, FSC_NODIndra, FSC_NODUnderminer, NODTerrorDrone, NODAvengerTank, NODToxinTank, NODCommando, NODSpiderDrone, NODMantis
- after: NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, NODCommando, NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator, NODSpiderDrone, NODTerrorDrone, NODAvengerTank, NODToxinTank, FSC_NODIndra, FSC_NODUnderminer

### FR_AI_FSC_NODOffensiveCrawler_DeployedCommandSet
- before: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODFlameTank, NODReckoner, NODBeamCannon, NODPhantom, NODStealthTank, NODSpecterArtillery, NODAvatar, FSC_NODCenturion, FSC_NODEiffel, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow, NODRedeemer, NODDarkTwilight
- after: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODFlameTank, NODStealthTank, NODBeamCannon, NODAvatar, NODReckoner, NODPhantom, NODSpecterArtillery, FSC_NODCenturion, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow

### FR_AI_FSC_NODSupportCrawler_StructureAircraftCommandSet
- before: NODVenom, NODVertigo, NODBanshee, FSC_NODBasilisk, FSC_NODCobra, FSC_NODHarpy, FSC_NODSalamander, FSC_NODSiren, FSC_NODViper, NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV
- after: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODVenom, NODVertigo, NODBanshee, FSC_NODBasilisk, FSC_NODCobra, FSC_NODHarpy, FSC_NODSalamander, FSC_NODSiren, FSC_NODViper

### FSC_Consumed_GDIConstructionYardCommandSet
- before: GDIColossus, GDISurveyor
- after: GDISurveyor, GDIColossus

### FSC_GDIDefensiveCrawler_DeployedCommandSet
- before: GDIFalcon, GDIPredator, GDIHarvester, GDIMCV, GDIMRT, GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIGrenadeSoldierSquad, GDISniperSquad, GDIMedicSquad, GDIZoneTrooperSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, FSC_GDIRhino, FSC_GDIThunderhead, GDIJetpackTrooper, GDITitan, GDIArmadillo, GDICommando, GDICommando_EA, GDIDisruptor, GDIOrcaBattleFortress
- after: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIGrenadeSoldierSquad, GDISniperSquad, GDIZoneTrooperSquad, GDICommando, GDIPredator, GDIHarvester, GDIMCV, GDIMedicSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, GDIJetpackTrooper, GDICommando_EA, GDIFalcon, GDIMRT, GDITitan, GDIArmadillo, GDIDisruptor, GDIOrcaBattleFortress

### FSC_GDIOffensiveCrawler_DeployedCommandSet
- before: GDIFalcon, GDIPredator, GDIWolverine, GDIHarvester, GDIMCV, GDIMRT, GDISonicTank, GDIRig, GDISandstorm, GDIMobileEMP, GDIMammoth, GDIJuggernaught, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf, GDIMARV, GDIMammothMK2
- after: GDIPredator, GDIHarvester, GDIMCV, GDIRig, GDIMammoth, GDIJuggernaught, GDIFalcon, GDIWolverine, GDIMRT, GDISonicTank, GDISandstorm, GDIMobileEMP, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf

### FSC_GDISupportCrawler_StructureAircraftCommandSet
- before: GDIOrca, GDIHammerhead, GDIFireHawk, FSC_GDIArcus, FSC_GDIHammerhead_EP1, FSC_GDIHurricane, FSC_GDIOrca_EP1, FSC_GDIPaladin, GDIFalcon, GDIPredator, GDIHarvester, GDIMCV, GDIMRT
- after: GDIPredator, GDIHarvester, GDIMCV, GDIOrca, GDIFireHawk, GDIFalcon, GDIMRT, GDIHammerhead, FSC_GDIArcus, FSC_GDIHammerhead_EP1, FSC_GDIHurricane, FSC_GDIOrca_EP1, FSC_GDIPaladin

### FSC_NODDefensiveCrawler_DeployedCommandSet
- before: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator, FSC_NODIndra, FSC_NODUnderminer, NODTerrorDrone, NODAvengerTank, NODToxinTank, NODCommando, NODSpiderDrone, NODMantis
- after: NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, NODCommando, NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator, NODSpiderDrone, NODTerrorDrone, NODAvengerTank, NODToxinTank, FSC_NODIndra, FSC_NODUnderminer

### FSC_NODOffensiveCrawler_DeployedCommandSet
- before: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODFlameTank, NODReckoner, NODBeamCannon, NODPhantom, NODStealthTank, NODSpecterArtillery, NODAvatar, FSC_NODCenturion, FSC_NODEiffel, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow, NODRedeemer, NODDarkTwilight
- after: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODFlameTank, NODStealthTank, NODBeamCannon, NODAvatar, NODReckoner, NODPhantom, NODSpecterArtillery, FSC_NODCenturion, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow

### FSC_NODSupportCrawler_StructureAircraftCommandSet
- before: NODVenom, NODVertigo, NODBanshee, FSC_NODBasilisk, FSC_NODCobra, FSC_NODHarpy, FSC_NODSalamander, FSC_NODSiren, FSC_NODViper, NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV
- after: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODVenom, NODVertigo, NODBanshee, FSC_NODBasilisk, FSC_NODCobra, FSC_NODHarpy, FSC_NODSalamander, FSC_NODSiren, FSC_NODViper

### GDIAirTowerCommandSet
- before: GDIOrca, GDIHammerhead, GDIFireHawk, FSC_GDIArcus, FSC_GDIHammerhead_EP1, FSC_GDIHurricane, FSC_GDIOrca_EP1, FSC_GDIPaladin
- after: GDIOrca, GDIFireHawk, GDIHammerhead, FSC_GDIArcus, FSC_GDIHammerhead_EP1, FSC_GDIHurricane, FSC_GDIOrca_EP1, FSC_GDIPaladin

### GDIBarracksCommandSet
- before: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIGrenadeSoldierSquad, GDISniperSquad, GDIMedicSquad, GDIZoneTrooperSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, GDICommando, GDICommando_EA
- after: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIGrenadeSoldierSquad, GDISniperSquad, GDIZoneTrooperSquad, GDICommando, GDIMedicSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, GDICommando_EA

### GDIBarracksPVEGameModeCommandSet
- before: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineerPVEGameMode, GDIGrenadeSoldierSquad, GDISniperSquad, GDIMedicSquad, GDIZoneTrooperSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, GDICommando, GDICommando_EA
- after: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineerPVEGameMode, GDIGrenadeSoldierSquad, GDISniperSquad, GDIZoneTrooperSquad, GDICommando, GDIMedicSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, GDICommando_EA

### GDIDropshipBayCommandSet
- before: FSC_GDIRhino, FSC_GDIThunderhead, GDIJetpackTrooper, GDITitan, GDIArmadillo, GDIDisruptor, GDIOrcaBattleFortress, FSC_GDIZoneEnforcerSquad, FSC_GDIZoneLancerSquad
- after: GDIRifleSoldierSquad, GDIMissileSoldierSquad, GDIEngineer, GDIGrenadeSoldierSquad, GDISniperSquad, GDIZoneTrooperSquad, GDICommando, GDIPredator, GDIHarvester, GDIMCV, GDIMedicSquad, GDIZoneRaiderSquad, FSC_GDIZoneEnforcerSquad, GDIZoneDefenderSquad, FSC_GDIZoneLancerSquad, GDIJetpackTrooper, GDICommando_EA, GDIFalcon, GDIMRT, GDITitan, GDIArmadillo, GDIDisruptor, GDIOrcaBattleFortress

### GDIReclamatorHubCommandSet
- before: GDIFalcon, GDIPredator, GDIWolverine, GDIHarvester, GDIMCV, GDIMRT, GDISonicTank, GDIRig, GDISandstorm, GDIMobileEMP, GDIMammoth, GDIJuggernaught, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf, GDIMARV, GDIMammothMK2
- after: GDIPredator, GDIHarvester, GDIMCV, GDIRig, GDIMammoth, GDIJuggernaught, GDIFalcon, GDIWolverine, GDIMRT, GDISonicTank, GDISandstorm, GDIMobileEMP, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf, FSC_GDIRhino, FSC_GDIThunderhead, GDIMammothMK2, GDIMARV

### GDIReclamatorHubPVEGameModeCommandSet
- before: GDIFalcon, GDIPredator, GDIWolverine, GDIHarvesterPVEGameMode, GDIMCVPVEGameMode, GDIMRT, GDISonicTank, GDIRig, GDISandstorm, GDIMobileEMP, GDIMammoth, GDIJuggernaught, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf, GDIMARV, GDIMammothMK2
- after: GDIPredator, GDIHarvesterPVEGameMode, GDIMCVPVEGameMode, GDIRig, GDIMammoth, GDIJuggernaught, GDIFalcon, GDIWolverine, GDIMRT, GDISonicTank, GDISandstorm, GDIMobileEMP, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf, GDIMammothMK2, GDIMARV

### GDIWarFactoryCommandSet
- before: GDIFalcon, GDIPredator, GDIWolverine, GDIHarvester, GDIMCV, GDIMRT, GDISonicTank, GDIRig, GDISandstorm, GDIMobileEMP, GDIMammoth, GDIJuggernaught, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf
- after: GDIPredator, GDIHarvester, GDIMCV, GDIRig, GDIMammoth, GDIJuggernaught, GDIFalcon, GDIWolverine, GDIMRT, GDISonicTank, GDISandstorm, GDIMobileEMP, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf

### GDIWarFactoryPVEGameModeCommandSet
- before: GDIFalcon, GDIPredator, GDIWolverine, GDIHarvesterPVEGameMode, GDIMCVPVEGameMode, GDIMRT, GDISonicTank, GDIRig, GDISandstorm, GDIMobileEMP, GDIMammoth, GDIJuggernaught, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMammothTank_EP1, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf
- after: GDIPredator, GDIHarvesterPVEGameMode, GDIMCVPVEGameMode, GDIRig, GDIMammoth, GDIJuggernaught, GDIFalcon, GDIWolverine, GDIMRT, GDISonicTank, GDISandstorm, GDIMobileEMP, FSC_GDIBulldog, FSC_GDIHunterTank, FSC_GDIMastodon, FSC_GDISheppardTank, FSC_GDIShockwave, FSC_GDIWolf

### NODDropZoneCommandSet
- before: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODFlameTank, NODReckoner, NODBeamCannon, NODPhantom, NODStealthTank, NODSpecterArtillery, NODAvatar, FSC_NODCenturion, FSC_NODEiffel, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow
- after: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODFlameTank, NODStealthTank, NODBeamCannon, NODAvatar, NODReckoner, NODPhantom, NODSpecterArtillery, FSC_NODCenturion, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow

### NODDropZonePVEGameModeCommandSet
- before: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvesterPVEGameMode, NODMCVPVEGameMode, NODFlameTank, NODReckoner, NODBeamCannon, NODPhantom, NODStealthTank, NODSpecterArtillery, NODAvatar, FSC_NODCenturion, FSC_NODEiffel, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow
- after: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvesterPVEGameMode, NODMCVPVEGameMode, NODFlameTank, NODStealthTank, NODBeamCannon, NODAvatar, NODReckoner, NODPhantom, NODSpecterArtillery, FSC_NODCenturion, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow

### NODDropshipBayCommandSet
- before: FSC_NODIndra, FSC_NODUnderminer, NODTerrorDrone, NODAvengerTank, NODToxinTank, NODSpiderDrone, NODMantis, FSC_NODTemplarSquad
- after: NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, NODCommando, NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator, NODSpiderDrone, NODTerrorDrone, NODAvengerTank, NODToxinTank, FSC_NODIndra, FSC_NODUnderminer

### NODHandOfNODCommandSet
- before: NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator, NODCommando
- after: NODMilitantSquad, NODMilitantRocketSquad, NODSaboteur, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, NODCommando, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator

### NODHandOfNODPVEGameModeCommandSet
- before: NODMilitantSquad, NODMilitantRocketSquad, NODSaboteurPVEGameMode, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator, NODCommando
- after: NODMilitantSquad, NODMilitantRocketSquad, NODSaboteurPVEGameMode, NODFanaticSquad, NODBlackHandSquad, NODShadowSquad, NODCommando, FSC_NODTemplarSquad, NODDecimatorSquad, NODObliterator

### NODWarmechFacilityCommandSet
- before: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODFlameTank, NODReckoner, NODBeamCannon, NODPhantom, NODStealthTank, NODSpecterArtillery, NODAvatar, FSC_NODCenturion, FSC_NODEiffel, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow, NODRedeemer, NODDarkTwilight
- after: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvester, NODMCV, NODFlameTank, NODStealthTank, NODBeamCannon, NODAvatar, NODReckoner, NODPhantom, NODSpecterArtillery, FSC_NODCenturion, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow, NODRedeemer, NODDarkTwilight

### NODWarmechFacilityPVEGameModeCommandSet
- before: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvesterPVEGameMode, NODMCVPVEGameMode, NODFlameTank, NODReckoner, NODBeamCannon, NODPhantom, NODStealthTank, NODSpecterArtillery, NODAvatar, FSC_NODCenturion, FSC_NODEiffel, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow, NODRedeemer, NODDarkTwilight
- after: NODAttackBike, NODScorpionBuggy, NODRaiderTank, NODHarvesterPVEGameMode, NODMCVPVEGameMode, NODFlameTank, NODStealthTank, NODBeamCannon, NODAvatar, NODReckoner, NODPhantom, NODSpecterArtillery, FSC_NODCenturion, FSC_NODFlameTank_EP1, FSC_NODMontauk, FSC_NODScorpionTank_EP1, FSC_NODStealthTank_EP1, FSC_NODWidow, NODRedeemer, NODDarkTwilight

### NeutralDropshipBayCommandSet
- before: GDIJetpackTrooper, GDIZoneDefenderSquad, GDICommando_EA, NODTerrorDrone, NODDecimatorSquad, NODObliterator, AlienHunterSquad, AlienCultistSquad, AlienGroundShakerSquad, GDITitan, GDIArmadillo, GDIDisruptor, NODAvengerTank, NODToxinTank, NODSpiderDrone, AlienGuardianTank, AlienIrradiator, AlienReaver, GDIOrcaBattleFortress, NODMantis, AlienScourgeGunship, MutantPitbull, MutantHumvee, MutantAPC, MutantDevilsTongue, MutantMammoth, MutantMLRS
- after: GDIZoneDefenderSquad, GDIJetpackTrooper, GDICommando_EA, GDITitan, GDIArmadillo, GDIDisruptor, GDIOrcaBattleFortress, NODDecimatorSquad, NODObliterator, NODSpiderDrone, NODTerrorDrone, NODAvengerTank, NODToxinTank, AlienHunterSquad, AlienCultistSquad, AlienGroundShakerSquad, AlienGuardianTank, AlienIrradiator, AlienReaver, AlienScourgeGunship, MutantPitbull, MutantHumvee, MutantAPC, MutantDevilsTongue, MutantMammoth, MutantMLRS
