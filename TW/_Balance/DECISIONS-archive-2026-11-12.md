# Decisions — Tiberium Noon / the KW edition

## Owner decisions (2026-11-12, balance pass)

- **Restore the resistance rows** on the native armors for LASER, BLAST and PIERCE (balance report option A).
  The exact rows are to be proposed to the owner before they are applied.
- **Fix every actual port bug** listed in `_Balance/BALANCE_REPORT.md` section 1.5. These are not balance choices.
- **Nothing else is decided.** The 16 remaining questions are saved on the owner's Desktop in
  `Balance Decisions - Questions and Stats.md`; the owner answers them there. No agents are to be fired
  for implementation until the owner says so.
- The owner accepted the crawler AI work (see `BACKLOG.md` housekeeping).

## Resistance rows to restore: table for the owner to edit (2026-11-12)

**What this is.** Decision D1 says to restore LASER and BLAST resistance on the native armors. Every native armor
needs one number per damage type; an unlisted type is taken at 100%. This table lists each native armor with its
current resistances, what original Resonance used for the same or closest armor, and a **suggested** value in the
last two columns. **Edit the last two columns freely; they are proposals, not decisions.** Percent means damage
taken (35 = the target takes 35% of the damage, i.e. resists 65%).

**Where the suggestion comes from.**
- `epic` = epic rows set to 100 so native epics stay weak to LASER and BLAST (my recommendation; the Resonance value is in the column before). Change them if you prefer the Resonance value.
- `R` = copied from original Resonance `Armor.xml` where the same native armor exists there.
- `rule` = Resonance has no counterpart, so a rule fitted to Resonance's own pattern:
  - Vehicles and walkers: BLAST = GRENADE + 10, LASER = CANNON. (Resonance: GRENADE 25 gives BLAST 35; CANNON 100 gives LASER 100; Superheavy 15 gives 25 and LASER 80.)
  - Epic vehicles: BLAST = GRENADE, LASER = CANNON. (Resonance Redeemer 7 / 30; Mammoth MKIV 10 / 42.)
  - Aircraft: BLAST = CANNON, LASER = CANNON + 10, capped at 100. (Resonance heavy aircraft 65 gives 65 / 75.)
  - Infantry: 100 / 100, or 90 / 90 for heavy troopers. (Resonance generic and heavy infantry.)
  - Structures: BLAST 90, LASER 75. (Resonance `GenericStructureArmor`, same base rows as `GenericBuildingArmor`.)
- Resonance had **no PIERCE rows on any armor**, and FORCE and REFLECTED only on its anti-reflector and mirror-plating armors. See "PIERCE, FORCE, REFLECTED" below.

### Native armors: current resistances (percent damage taken)

CANNON / ROCKET / GRENADE / GUN / SNIPER and side / rear multipliers are the existing native values. BLAST and
LASER currently read **100 (unlisted)** on every one of these.

| Native armor | Used by | CANN | ROCK | GREN | GUN | SNIP | Side / rear | Resonance BLAST / LASER (closest armor) | **YOUR BLAST** | **YOUR LASER** |
|---|---|---|---|---|---|---|---|---|---|---|
| GenericAircraftArmor | Orca, Hammerhead, Venom, Banshee, FireHawk | 100 | 100 | 100 | 100 | 1 | 100/100 | 100 / 100 (same armor) | 100 R | 100 R |
| GDIAircraftCeramicArmor (upgrade) | GDI aircraft with the upgrade | 85 | 85 | 85 | 85 | 1 | 100/100 | 75 / 85 (Titanium, base 75) | 85 rule | 95 rule |
| EpicAircraftUnitArmor | Kodiak, Leviathan, Conqueror | 50 | 50 | 50 | 50 | 1 | 100/100 | 55 / 70 (Kodiak heavy armor, base 55 to 65) | 100 epic | 100 epic |
| GenericLightVehicleArmor | light vehicles | 100 | 75 | 50 | 50 | 1 | 110/150 | 65 / 100 (same armor) | 65 R | 100 R |
| GenericVehicleArmor | most tanks | 100 | 75 | 25 | 25 | 1 | 110/150 | 35 / 100 (same armor) | 35 R | 100 R |
| GenericHoverVehicleArmor | Falcon, hover vehicles | 150 | 100 | 50 | 25 | 1 | 110/150 | 65 / 110 (light hover) | 65 R | 110 R |
| GenericHarvesterArmor | harvesters | 90 | 90 | 25 | 25 | 1 | 100/100 | 25 / 90 (same armor) | 25 R | 90 R |
| GenericMCVArmor | MCV | 100 | 75 | 25 | 25 | 1 | 100/100 | none | 35 rule | 100 rule |
| GenericExpansionUnitArmor | expansion units | 100 | 100 | 75 | 75 | 1 | 100/100 | none | 85 rule | 100 rule |
| GDIEpicVehicleUnitArmor | Mammoth MK2 class | 40 | 30 | 10 | 5 | 1 | 110/150 | 10 / 42 (Mammoth MKIV) | 100 epic | 100 epic |
| NODEpicVehicleUnitArmor | Nod epic | 30 | 22 | 7 | 4 | 1 | 110/150 | 7 / 30 (Redeemer) | 100 epic | 100 epic |
| AlienEpicVehicleUnitArmor | Scrin epic | 33 | 25 | 12 | 8 | 1 | 110/150 | 9 / 26 (Eradicator Hexapod) | 100 epic | 100 epic |
| GenericBuildingArmor | most structures | 75 | 50 | 100 | 25 | 1 | 100/100 | 90 / 75 (GenericStructureArmor) | 90 R | 75 R |
| GenericMediumBuildingArmor | | 100 | 25 | 100 | 25 | 1 | 100/100 | none | 90 rule | 75 rule |
| NODObeliskArmor | Obelisk | 75 | 50 | 100 | 25 | 1 | 85/75 | 90 / 75 (GenericStructureArmor) | 90 R | 75 R |
| GenericInfantryArmor | rifle infantry | 15 | 20 | 75 | 100 | 100 | 100/100 | 100 / 100 (same armor) | 100 R | 100 R |
| GenericLightInfantryArmor | | 20 | 25 | 75 | 100 | 100 | 100/100 | 100 / 100 (GenericInfantryArmor) | 100 R | 100 R |
| GenericArmoredSoldierArmor | armored soldiers | 10 | 15 | 75 | 90 | 90 | Default 50% | 100 / 100 (Medium infantry) | 100 R | 100 R |
| GenericHeavyTrooperArmor | heavy troopers | 5 | 10 | 75 | 100 | 75 | 100/100 | 90 / 90 (Heavy infantry) | 90 R | 90 R |
| GDICommandoArmor | commando | 5 | 10 | 40 | 50 | 75 | 100/100 | 50 / 50 (same armor) | 50 R | 50 R |
| NODCyborgInfantryArmor | cyborgs | 60 | 80 | 200 | 200 | 200 | 100/100 | 100 / 90 (NODCyborgArmor) | 100 R | 90 R |
| NODHeavyCyborgArmor | heavy cyborgs | 60 | 80 | 150 | 150 | 150 | 100/100 | 85 / 85 (NODHeavyCyborgArmor) | 85 R | 85 R |
| AlienBuzzerArmor | Scrin walker | 20 | 25 | 75 | 100 | 50 | 100/100 | 90 / 90 (Alien infantry) | 90 R | 90 R |
| AlienHunterArmor | Scrin walker | 15 | 20 | 75 | 75 | 80 | 100/100 | 80 / 80 (Medium alien infantry) | 80 R | 80 R |
| AlienRavagerArmor | Scrin walker | 15 | 15 | 100 | 50 | 90 | 100/100 | none | 100 rule | 100 rule |

The remaining native templates (`*_NoDA`, `*_TiberiumInfused`, `TiberiumCrystalArmor`, `VeinholeMonsterArmor`,
`GenericVehicleArmor_DozerBlade`, `GenericHeavyTrooperArmor_TiberiumInfused`) repeat the rows above, so they take the
value of their parent family. Nothing else is needed from you for those.

### Imported (`FSC_`) armors today: what they already resist (for comparison)

These already carry BLAST and LASER rows. The mismatch with the table above is the asymmetry the audit found: imported
weapons hit native units at 100%, while native weapons meet imported armor with rows like these.

| Imported armor | CANN | ROCK | GREN | GUN | BLAST | LASER | Extra | Used by | Same-class native BLAST / LASER now |
|---|---|---|---|---|---|---|---|---|---|
| FSC_GenericVehicleArmor_Superheavy | 80 | 65 | 15 | 15 | 25 | 80 | | Mastodon, Mammoth EP1, walkers | 100 / 100 (GenericVehicleArmor) |
| FSC_GDIMammothMKIVArmor | 42 | 32 | 10 | 5 | 10 | 42 | | Mammoth EP1 | 100 / 100 (GDIEpicVehicleUnitArmor) |
| FSC_NODMontaukArmor | 28 | 20 | 5 | 5 | 7 | 30 | | Montauk | 100 / 100 (NODEpicVehicleUnitArmor) |
| FSC_NODRedeemerArmor | 30 | 22 | 7 | 4 | 7 | 30 | | Redeemer-class | 100 / 100 |
| FSC_GenericVehicleArmor_GDIMirrorPlating | 100 | 75 | 25 | 25 | 35 | 90 | REFLECTED 50 | mirror-plated vehicles | 100 / 100 |
| FSC_GenericHeavyAircraftArmor | 65 | 65 | 65 | 65 | 65 | 75 | | Hammerhead_EP1, Basilisk, Salamander | 100 / 100 (GenericAircraftArmor) |
| FSC_GDIArcusArmor | 35 | 35 | 35 | 35 | 35 | 50 | | Arcus | 100 / 100 (EpicAircraftUnitArmor is 50 for the other types) |
| FSC_GenericDefenseStructureArmor | 75 | 50 | 100 | 25 | 90 | 75 | | imported defenses | 100 / 100 (GenericBuildingArmor) |
| FSC_GenericAdvancedDefenseStructureArmor | 50 | 25 | 50 | 10 | 60 | 60 | | Arbalest, Arbiter, Avalanche | 100 / 100 |

**What the restored rows change, by unit** (from the audit): imported weapons stop hitting native units at a flat 100%,
so Mastodon BLAST shells, Arbiter and Avalanche shells, Flame Tank MK.II BLAST flames and imported lasers all lose damage
against native targets. Native-versus-native fights are unchanged (native weapons deal neither type). The Montauk, Arcus
and imported epic armors are **not** touched by these rows; they are separate decisions (questions 8 and 2 on the Desktop file).

### PIERCE, FORCE, REFLECTED (not covered by the table)

- **PIERCE** (4 imported weapons, Zone Enforcer): no armor in Firestorm **or in Resonance** lists it, so it is
  unresisted by design or by omission. Choose: leave it unresisted, add a PIERCE row to the native armors, or retype
  the weapon to GUN. Suggestion: retype to GUN, since the audit counts it as a port artifact. **Your choice:** ______
- **FORCE** (2 weapons) and **REFLECTED** (12 weapons): Resonance listed them only on its anti-reflector structure armors
  and mirror-plating armors. Suggestion: leave as is (imported armors only). **Your choice:** ______

### How the numbers get applied (so you know what you are deciding)

1. A value you write in the table becomes one BLAST row and one LASER row on that native armor template, in the addon's
   own overrides. Native armor files are not edited in place.
2. The same rows apply to every unit using that armor, imported or native. Native-versus-native fights are unchanged.
3. Imported armors already have their rows, so they do not change.
4. Armor on structures matters for the imported weapons only; native units deal no BLAST or LASER to structures.
