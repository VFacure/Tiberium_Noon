# Tiberium immunity audit and fix (the earlier amendment)

2026-11-16. Built in TW `compile-112-059` and KW `compile-ai-066`. Nothing was played.

## Method

For every `GameObject` of the deployed TW stream (058) the armor templates it references were read from the compiled references, and the TIBERIUM row of each template was read from the source (`ArmorTemplate_*.xml`) or, for stock templates, from the original Resonance `Armor.xml` (`Tiberium Resonance Unpacked\Unpack\KWBuild\source\data\GlobalData\Armor.xml`). A template is IMMUNE when it has `TIBERIUM 0%`. Object-to-armor links come from the compiled stream, so native stock objects are covered too. Descriptions were read from `_Balance\descriptions\overrides\*.json`.

## What the data says

| Unit | Armor template(s) | Tiberium | Verdict |
|---|---|---|---|
| Zone Trooper, Zone Raider, **Zone Defender** (soldier `GDIZoneDefender`) | `GenericHeavyTrooperArmor_TiberiumInfused` | immune | already immune; the description already says so |
| **Zone Enforcer** (`FSC_GDIZoneEnforcer`) | `GenericHeavyTrooperArmor` (plain) | **vulnerable** | regression of the 2026 tactical overhaul (it used `FSC_GenericHeavyInfantryArmor`, TIBERIUM 0%): **fixed** |
| **Zone Lancer** (`FSC_GDIZoneLancer`) | plain `GenericHeavyTrooperArmor`; the Deployed set `FSC_GenericHeavyInfantryArmor_GDIZoneLancerDeployed` has TIBERIUM 0% | **vulnerable undeployed** | same regression: **fixed** (the Deployed template keeps its 0%) |
| Cyborg (`NODCyborgInfantry`, `NODPummeler`), Cyborg Commando (`NODCyborgCommando`, `FSC_NODCyborgCommando_EP1`), Cyborg Decimator, Cyborg Obliterator, Reaper (`NODReaper`), Enlightened (`FSC_NODEnlightened`) | `NODCyborgInfantryArmor`, `NODHeavyCyborgArmor`, `FSC_NODCyborgCommandoArmor` | immune | already immune by default (owner's rule satisfied) |
| Templar (`FSC_NODTemplar`) | `GenericArmoredSoldierArmor_TiberiumInfused` | immune | already immune |
| Tiberium Trooper | `..._TiberiumInfused` | immune | already immune |
| GDI Commando, Falcon Commando | `GDICommandoArmor` (TIBERIUM 0% in the addon source) | immune | unchanged |
| GDI Rifleman, Missile Soldier, Sniper, Medic, Engineer, Grenadier, Jetpack Trooper | plain armor, plus a `_TiberiumInfused` set | vulnerable until the upgrade | **correct as is** (Composite Armor grants the infused set; untouched) |
| Militant Rifle, Militant Rocket, Fanatic, Saboteur, Shadow, Black Hand, Confessor, Black Templar, Nod Commando, High Confessor | plain armor, plus a `_TiberiumInfused` / `_NODTiberiumInfusion` set | vulnerable until Tiberium Infusion | **correct as is** (owner's rule: they need the Secret Shrine upgrade; untouched) |
| Scrin (Buzzers, Hunter, Ravager, Assimilator, Shock Trooper, Cultist, Mastermind, Hive Stalker, Ground Shaker, Razor Drones), mutants (Fiend, Marauder, Salvager, Skirmisher, Viceroid) | `..._TiberiumInfused`, `Alien*Armor` | immune | unchanged; their descriptions do not use the line except the mutants (not changed) |

The Zone Defender, as the owner described it, was not missing the immunity in the data: its soldier object uses the same armor as the Zone Trooper. If it takes Tiberium damage in game, that is not the armor template and would need a live check; the description of the Zone Defender already lists the immunity.

## What changed

* `FSC_GDIZoneEnforcer` and `FSC_GDIZoneLancer` (TW `_Build\source\assets`, KW `_Build\source\assets` and the `kw-converted\render_*` copies): the unconditional `ArmorSet` now uses `GenericHeavyTrooperArmor_TiberiumInfused`. That template is the plain one plus `TIBERIUM 0%`; no other row, no BLAST or LASER value and no +10 pass value changed. The plain `GenericHeavyTrooperArmor` template still exists for the stock users that need it (Nod Commando) and is not edited, so no other unit changed. No dedicated template was needed.
* Descriptions (`overrides\gdi.json`, `overrides\nod.json`, merged into both ports' string sources with `merge_overrides.py`): "Immune to Tiberium Radiation" now appears under Abilities for the Zone Enforcer and Zone Lancer, and for the units that were already immune but whose imported-unit text did not say so: Templar, Enlightened, Cyborg Commando (the imported EP1 one) and the Reaper squad. 8 labels changed in all; `gen_descriptions.py` and `verify_merged.py`: 0 non-compliant, 0 labels outside Type:/Desc: changed.

## Left alone, and why

* Units whose immunity comes from an upgrade (list above): owner's rule.
* Native KW-only subfaction units (Steel Talons, ZOCOM, Black Hand specials, Marked of Kane, Reaper-17, Traveler-59): no XML and no armor data in either project; **could not be verified**.
* Elite and Heroic forms: they change veterancy, not the armor set, so the armor change covers them. Mirror-plating and armor upgrades apply to vehicles, not to these infantry.

## Not verified

Everything in game: that the Enforcer and the Lancer take no Tiberium damage in a field, and that the tooltips fit.
