# Round 6 implementation log: Scrin units and all ArmorTemplates (the earlier part 1)

Format: file, field, old, new. BLAST values are the proposed row minus 10 (final pass). Native armors are new same-id override assets copied from the native 1.12 source; old value "(absent...)" means the row was the Default (100%).

## Armor templates

- `GenericInfantryArmor` | LASER | (absent, Default 100%) | 15%
- `GenericInfantryArmor` | BLAST | (absent, Default 100%) | 50%
- `GenericInfantryArmor_TiberiumInfused` | LASER | (absent, Default 100%) | 15%
- `GenericInfantryArmor_TiberiumInfused` | BLAST | (absent, Default 100%) | 50%
- `GenericLightInfantryArmor` | LASER | (absent, Default 100%) | 20%
- `GenericLightInfantryArmor` | BLAST | (absent, Default 100%) | 55%
- `GenericLightInfantryArmor_TiberiumInfused` | LASER | (absent, Default 100%) | 20%
- `GenericLightInfantryArmor_TiberiumInfused` | BLAST | (absent, Default 100%) | 55%
- `GenericArmoredSoldierArmor` | LASER | (absent, Default 50%) | 15%
- `GenericArmoredSoldierArmor` | BLAST | (absent, Default 50%) | 50%
- `GenericArmoredSoldierArmor_TiberiumInfused` | LASER | (absent, Default 50%) | 15%
- `GenericArmoredSoldierArmor_TiberiumInfused` | BLAST | (absent, Default 50%) | 50%
- `GenericHeavyTrooperArmor` | LASER | (absent, Default 100%) | 15%
- `GenericHeavyTrooperArmor` | BLAST | (absent, Default 100%) | 45%
- `GenericHeavyTrooperArmor_TiberiumInfused` | LASER | (absent, Default 100%) | 15%
- `GenericHeavyTrooperArmor_TiberiumInfused` | BLAST | (absent, Default 100%) | 45%
- `GDICommandoArmor` | LASER | (absent, Default 100%) | 15%
- `GDICommandoArmor` | BLAST | (absent, Default 100%) | 50%
- `NODCyborgInfantryArmor` | LASER | (absent, Default 100%) | 60%
- `NODCyborgInfantryArmor` | BLAST | (absent, Default 100%) | 65%
- `NODHeavyCyborgArmor` | LASER | (absent, Default 100%) | 60%
- `NODHeavyCyborgArmor` | BLAST | (absent, Default 100%) | 65%
- `AlienBuzzerArmor` | LASER | (absent, Default 100%) | 20%
- `AlienBuzzerArmor` | BLAST | (absent, Default 100%) | 55%
- `AlienHunterArmor` | LASER | (absent, Default 100%) | 15%
- `AlienHunterArmor` | BLAST | (absent, Default 100%) | 50%
- `AlienRavagerArmor` | LASER | (absent, Default 100%) | 15%
- `AlienRavagerArmor` | BLAST | (absent, Default 100%) | 60%
- `GenericLightVehicleArmor` | LASER | (absent, Default 100%) | 100%
- `GenericLightVehicleArmor` | BLAST | (absent, Default 100%) | 50%
- `GenericLightVehicleArmor_NoDA` | LASER | (absent, Default 100%) | 100%
- `GenericLightVehicleArmor_NoDA` | BLAST | (absent, Default 100%) | 50%
- `GenericVehicleArmor` | LASER | (absent, Default 100%) | 100%
- `GenericVehicleArmor` | BLAST | (absent, Default 100%) | 45%
- `GenericVehicleArmor_DozerBlade` | LASER | (absent, Default 100%) | 100%
- `GenericVehicleArmor_DozerBlade` | BLAST | (absent, Default 100%) | 45%
- `GenericHoverVehicleArmor` | LASER | (absent, Default 100%) | 120%
- `GenericHoverVehicleArmor` | BLAST | (absent, Default 100%) | 50%
- `GenericHoverVehicleArmor_NoDA` | LASER | (absent, Default 100%) | 120%
- `GenericHoverVehicleArmor_NoDA` | BLAST | (absent, Default 100%) | 50%
- `GenericMCVArmor` | LASER | (absent, Default 100%) | 100%
- `GenericMCVArmor` | BLAST | (absent, Default 100%) | 45%
- `GenericHarvesterArmor` | LASER | (absent, Default 100%) | 90%
- `GenericHarvesterArmor` | BLAST | (absent, Default 100%) | 45%
- `GenericExpansionUnitArmor` | LASER | (absent, Default 100%) | 100%
- `GenericExpansionUnitArmor` | BLAST | (absent, Default 100%) | 65%
- `GenericAircraftArmor` | LASER | (absent, Default 100%) | 100%
- `GenericAircraftArmor` | BLAST | (absent, Default 100%) | 65%
- `GDIAircraftCeramicArmor` | LASER | (absent, Default 100%) | 85%
- `GDIAircraftCeramicArmor` | BLAST | (absent, Default 100%) | 75%
- `EpicAircraftUnitArmor` | LASER | (absent, Default 100%) | 50%
- `EpicAircraftUnitArmor` | BLAST | (absent, Default 100%) | 40%
- `GDIEpicVehicleUnitArmor` | LASER | (absent, Default 100%) | 42%
- `GDIEpicVehicleUnitArmor` | BLAST | (absent, Default 100%) | 40%
- `NODEpicVehicleUnitArmor` | LASER | (absent, Default 100%) | 30%
- `NODEpicVehicleUnitArmor` | BLAST | (absent, Default 100%) | 40%
- `AlienEpicVehicleUnitArmor` | LASER | (absent, Default 100%) | 33%
- `AlienEpicVehicleUnitArmor` | BLAST | (absent, Default 100%) | 40%
- `GenericBuildingArmor` | LASER | (absent, Default 100%) | 75%
- `GenericBuildingArmor` | BLAST | (absent, Default 100%) | 65%
- `GenericMediumBuildingArmor` | LASER | (absent, Default 100%) | 100%
- `GenericMediumBuildingArmor` | BLAST | (absent, Default 100%) | 65%
- `ArmorTemplate_AlienDominatorRavagerArmor.xml [FSC_AlienDominatorRavagerArmor]` | BLAST | 9.999999% | 40%
- `ArmorTemplate_GenericAlienUnit_ShieldBody.xml [FSC_GenericAlienUnit_ShieldBody]` | LASER | 40% | 45%
- `ArmorTemplate_GenericAlienUnit_ShieldBody.xml [FSC_GenericAlienUnit_ShieldBody]` | BLAST | 20% | 15%
- `ArmorTemplate_GenericAlienVehicleArmor.xml [FSC_GenericAlienVehicleArmor]` | LASER | 90% | 100%
- `ArmorTemplate_GenericAlienVehicleArmor.xml [FSC_GenericAlienVehicleArmor]` | BLAST | 45% | 45%
- `ArmorTemplate_GDIMammothMKIVArmor.xml [FSC_GDIMammothMKIVArmor]` | BLAST | 9.999999% | 40%
- `ArmorTemplate_NODRedeemerArmor.xml [FSC_NODRedeemerArmor]` | BLAST | 7% | 40%
- `ArmorTemplate_NODMontaukArmor_SPUltimateDefence.xml [FSC_NODMontaukArmor_SPUltimateDefence]` | CANNON | 22% | 24%
- `ArmorTemplate_NODMontaukArmor_SPUltimateDefence.xml [FSC_NODMontaukArmor_SPUltimateDefence]` | ROCKET | 9.999999% | 17.6%
- `ArmorTemplate_NODMontaukArmor_SPUltimateDefence.xml [FSC_NODMontaukArmor_SPUltimateDefence]` | GRENADE | 4% | 5.6%
- `ArmorTemplate_NODMontaukArmor_SPUltimateDefence.xml [FSC_NODMontaukArmor_SPUltimateDefence]` | GUN | 3% | 3.2%
- `ArmorTemplate_NODMontaukArmor_SPUltimateDefence.xml [FSC_NODMontaukArmor_SPUltimateDefence]` | LASER | 30% | 24%
- `ArmorTemplate_NODMontaukArmor_SPUltimateDefence.xml [FSC_NODMontaukArmor_SPUltimateDefence]` | BLAST | 4% | 30%
- `ArmorTemplate_FSC_GenericVehicleArmor_NODUnderminer.xml [FSC_GenericVehicleArmor_NODUnderminer]` | LASER | 100% | 85%
- `ArmorTemplate_FSC_GenericVehicleArmor_NODUnderminer.xml [FSC_GenericVehicleArmor_NODUnderminer]` | BLAST | 35% | 45%
- `ArmorTemplate_GenericWalkerArmor.xml [FSC_GenericWalkerArmor]` | BLAST | 35% | 45%
- `ArmorTemplate_FSC_GenericWalkerArmor_GDIMirrorPlating.xml [FSC_GenericWalkerArmor_GDIMirrorPlating]` | BLAST | 35% | 45%
- `ArmorTemplate_GenericVehicleArmor_GDIMirrorPlating.xml [FSC_GenericVehicleArmor_GDIMirrorPlating]` | BLAST | 35% | 45%
- `ArmorTemplate_GenericVehicleArmor_GDIMirrorPlating_FL.xml [FSC_GenericVehicleArmor_GDIMirrorPlating_FL]` | BLAST | 35% | 45%
- `ArmorTemplate_FSC_GenericVehicleArmor_GDIMirrorPlating_GDIRhino.xml [FSC_GenericVehicleArmor_GDIMirrorPlating_GDIRhino]` | BLAST | 35% | 45%
- `ArmorTemplate_FSC_GenericVehicleArmor_GDIMirrorPlating_HeavyHoverTech.xml [FSC_GenericVehicleArmor_GDIMirrorPlating_HeavyHoverTech]` | BLAST | 40% | 45%
- `ArmorTemplate_GenericVehicleArmor_MediumHoverTech.xml [FSC_GenericVehicleArmor_MediumHoverTech]` | BLAST | 50% | 40%
- `ArmorTemplate_GenericVehicleArmor_MediumHoverTech_GDIMirrorPlating.xml [FSC_GenericVehicleArmor_MediumHoverTech_GDIMirrorPlating]` | BLAST | 50% | 40%
- `ArmorTemplate_FSC_GenericVehicleArmor_HeavyHoverTech.xml [FSC_GenericVehicleArmor_HeavyHoverTech]` | BLAST | 40% | 45%
- `ArmorTemplate_FSC_GenericLightVehicleArmor_HoverTech.xml [FSC_GenericLightVehicleArmor_HoverTech]` | BLAST | 65% | 55%
- `ArmorTemplate_GenericLightVehicleArmor_GDIMirrorPlating.xml [FSC_GenericLightVehicleArmor_GDIMirrorPlating]` | BLAST | 60% | 55%
- `ArmorTemplate_GenericVehicleArmor_NODBunkerTruckDozerBlades.xml [FSC_GenericVehicleArmor_NODBunkerTruckDozerBlades]` | BLAST | 35% | 25%
- `ArmorTemplate_GenericCrawlerArmor.xml [FSC_GenericCrawlerArmor]` | BLAST | 15% | 45%
- `ArmorTemplate_GenericCrawlerArmor.xml [FSC_GenericCrawlerArmor]` | GRENADE | 9.999999% | 25%
- `ArmorTemplate_GenericStructureArmor.xml [FSC_GenericStructureArmor]` | BLAST | 90% | 60%
- `ArmorTemplate_GenericAdvancedDefenseStructureArmor.xml [FSC_GenericAdvancedDefenseStructureArmor]` | ROCKET | 25% | 35%
- `ArmorTemplate_GenericAdvancedDefenseStructureArmor.xml [FSC_GenericAdvancedDefenseStructureArmor]` | GUN | 9.999999% | 25%
- `ArmorTemplate_GenericAdvancedDefenseStructureArmor.xml [FSC_GenericAdvancedDefenseStructureArmor]` | BLAST | 60% | 50%
- `ArmorTemplate_GenericAdvancedDefenseStructureAntiReflectorArmor.xml [FSC_GenericAdvancedDefenseStructureAntiReflectorArmor]` | CANNON | 25% | 50%
- `ArmorTemplate_GenericAdvancedDefenseStructureAntiReflectorArmor.xml [FSC_GenericAdvancedDefenseStructureAntiReflectorArmor]` | ROCKET | 15% | 35%
- `ArmorTemplate_GenericAdvancedDefenseStructureAntiReflectorArmor.xml [FSC_GenericAdvancedDefenseStructureAntiReflectorArmor]` | GUN | 9.999999% | 25%
- `ArmorTemplate_GenericAdvancedDefenseStructureAntiReflectorArmor.xml [FSC_GenericAdvancedDefenseStructureAntiReflectorArmor]` | BLAST | 60% | 50%
- `ArmorTemplate_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP.xml [FSC_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP]` | CANNON | 20% | 45%
- `ArmorTemplate_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP.xml [FSC_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP]` | ROCKET | 20% | 40%
- `ArmorTemplate_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP.xml [FSC_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP]` | GUN | 5% | 20%
- `ArmorTemplate_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP.xml [FSC_GenericAdvancedDefenseStructureAntiReflectorArmor_GDIArbalestArmorUP]` | BLAST | 25% | 40%
- `ArmorTemplate_GenericHeavyAircraftArmor.xml [FSC_GenericHeavyAircraftArmor]` | BLAST | 65% | 55%
- `ArmorTemplate_GenericAircraftArmor_GDIMirrorPlating.xml [FSC_GenericAircraftArmor_GDIMirrorPlating]` | BLAST | 100% | 65%
- `ArmorTemplate_GDIArcusArmor.xml [FSC_GDIArcusArmor]` | CANNON | 35% | 50%
- `ArmorTemplate_GDIArcusArmor.xml [FSC_GDIArcusArmor]` | ROCKET | 35% | 50%
- `ArmorTemplate_GDIArcusArmor.xml [FSC_GDIArcusArmor]` | GRENADE | 35% | 50%
- `ArmorTemplate_GDIArcusArmor.xml [FSC_GDIArcusArmor]` | GUN | 35% | 50%
- `ArmorTemplate_GDIArcusArmor.xml [FSC_GDIArcusArmor]` | BLAST | 35% | 40%
- `ArmorTemplate_GDIArcusMirrorPlatingArmor.xml [FSC_GDIArcusMirrorPlatingArmor]` | CANNON | 35% | 50%
- `ArmorTemplate_GDIArcusMirrorPlatingArmor.xml [FSC_GDIArcusMirrorPlatingArmor]` | ROCKET | 35% | 50%
- `ArmorTemplate_GDIArcusMirrorPlatingArmor.xml [FSC_GDIArcusMirrorPlatingArmor]` | GRENADE | 35% | 50%
- `ArmorTemplate_GDIArcusMirrorPlatingArmor.xml [FSC_GDIArcusMirrorPlatingArmor]` | GUN | 35% | 50%
- `ArmorTemplate_GDIArcusMirrorPlatingArmor.xml [FSC_GDIArcusMirrorPlatingArmor]` | BLAST | 35% | 40%
- `ArmorTemplate_GenericHeavyInfantryArmor_GDIZoneLancerDeployed.xml [FSC_GenericHeavyInfantryArmor_GDIZoneLancerDeployed]` | LASER | 65% | 10%
- `ArmorTemplate_GenericHeavyInfantryArmor_GDIZoneLancerDeployed.xml [FSC_GenericHeavyInfantryArmor_GDIZoneLancerDeployed]` | BLAST | 65% | 35%
- `ArmorTemplate_NODCyborgCommandoArmor.xml [FSC_NODCyborgCommandoArmor]` | BLAST | 50% | 40%
- `ArmorTemplate_NODHighConfessorArmor.xml [FSC_NODHighConfessorArmor]` | BLAST | 50% | 40%
- `ArmorTemplate_NODHighConfessorArmor_NODTiberiumInfusion.xml [FSC_NODHighConfessorArmor_NODTiberiumInfusion]` | BLAST | 50% | 40%
- `ArmorTemplate_GenericWalkerArmor_GDIMastodon.xml [new]` | CANNON | 79.99999% | 60%
- `ArmorTemplate_GenericWalkerArmor_GDIMastodon.xml [new]` | BLAST | 25% | 45%

## Scrin unit lines

- `GameObject_FSC_AlienShardWalker.xml` | ArmorSet (base) | FSC_GenericAlienVehicleArmor | GenericVehicleArmor (native; final LASER 100, BLAST 45)
- `GameObject_FSC_AlienShardWalker.xml` | ArmorSet SHIELDBODY_ENABLED | FSC_GenericAlienUnit_ShieldBody | unchanged name; rows now LASER 45, BLAST 15 (see armor log)
- `WeaponTemplate_FSC_AlienShardWalkerWeaponWarhead.xml` | AIRCRAFT DamageScalar | 200% | 125%
- `WeaponTemplate_FSC_AlienShardWalkerWeaponWarhead.xml` | DamageScalarDetails STRUCTURE VEHICLE (Rule ANY) | absent | 30% (native Scrin gun scalar)
- `WeaponTemplate_FSC_AlienShardWalkerWeaponWarhead_BlueShards.xml` | AIRCRAFT DamageScalar | 200% | 125%
- `WeaponTemplate_FSC_AlienShardWalkerWeaponWarhead_BlueShards.xml` | DamageScalarDetails STRUCTURE VEHICLE | absent | 30%
- `GameObject_FSC_AlienPhantasm.xml` | ArmorSet (base) | FSC_GenericAlienVehicleArmor | GenericVehicleArmor (LASER 100, BLAST 45); sweep stays LASER
- `GameObject_AlienDemeterTank.xml` | ArmorSet (base) | FSC_GenericAlienVehicleArmor | GenericVehicleArmor; shield state ShieldBody (LASER 45, BLAST 15); weapons unchanged
- `ArmorTemplate_AlienDominatorRavagerArmor.xml` | BLAST | 10% | 40% (proposed 50, minus 10; LASER 24 and the other rows unchanged)
- Native Scrin units pick up the new LASER and BLAST rows through the shared native armors (armor log above); the Annihilator Tripod, Gun Walker, Eradicator, Planetary Annihilator, Devastator Warship and Corrupter lines read "No modifications necessary" and were not touched.
- Weapons: no Scrin weapon was retyped (no Scrin flame weapon exists; the Corrupter, Contaminator, Irradiator, Spore Pod and Wraith weapons are corrosive tioxin spit, not flame).

## Armor-pass notes

- Retired armors (unreferenced after the other two agents repointed their units, verified by reference scan): FSC_GenericAlienVehicleArmor (kept harmless; its rows set equal to GenericVehicleArmor, LASER 100 BLAST 45), FSC_GenericDefenseStructureArmor, FSC_GenericHeavyAircraftArmor_GDIMirrorPlating_GDIHammerheadMKII, FSC_GenericHeavyInfantryArmor, FSC_GenericMediumInfantryArmor_NODTiberiumInfusion, FSC_GenericVehicleArmor_Superheavy and its Mammoth EP1 mirror variant, FSC_GenericWalkerArmor_NODCenturion, FSC_GenericWalkerArmor_Superheavy (still the template the new Mastodon armor was copied from), FSC_NODMontaukArmor: left untouched, kept as harmless unreferenced assets.
- New armor `FSC_GenericWalkerArmor_GDIMastodon`: copy of FSC_GenericWalkerArmor_Superheavy with CANNON 60 and BLAST 45 (final); other rows unchanged (LASER 80).
- Native armor overrides added for 31 templates. `GenericVehicleArmor_NoDA` and `_TiberiumInfused` named in the proposal do not exist in Firestorm 1.12; nothing to change.
- Extensions of the proposal's list, for consistency with their siblings: GenericLightInfantryArmor_TiberiumInfused (as GenericLightInfantryArmor), GenericHoverVehicleArmor (as the NoDA hover). Native armors with no proposed rows (NODObeliskArmor, TiberiumCrystalArmor, VeinholeMonsterArmor) are untouched.

## Deviations (for the owner)

1. **Rows ending under 30:** FSC_GenericAlienUnit_ShieldBody BLAST 15 (proposed 25, minus 10; Minor Forcefield state on the Shard Walker and Demeter only); FSC_GenericVehicleArmor_NODBunkerTruckDozerBlades BLAST 25 (35 minus 10: not in the proposal's rows, so the literal +10 pass was applied; the class value would be 45, say if you prefer it).
2. **FSC_GenericAircraftArmor_GDIMirrorPlating BLAST 65, not 90:** the proposal row said 100 (minus 10 = 90) while the unplated GenericAircraftArmor ends at 65. A mirror-plated aircraft must not take more BLAST than the bare one, so it follows its base (rule: variants consistent with the base). Change to 90 if you meant the proposal literally.
3. **Arbalest ArmorUP rows:** the proposal gives only LASER 25 and BLAST 50 (final 40). For CANNON, ROCKET and GUN it says "follows"; I applied the same absolute shifts as the base anti-reflector armor (CANNON +25 to 45, ROCKET +20 to 40, GUN +15 to 20).
4. **Montauk Ultimate Defence variant:** 80% of the epic rows (CANNON 24, ROCKET 17.6, GRENADE 5.6, GUN 3.2, LASER 24), BLAST 30 (reconciled 40, minus 10).
5. **FSC_GenericCrawlerArmor GRENADE 10 to 25** applies to the GDI crawlers as well (shared template; the Nod line proposed it, the GDI lines did not object).
6. **Phantasm sweep AntiMask (optional line):** not applied. The proposal labelled it "optional, your call"; it is a weapon-mask change, not a type or armor change. Say so if you want ANTI_AIRBORNE_VEHICLE removed.
7. **Scrin Ground Shaker sweep (AlienGroundShakerSweepWeapon, GRENADE 300):** NOT retyped. The approved line reads "No modifications necessary" and the sweep carries no sonic art or name; if you count it as a sonic weapon, it becomes BLAST (its damage against vehicles would rise from 25% to 45%).
8. Not launched the game; no deployment or tag yet (Part 2).
