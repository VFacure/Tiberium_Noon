# R6 implementation log: Nod

One line per change: file | field | old | new.

- WeaponTemplate_NODBasiliskLaserWeaponA.xml | DamageNugget Damage / DamageType | 900 LASER | 1200 BLAST
- WeaponTemplate_NODBasiliskLaserWeaponB.xml | DamageNugget Damage / DamageType | 900 LASER | 1200 BLAST
- WeaponTemplate_NODBasiliskLaserWeaponA_MillenniumLasers.xml | DamageNugget Damage / DamageType | 1000 LASER | 1300 BLAST
- WeaponTemplate_NODBasiliskLaserWeaponB_MillenniumLasers.xml | DamageNugget Damage / DamageType | 1000 LASER | 1300 BLAST
- WeaponTemplate_NODTemplarLaserWeapon.xml | DamageNugget DamageType (x10, Damage 30) | LASER | GUN
- WeaponTemplate_NODTemplarLaserWeapon_MillenniumLasers.xml | DamageNugget DamageType (x10, Damage 40) | LASER | GUN
- WeaponTemplate_NODCrawlerBFlameWeaponWarhead.xml | DamageNugget DamageType (Damage 500) | FLAME | BLAST
- WeaponTemplate_NODCrawlerBFlameWeaponWarhead_FirestormIgnition.xml | DamageNugget DamageType (Damage 500) | FLAME | BLAST
- GameObject_NODBasilisk.xml | ActiveBody MaxHealth | 8000 | 7000
- GameObject_NODCobra.xml | ActiveBody MaxHealth | 3750 | 3400
- GameObject_NODHarpy.xml | ActiveBody MaxHealth | 2000 | 1800
- GameObject_NODSalamander.xml | ActiveBody MaxHealth | 7500 | 6500
- GameObject_NODSiren.xml | ActiveBody MaxHealth | 2600 | 2400
- GameObject_NODViper.xml | ActiveBody MaxHealth | 2200 | 2000
- GameObject_NODStealthTank_EP1.xml | GameObject BuildCost | 2000 | 2200
- GameObject_NODCenturion.xml | ArmorSet Armor | FSC_GenericWalkerArmor_NODCenturion | GenericVehicleArmor
- GameObject_NODEiffel.xml | ArmorSet Armor | FSC_GenericWalkerArmor_Superheavy | GenericVehicleArmor
- GameObject_FSC_NODPurifier.xml | ArmorSet Armor | FSC_GenericWalkerArmor | GenericVehicleArmor
- GameObject_NODMontauk.xml | ArmorSet Armor | FSC_NODMontaukArmor | NODEpicVehicleUnitArmor
- GameObject_NODTemplar.xml | ArmorSet Armor | FSC_GenericMediumInfantryArmor_NODTiberiumInfusion | GenericArmoredSoldierArmor_TiberiumInfused
- GameObject_NODTrebuchetBattery.xml | ArmorSet Armor | FSC_GenericDefenseStructureArmor | GenericBuildingArmor
- WeaponTemplate_NODFlameTankFlamer.xml (new override of native) | 4 nugget(s) DamageType + 75% VEHICLE scalar on each | GRENADE | BLAST
- WeaponTemplate_NODFlameTankFlamer2.xml (new override of native) | 4 nugget(s) DamageType + 75% VEHICLE scalar on each | GRENADE | BLAST
- WeaponTemplate_NODFlameTankPurifyingFlamer.xml (new override of native) | 4 nugget(s) DamageType + 75% VEHICLE scalar on each | GRENADE | BLAST
- WeaponTemplate_NODFlameTankPurifyingFlamer2.xml (new override of native) | 4 nugget(s) DamageType + 75% VEHICLE scalar on each | GRENADE | BLAST
- WeaponTemplate_NODAvatarFlamer.xml (new override of native) | 4 nugget(s) DamageType | GRENADE | BLAST
- WeaponTemplate_NODAvatarPurifyingFlamer.xml (new override of native) | 4 nugget(s) DamageType | GRENADE | BLAST
- WeaponTemplate_NODBlackHandFlamethrower.xml (new override of native) | 4 nugget(s) DamageType | GRENADE | BLAST
- WeaponTemplate_NODBlackHandPurifyingFlamethrower.xml (new override of native) | 4 nugget(s) DamageType | GRENADE | BLAST
- WeaponTemplate_NODCyborgCommandoFlamer.xml (new override of native) | 4 nugget(s) DamageType | GRENADE | BLAST
- WeaponTemplate_NODCyborgCommandoPurifyingFlamer.xml (new override of native) | 4 nugget(s) DamageType | GRENADE | BLAST
- WeaponTemplate_NODIncineratorTowerHeatRayWarhead.xml (new override of native) | 4 nugget(s) DamageType | GRENADE | BLAST
- WeaponTemplate_NODMobileArtilleryWarhead.xml (new override of native) | 1 nugget(s) DamageType | CANNON | BLAST
- WeaponTemplate_NODMobileFirestormIgnitionArtilleryWarhead.xml (new override of native) | 4 nugget(s) DamageType | CANNON | BLAST
- mod.xml | Include entries added for native weapon overrides |   | NODFlameTankFlamer; NODFlameTankFlamer2; NODFlameTankPurifyingFlamer; NODFlameTankPurifyingFlamer2; NODAvatarFlamer; NODAvatarPurifyingFlamer; NODBlackHandFlamethrower; NODBlackHandPurifyingFlamethrower; NODCyborgCommandoFlamer; NODCyborgCommandoPurifyingFlamer; NODIncineratorTowerHeatRayWarhead; NODMobileArtilleryWarhead; NODMobileFirestormIgnitionArtilleryWarhead
## Already as required (no edit)
- Flame Tank MK.II, Devil's Tongue (incl. Purifying Flame), Flame Column launcher (both nuggets, incl. Firestorm Ignition) and Viper Thermal Projector: damage nuggets already BLAST; the GRENADE retypes are cancelled, so nothing changes.
- Viper laser stays LASER. Nod has no sonic weapon (all sonic weapons are GDI), so item (1) touches nothing here.
- Lines reading "No modifications necessary" were not touched.
- Black Hand (item 3): the native flamethrower already carries a 50% scalar against `AIRCRAFT VEHICLE` on every nugget, so "50% against VEHICLE, keeping BLAST" is already satisfied. Only the type moved GRENADE to BLAST. No second scalar was added (it would stack to 25%).

## Armor pointers repointed (templates themselves are the reviewer's)
Units now point at these templates; the reviewer must give them the final rows (proposal row minus 10 on BLAST):
- Centurion, Eiffel, Purifier -> GenericVehicleArmor (BLAST 45). Stealth, Flame Tank MK.II, Devil's Tongue already use it.
- Montauk -> NODEpicVehicleUnitArmor (BLAST 40). Its Ultimate Defence ArmorSet (PLAYER_UPGRADE) still points at `FSC_NODMontaukArmor_SPUltimateDefence`, which needs LASER 24 and BLAST 22 (80% of the epic rows, minus the pass). **22 is under 30: reported as asked.**
- Templar -> GenericArmoredSoldierArmor_TiberiumInfused (keeps TIBERIUM 0; BLAST 50, LASER 15, CANNON 10, ROCKET 15).
- Trebuchet Battery -> GenericBuildingArmor (BLAST 65).
- Not repointed, rows only: Meta Unit (FSC_NODRedeemerArmor BLAST 7 to 40), Underminer (FSC_GenericVehicleArmor_NODUnderminer LASER 85, BLAST 45), the three Nod crawlers (FSC_GenericCrawlerArmor BLAST 45, GRENADE 25), Obelisk and Flame Column (FSC_GenericAdvancedDefenseStructureArmor ROCKET 35, GUN 25), Ignitor (AntiReflector variant CANNON 50, ROCKET 35, GUN 25).
- Now unused by Nod objects (do not delete while other factions use them): FSC_GenericWalkerArmor_NODCenturion, FSC_GenericWalkerArmor_Superheavy (still GDI Mastodon/Mammoth), FSC_GenericWalkerArmor (still GDI Colossus/Juggernaut EP1), FSC_NODMontaukArmor, FSC_GenericDefenseStructureArmor, FSC_GenericMediumInfantryArmor_NODTiberiumInfusion.
- Rows ending under 30 after the pass (Nod lane): Montauk Ultimate Defence BLAST 22 only.

## Deviations and interpretations (for the owner)
1. **Native weapons are overridden from the recovered 1.12 XML.** The native Nod weapons are not in the addon source, so I added 13 `WeaponTemplate_*.xml` files generated from `inputs/firestorm-112-source.pkl` and included them in `mod.xml`. `materialize_112.py` replaces a native non-GameObject asset wholesale with the compiled output (only the Titan weapons get a byte patch), so the reviewer's build checks should confirm nothing else in these templates changed. Files: NODFlameTankFlamer, Flamer2, PurifyingFlamer, PurifyingFlamer2; NODAvatarFlamer, NODAvatarPurifyingFlamer; NODBlackHandFlamethrower, NODBlackHandPurifyingFlamethrower; NODCyborgCommandoFlamer, NODCyborgCommandoPurifyingFlamer; NODIncineratorTowerHeatRayWarhead; NODMobileArtilleryWarhead; NODMobileFirestormIgnitionArtilleryWarhead.
2. **Specter:** the weapon that carries the damage is the warhead, so the retype is on the two warhead templates. In the Firestorm Ignition warhead all four CANNON nuggets become BLAST (the 1,200 one and the three 100-damage ignition ones). Damage 1,200 unchanged.
3. **Garrison-clearing nuggets left alone.** Every flame weapon also has a `DamageContainedNugget` (the garrison burn-out, GRENADE) and the Flame Tank death weapons are FLAME. I retyped only the field `DamageNugget`s. The imported Purifying Flame and Flame Tank MK.II garrison nuggets also stay GRENADE. Tell me if you want those BLAST too (it would weaken garrison clearing against the new infantry BLAST rows).
4. **Native Flame Tank 75% vehicle scalar** is a new `DamageScalarDetails` (Include VEHICLE) on every damage nugget of all four flamers (Mk I and Purifying, both slots). The nuggets already carry a 50% `AIRCRAFT VEHICLE` scalar. If the engine multiplies matching scalars, the vehicle total is 37.5%, not the 75% the proposal's 346 to 260 figure assumes. **Needs a live damage test.** If it should be exactly 75% overall, the existing 50% entry needs rewriting instead.
5. **Offensive Crawler flame** FLAME to BLAST is my interpretation of "all flame is BLAST" (both variants).
6. **Cyborg Commando (native) and Incinerator Tower flamers** are included as "every other native flame weapon". The Redeemer sweep is CANNON, not flame, so it is untouched.
7. **Basilisk damage 1,200 / 1,300 kept as the proposal wrote it.** The addendum says to re-check raised figures after the BLAST pass; against GenericVehicleArmor BLAST 45 it is 540/585 per shell, which I did not change without an instruction.
8. **Montauk Ultimate Defence** is the one place where a variant armor can fall under 30 (see above).
9. Nothing was built, deployed or launched. Live tests still needed: Specter and Basilisk as BLAST, flame scalars, Templar GUN, armor swaps.
