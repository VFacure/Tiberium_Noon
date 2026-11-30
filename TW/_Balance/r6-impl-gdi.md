# R6 implementation log: GDI

Source only (`_Build\source`). Nothing was compiled, packaged, deployed or launched; the reviewer builds. All edited XML files were parse-checked.
Paths below are relative to `_Build\source\assets` unless stated. Format: file | field | old | new.

## Approved changes implemented

### Sonic weapons GRENADE to BLAST (addendum 1)
Native weapons had no XML override, so each recovered native definition (`inputs\firestorm-112-source.pkl`) was added as an override file (default namespace, as the Titan weapon overrides are) with only DamageType changed, and an Include added to `mod.xml` before the Titan rail cannon include. Damage figures, scalars, ranges and filters are unchanged.

| File | Field | Old | New |
|---|---|---|---|
| WeaponTemplate_GDIDisruptorBeamProjectileWeapon.xml (new override) | DamageNugget DamageType | GRENADE | BLAST |
| WeaponTemplate_GDIDisruptorBeamProjectileWeapon_Veteran.xml (new) | DamageType | GRENADE | BLAST |
| WeaponTemplate_GDIDisruptorSonicCannonWarhead.xml (new) | DamageType, both nuggets (60, 30) | GRENADE | BLAST |
| WeaponTemplate_GDIDisruptorSonicCannonWarhead_Veteran.xml (new) | DamageType, both nuggets | GRENADE | BLAST |
| WeaponTemplate_GDIGrenadeSoldierSonicGrenadeWarhead.xml (new) | DamageType, both nuggets (320, 160) | GRENADE | BLAST |
| WeaponTemplate_GDIGrenadeSoldierSonicGrenadeWarhead_Veteran.xml (new) | DamageType, both nuggets | GRENADE | BLAST |
| WeaponTemplate_GDIZoneShattererSweepWeapon.xml (new) | DamageType (1000; the native Sonic Tank's sweep, also the Zone Shatterer's base sweep) | GRENADE | BLAST |
| WeaponTemplate_GDIZoneRaiderSweepWeapon.xml (new) | DamageType (200; Zone Raider sonic sweep) | GRENADE | BLAST |
| mod.xml | 10 Include lines added for the files above | - | added |

### Native Juggernaut to BLAST (addendum 2, no damage trim)
| File | Field | Old | New |
|---|---|---|---|
| WeaponTemplate_GDIJuggernaughtArtilleryWarhead.xml (new override) | DamageType (750) | GRENADE | BLAST |
| WeaponTemplate_GDIJuggernaughtUpgradedArtilleryWarhead.xml (new override; the upgraded cannon's warhead) | DamageType (750) | GRENADE | BLAST |

### Weapon damage
| File | Field | Old | New |
|---|---|---|---|
| WeaponTemplate_GDISheppardTankCannonWarhead.xml | CANNON Damage | 450 | 500 |
| WeaponTemplate_GDISheppardTankRailgun.xml | CANNON Damage | 600 | 660 |
| WeaponTemplate_GDISheppardTankRailgun_InductorAmplifiers.xml | CANNON Damage (REFLECTED 120 untouched) | 600 | 660 |
| WeaponTemplate_FSC_GDIRhinoArtilleryCannonWarhead.xml | BLAST Damage | 2400 | 3600 |
| WeaponTemplate_FSC_GDIRhinoArtilleryCannonWarhead_SeismicMunition.xml | BLAST Damage | 2400 | 3600 |

The Rhino is already BLAST, so "re-check after the sonic change" needs no further edit. Splash radius and range untouched.

### Hit points
| File | Field | Old | New |
|---|---|---|---|
| GameObject_GDIHurricane.xml | ActiveBody MaxHealth | 2800 | 2500 |
| GameObject_GDIOrca_EP1.xml | ActiveBody MaxHealth | 2400 | 2200 |
| GameObject_GDIMastodon.xml | ActiveBody MaxHealth | 15000 | 11250 |

### Armor references (rows are the reviewer's)
| File | Field | Old | New |
|---|---|---|---|
| GameObject_GDIBulldog.xml | ArmorSet base | GenericLightVehicleArmor | FSC_GenericLightVehicleArmor_HoverTech (mirror-plating set already FSC_GenericLightVehicleArmor_GDIMirrorPlating, unchanged) |
| GameObject_GDIHammerhead_EP1.xml | ArmorSet base | FSC_GenericHeavyAircraftArmor | GenericAircraftArmor |
| GameObject_GDIHammerhead_EP1.xml | ArmorSet PLAYER_UPGRADE | FSC_GenericHeavyAircraftArmor_GDIMirrorPlating_GDIHammerheadMKII | FSC_GenericAircraftArmor_GDIMirrorPlating |
| GameObject_GDIMammothTank_EP1.xml | ArmorSet base | FSC_GenericVehicleArmor_Superheavy | GenericVehicleArmor |
| GameObject_GDIMammothTank_EP1.xml | ArmorSet PLAYER_UPGRADE | FSC_GenericVehicleArmor_Superheavy_GDIMirrorPlating_GDIMammothTank_EP1 | FSC_GenericVehicleArmor_GDIMirrorPlating |
| GameObject_GDIMastodon.xml | ArmorSet base and PLAYER_UPGRADE (both) | FSC_GenericWalkerArmor_Superheavy | FSC_GenericWalkerArmor_GDIMastodon (**new template, the reviewer must create it**, see Dependencies) |
| GameObject_GDIZoneEnforcer.xml | ArmorSet base | FSC_GenericHeavyInfantryArmor | GenericHeavyTrooperArmor |
| GameObject_GDIZoneLancer.xml | ArmorSet base | FSC_GenericHeavyInfantryArmor | GenericHeavyTrooperArmor (Deployed PLAYER_UPGRADE set keeps FSC_GenericHeavyInfantryArmor_GDIZoneLancerDeployed, whose rows the reviewer edits) |

### Arbalest aura
| File | Field | Old | New |
|---|---|---|---|
| AttributeModifier_AttributeModifier_GDIArbalestArmorUpAura.xml | Modifier ARMOR | 50% | 75% |

## Lines that need only armor-template rows, nothing in GDI unit files
Arbalest, Arbiter, Avalanche, Arcus (base and mirror plating, rows only; objects already point at FSC_GDIArcusArmor and FSC_GDIArcusMirrorPlatingArmor), Colossus, Defensive, Offensive and Support Crawlers, Juggernaut EP1, Mammoth MKIV, Thunderhead. "No modifications necessary" lines were not touched.

## Dependencies for the reviewer
1. `FSC_GenericWalkerArmor_GDIMastodon` does not exist yet. `GameObject_GDIMastodon.xml` references it twice; the build fails until the template file exists and is included in `mod.xml`. Rows per the proposal: copy of Superheavy walker with CANNON 80 to 60, BLAST per the final pass (55 minus 10 = 45).
2. These GDI-side armor templates lose their last GDI user and can be retired or left unreferenced at his discretion: FSC_GenericVehicleArmor_Superheavy_GDIMirrorPlating_GDIMammothTank_EP1, FSC_GenericHeavyAircraftArmor_GDIMirrorPlating_GDIHammerheadMKII, FSC_GenericHeavyInfantryArmor. `GenericHeavyTrooperArmor`, `GenericAircraftArmor`, `GenericVehicleArmor` are native templates that must carry the new rows.
3. Weapon files new this round are override Includes in `mod.xml`; no ArmorTemplate file was touched.

## Upgrade checks (read from data)
- Mirror plating (PLAYER_UPGRADE armor sets): Bulldog, Hammerhead EP1, Mammoth EP1 and Mastodon each keep a variant that is repointed in step with its base (Mastodon base and upgrade set both use the new class, so the upgrade still means "same armor").
- Sheppard Railgun and its Inductor Amplifiers variant both carry 660; Rhino base and SeismicMunition warheads both carry 3600.
- Weapon upgrades that swap weapons (Sonic Weaponry, Harmonic Resonators, Veteran variants) point at the changed warheads; the Veteran Disruptor and Grenadier warheads were converted with their base.

## Deviations and interpretations (for the owner)
1. **Sonic CANNON weapons left as CANNON.** The sonic cannon variants on the native Predator, Mammoth Tank, Colossus, Titan, MARV, Zone Defender, Ripple Rocket Battery and Missile Battery, and the imported Juggernaut EP1 SuperHeavy launcher, are CANNON in the data, not GRENADE, so "GRENADE to BLAST" does not apply to them. If the owner wants them BLAST too, it is a one-field edit per warhead.
2. **Not converted, judged not sonic:** the Grenadier's ordinary GDIGrenadeSoldierGrenadeWarhead, the imported Zone Enforcer grenade launcher (GRENADE), and GDISpaceCommandShockwaveWeapon (GRENADE 400, the Space Command orbital strike object, not a sonic unit weapon). The Space Command one is a judgment call; say if it should follow.
3. **Zone Raider sweep (GRENADE 200) and the Grenadier sonic grenade (GRENADE 320/160)** were converted as sonic weapons; neither is named in the proposal text.
4. **Nothing in GDI is flame**, so addendum items 2 and 3 (flame to BLAST, vehicle scalars) fall to the Nod lane. The Offensive Crawler FLAME weapon is the Nod crawler's, not GDI's.
5. **BLAST resistance +10 pass:** armor rows are the reviewer's; no unit line in the GDI lane quotes a BLAST figure that needed recomputing. Rhino Deployed 3,600 and Sheppard figures are kept as written; with BLAST resistance 10 points better the Rhino's effective damage on vehicles falls slightly, which the owner may want to re-check live.
6. Native weapon overrides recompile the recovered native XML rather than patching binary bytes (the Titan used byte patches). This follows the pattern of the other native weapon overrides in the source; if the build's native-binary check objects, say so and I will switch to byte patching.

## Live tests the owner still needs
Sonic Tank, Zone Shatterer, Disruptor and Grenadier now deal BLAST (check against armored targets); native Juggernaut BLAST on tanks (about 296 per second); Mastodon on the new armor class; Hammerhead EP1 and Mammoth EP1 on native armor with and without mirror plating; Zone Enforcer and Lancer on the heavy trooper class; Arbalest aura at 75%.
