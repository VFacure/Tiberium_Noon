# Round 6 completion notes (implementation)

## The coordinator

None.

## The KW maintainer

None.

## The TW maintainer

### Implement the approved Nod changes

Done in `Tiberium_Noon/TW\_Build\source` (source only; nothing built, deployed or launched). Full before/after log: `_Balance\r6-impl-nod.md`.
- Imported: Basilisk A/B lasers (+Millennium) LASER to BLAST, damage 900/1,000 to 1,200/1,300, HP 8,000 to 7,000; Templar lasers LASER to GUN (10 nuggets x 2 files); Offensive Crawler flame FLAME to BLAST; HP trims Cobra 3,400, Harpy 1,800, Salamander 6,500, Siren 2,400, Viper 2,000; Stealth Tank MK.II price 2,200; armor pointers Centurion/Eiffel/Purifier to GenericVehicleArmor, Montauk to NODEpicVehicleUnitArmor, Templar to GenericArmoredSoldierArmor_TiberiumInfused, Trebuchet to GenericBuildingArmor.
- Native, via 13 new `WeaponTemplate_*.xml` overrides generated from the recovered 1.12 XML and included in `mod.xml`: all native Nod flame field nuggets GRENADE to BLAST (Flame Tank Mk I x4, Avatar x2, Black Hand x2, Cyborg Commando x2, Incinerator Tower); Flame Tank four flamers gain a 75% VEHICLE scalar; Specter warheads (plain and Firestorm Ignition) CANNON to BLAST.
- Not changed on purpose: garrison `DamageContainedNugget`s stay GRENADE; Black Hand already had a 50% AIRCRAFT VEHICLE scalar, none added; Nod has no sonic weapons.
- Verified: all edited XML and `mod.xml` parse. Not verified: compile, and that the native weapon overrides compile byte-faithfully (`materialize_112.py` replaces natives wholesale).
- Risks for the reviewer/owner: armor templates still need the final rows (Montauk Ultimate Defence BLAST 22 is under 30); possible scalar stacking on the Flame Tank (37.5% vs 75%); live tests needed for Specter/Basilisk BLAST, flame scalars, Templar GUN.

## The reviewer

### Approved Scrin changes, ALL armor templates, then build, validate and deploy

Project `Tiberium_Noon` (not a git repository: no commit possible; flagged in its DECISIONS.md). Logs: `_Balance
6-impl-scrin-armors.md`, `_Balance
6-deploy-report.md`.
- Part 1: 31 native ArmorTemplate overrides plus 31 imported armor edits plus the new `FSC_GenericWalkerArmor_GDIMastodon` (script `toolsuthor_balance_r6_armors.py`, 122 row changes), LASER rows as proposed, every BLAST row proposal minus 10. Scrin: Shard Walker, Phantasm and Demeter moved to GenericVehicleArmor, Shard Walker AIRCRAFT 200% to 125% plus 30% STRUCTURE VEHICLE (both ammo warheads), shield-body LASER 45 / BLAST 15, Dominator Ravager BLAST 40.
- Part 2: compile-112-053 compiled (exit 0). The saved materializer rejects the AI-era source, so the build is an incremental merge into the deployed 052 stream (`tools\merge_balance_r6_053.py`: 119 assets replaced or added, 26,179 untouched byte-identical), packaged by `tools\package_balance_r6_053.py`. Fixed a stale `Projects` path in `tools\inventory.py`. New check `toolserify_balance_r6_053.py` passed 9 of 9 (only intended assets differ, no range changed, all armor references resolve, only the mod stream differs from 052 in the archive, 43 maps identical). Older verify_uplinks / verify_balance_054 fail on stale baselines that also fail on 052.
- Deployed to Documents (addon BIG only changed): addon SHA-256 3e0d65bb642260063c37aa166ee13ae72bd9d76dbe957b0c76d2a4028c136abe, all three files hash-equal to the project; backup of the 052 files as hard links in `_Balance\deploy-backup-2026-11-12` (disk was nearly full). Game not launched.
- Risks and owner decisions: see Deviations in `r6-deploy-report.md` (shield-body BLAST 15 and Bunker Truck 25 under 30; mirror aircraft armor 65 vs 90; Phantasm mask and Ground Shaker not applied; Flame Tank 75% vs 37.5% scalar stacking; dormant unit files not in the build). A boot test is the first live check.
