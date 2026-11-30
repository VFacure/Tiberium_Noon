# Spell parity and the six restored spells (KW 0.1.11 and TW 0.1.11)

Source of the task: `SPELLS_REVIEW.md`. Builds: KW `compile-noon-013` (`KW/tools/author_c45.py`), TW `compile-112-074`
(`TW/_Build/tools/author_c45_074.py`, `build_c45_074.py`, proof `verify_c45_074.py`). Parity proof:
`_shared/tools/validate_spell_parity.py` (report `_shared/docs/spell_parity_report.json`, explained differences
`_shared/docs/spell_parity_exceptions.json`). **OWNER TEST** (no live testing by workers).

## 1. The six restores, both games

| Spell | What was missing | What was done (TW and KW, the same) |
|---|---|---|
| Seed Tiberium (Nod) | the button on the Tiberium Liquidation Facility (module still on the structure) | `Command_TiberiumFacilitySeedTiberium` on `NODTiberiumLiquidationFacilityCommandSet` |
| Tiberium Vein Detonation (Nod) | same | `Command_ChemicalPlantTibVeinDetonation` on the same set |
| Ichor Seed (Scrin) | the button on the Reactor (module still on the structure) | `Command_AlienSeedTiberium` on `AlienReactorCommandSet` |
| Cloaking Field (Nod) | the button on the Tech Assembly Plant (module still there) | `Command_CloakingField` on `NODTechAssemblyPlantCommandSet`. **Call:** the order says "the Scrin Cloaking Field"; the only Cloaking Field is Nod's, so that is the one restored |
| Signature Generator (Nod Venom) | the Venom modules and the button, and the research | the two stock Venom modules back on `NODVenom` (TW: from the stock 1.9 decompile; KW: copied from KW's own `BlackHandVenom`, so the attributes are KW-valid), `Command_NODSignatureGenerator` on `NODVenomCommandSet`, `Command_UpgradeNODSignatureGenerator` (the research the tech text names) on `NODTechAssemblyPlantCommandSet` |
| Reconstruction Drones (Scrin) | the host: the Gateway lost its module | the stock `OCLSpecialPower` module back on `AlienGateway` (template, command, OCL and spell book entry were still there) |

Not restored, by the order: Rift, Avatar Commandeer, any GDI power, any subfaction-only power.

**What the data shows, and what stays unverified.** The review called four of these "REMOVED (campaign spellbook only)". The data
says more: the Firestorm-style hidden `NODPowerStore` / `AlienPowerStore` objects already host `SpecialPowerSeedTiberium`,
`SpecialPowerTibVeinDetonation`, `SpecialPower_CloakingField`, `SpecialPower_AlienSeedTiberium` and `SpecialPowerAlienRepairDrones`
with `AvailableAtStart="True"`, and the spell book lists all of them, in BOTH games, identically. So offline it is not provable that
the sidebar ever lacked them; what was provably missing is the stock structure buttons (the stock 1.9 command sets carry
`SeedTiberium` and `CloakingField` buttons; Firestorm dropped them) and, for Reconstruction Drones and the Signature Generator, the
structure/unit modules. The restore puts every stock host and button back, which can only add paths to the same power. **Live test:**
does the sidebar show Seed Tiberium, Tiberium Vein Detonation, Ichor Seed, Cloaking Field and Reconstruction Drones, and do the
structure buttons fire them. If a power was already on the sidebar, the new button is a second way to fire the same power.

## 2. Spell parity

`validate_spell_parity.py` builds the layered asset graph of each game (stock layers, then the Noon stream) and compares:

- **Sidebar powers** (the player spell book): TW 75, KW 75, the same set.
- **Hosted powers** (every special power referenced by an object a player can build in the Noon roster, plus the hidden power stores): TW 210, KW 210, the same set. Subfaction objects (stock KW content outside the Noon roster in both games), the KW AI machinery (`FR_AI*`, `MetaGame*`), the campaign spell books, the WorldBuilder list `AllUnitsConstruct_CommandSet`, and the Global Conquest Meta Hive (the only place the stock Customizable Mechapede and its four module powers are built) are left out in both.
- **Ability buttons** (commands that fire a power, on the Noon roster's command sets): TW 170, KW 172. Two KW-only commands remain, both explained:
  - `Command_BattleshipBombard`: **CLOSED in earlier work (TW 0.1.12, `compile-112-075`).** The note written in earlier work was wrong: no unit needed porting. The Conqueror Battleship (`AlienConquerorBattleship`, weapons, art, audio) is already in TW and its own set, `AlienBattleshipCommandSet`, is identical in both games (it has no Bombard in either). The command lives on `GDIBattleshipCommandSet` and fires `SpecialPower_BattleshipSpotTargetBombard`, a power TW already has (and already lists in its player spell book); TW's copy of that set carried only the intro variant. An earlier change adds `Command_BattleshipBombard` (SPECIAL_POWER, same options as TW's `Command_SpotTargetBombard`) and its button (the same targeted-power button as `Command_SpotTargetBombard`) to TW and puts it on `GDIBattleshipCommandSet` after the stance button (additive, nothing removed). Tool: `TW/_Build/tools/author_c48_075.py`. **Live test:** the Bombard button appears on a unit using `GDIBattleshipCommandSet` (no unit of the Noon roster uses it in either game, so on both sides it shows only where that set is used).
  - `Command_AlienBlinkMastermindAOEMindControl`: on the Blink Mastermind, a Traveler-59 stock unit no side can build in the Noon roster. Not a player spell in either edition (item 3).
- **TW-only spells: none.** TW's powers are a strict subset of KW's, so parity work only ran one way (TW gets what KW had, and both get the six restores).

Direction of every change: all six restores went into both games; nothing was removed anywhere. The validator PASSES (exit 0) with the two
explained differences, and FAILS on any other spell present in one game only. `--strict` also fails while any open gap remains (none since earlier work; the Blink Mastermind line is explained as not a gap).

## Files
KW: `tools/author_c45.py`, `reports/c45-authoring.json`, `c45-approved-fields.json`, `command-queue-overrides-c45.json`; four command sets,
`NODVenom`, `AlienGateway`. TW: `_Build/tools/author_c45_074.py`, `build_c45_074.py`, `verify_c45_074.py` (`_Build/reports/author-c45-074.*`,
`build-c45-074.json`, `verify-c45-074.json`); three edited and three overridden source assets; `inputs/INPUTS.json`, `verify_merge.py` and
`verify_gameplay.py` updated for the new build (verify_gameplay had also never been given an earlier change's two airfield commands).
