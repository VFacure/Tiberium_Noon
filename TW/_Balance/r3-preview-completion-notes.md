# Round 3 preview completion notes

## The coordinator

None.

## The KW maintainer

### Resistance pairing table: imported units vs their native counterparts

Built `Tiberium_Noon/TW\_Balance\Armor_Pairings.xlsx` (copy: `C:\Users\Vinicius Facure\Desktop\Armor Pairings.xlsx`) with the new script
`_Balance\build_armor_pairings.py` (imports build_unit_stats.py read-only; `python -I build_armor_pairings.py`). Survey only; no mod file, no Unit_Stats.xlsx or build_unit_stats.py edit.
Sheets (Arial, frozen headers, autofilter): Pairings (74 pairs: GDI, Nod and 4 Scrin; per type imp %, nat %, diff for 13 damage types, Default/DamageScalar/side/rear,
HP, cost, squad size, armor structure verdict, `Same damage types listed?` plus the rows on one side only, pairing logic and confidence), Zone pair detail, Gaps, Legend.
Zone Enforcer (FSC_GenericHeavyInfantryArmor) vs Zone Trooper (GenericHeavyTrooperArmor_TiberiumInfused): NOT the same. LASER 90 and BLAST 90 rows exist on the Enforcer only (native takes 100 by Default);
ROCKET 15 vs 10, GUN 90 vs 100, SNIPER 85 vs 75; CANNON 5, GRENADE 75, TIBERIUM 0 equal; neither lists PIERCE (the Enforcer's PIERCE weapon hits both at 100). HP 425 vs 240 per model, squads of 2 vs 4.
Scrin: Unit_Stats missed them because build_unit_stats.py compares Side with "Alien" while the data says Side="ALIEN" (fix: side.upper()); Shard Walker, Phantasm, Dominator Ravager, Demeter Tank
are now in Pairings (all FSC_GenericAlienVehicleArmor / AlienDominatorRavagerArmor with BLAST and LASER rows the native Scrin vehicle armors lack). Unit_Stats.xlsx still lacks Scrin (not edited; not held).
Gaps: 5 crawlers, Bunker Truck, FSC_NODMantis, 4 supply-airlift aircraft, NODDecimatorSquad have no native counterpart; 6 Low-confidence pairings (Rhino, Wolf, Indra, Underminer, Trebuchet, Demeter); 18 variants collapsed.
Armor resolved for every paired unit (0 unresolved). Pairings are judgement calls (logic column states each); owner may want to veto some. No live test needed. Origin: the coordinator earlier work; nothing to close elsewhere.

## The TW maintainer

None.

## The reviewer

### Plain-language damage-type guide and Question 13 re-explanation

Wrote `C:\Users\Vinicius Facure\Desktop\Damage Types Explained.md` (copy: `Tiberium_Noon/TW\_Balance\damage-types-explained.md`).
Survey and explanation only; no mod files and no other Desktop file touched. Contents: Part 0 (three ideas: label, armor percent, unlisted = 100%),
Part 1 (all 15 damage types: what each stands for, who fires it with real damage numbers, who resists it, who is hurt most), Part 1b (BLAST versus GRENADE, CANNON,
ROCKET: native Juggernaut GRENADE 750 vs Juggernaut EP1 BLAST 1,000 against a Predator = 187 vs 1,000 damage today, 350 with the suggested 35% row; one worked
1,000-damage shot against tank, Nod Commando, Orca, Hammerhead EP1, Kodiak), Part 1c (table: every type against 12 native armors), Part 2 (Question 13 restated from scratch:
aircraft armor 100/65/35 with effective health, HE Ammo upgrade reach, what each changes, suggested order rows then aircraft armor then HE Ammo, kept apart as a suggestion; unknowns listed).
Evidence: `_Balance\Unit_Stats.xlsx` (Weapons, Armors, Units sheets), `matrix.md`, `BALANCE_REPORT_v2.md`, DECISIONS.md resistance table, native weapon XML in Firestorm Unpacked.
Findings worth the owner's eye: `GenericArmoredSoldierArmor` has Default 50%, so unlisted labels (LASER, BLAST) land at 50% on it today, not 100% as the decision table says;
Hammerhead EP1's Adaptive Armor worsens its armor 65 to 80 percent. Unknown and marked so: FORCE and HEALING behavior, Hurricane/Viper gun tick, Arcus and Mammoth EP1 laser damage.
Risk left: epic BLAST/LASER values shown are Resonance's (owner chose them); non-epic "suggested" rows are the decision table's proposals, not decisions. No live test needed.
