# Duplicate Nod Power Plant in the Construction Yard (2026-11-17)

> **Superseded by earlier work (`DISPATCH_BUTTON_HIDE.md`).** The owner's test showed the last slot is visible in both the GDI and the Nod yard, so moving the command there hid nothing. An earlier change removes it from the human yards and gives it to AI yards only.

Owner's report: the MCV / Construction Yard shows a duplicate Nod Power Plant in the F4 slot; GDI's was fixed earlier. The extra power plant exists for the AI, so it only has to be hidden from the human player. Builds: TW `compile-112-062` (release `v1.12-r10`), KW `compile-ai-070` (release `v1.2.1`). Nothing was played; the live checks below are the owner's.

## Cause (from the data)

The duplicate is `Command_FR_OpeningCrawlerNOD`, the AI-only crawler-dispatch command. It builds `FR_OpeningCrawlerDispatchNOD`, a clone of the power plant (same name, icon, model), which the AI's opening plans order at 0 s (`SkirmishOpeningMove`, `Build=FR_OpeningCrawlerDispatchNOD`). The command has no button art of its own, so the yard draws it with the power plant portrait. It is not a second stock command: the Nod yard has exactly one `Command_NOD_BuildPowerPlant`.

It was last in `NODConstructionYardCommandSet` (and the PVE twin) until the Drop Zone removal (earlier work, build 056, `_Balance/14-dropzone-removal.md`). That change moved the dispatch command into the vacated slot 4, which is in the visible button grid (the orchestrator's decision of 2026-11-13, `DECISIONS.md`). GDI's yard never had a Drop Zone, so its dispatch command stayed last (slot 30) and is not shown: that is the "GDI fix". `_Balance/r11-roster-check.md` and `r13-opening-button.md` explain why it cannot be removed (the AI builds the command) and why no hide flag exists.

## Fix

Same technique as GDI: the command stays in the yard's command set, so the AI still resolves and builds it, but it sits in the last slot. Slot 4 is the Operations Center again (the old slot 5), and every later slot is one up, as before the Drop Zone removal.

Files (TW `_Build\source\assets`, KW `_Build\source\assets`): `LogicCommandSet_NODConstructionYardCommandSet.xml`, `LogicCommandSet_NODConstructionYardPVEGameModeCommandSet.xml`. One line moved in each. Costs, prerequisites, build times, AI plans, the dispatch object and the GDI sets are untouched. KW also needed `reports/command-queue-overrides-057.json` (reviewed after-order of the two Nod yard queues) so `validate_command_queues.py` accepts the new order.

## Evidence

| | TW `compile-112-062` | KW `compile-ai-070` |
|---|---|---|
| Method | incremental merge into 061 (new compile vs control compile at git HEAD, no drift); `build_nodpp_062.py`, `package_nodpp_062.py` | full rebuild `the KW rebuild script compile-ai-070`, all pipeline validators |
| Only these differ from the previous build | the two Nod yard command sets (26,289 of 26,291 assets byte-identical to 061) | the two Nod yard command sets in the compiled core vs 069 (payload, imports, relocations, references); 14 campaign maps re-patched against the new compile; stream files |
| Validator | `verify_nodpp_062.py`: 22 checks, all pass (`reports/revision-112-r14-nodpp-validation.json`) incl. `verify_gameplay.py` | `validate_m24.py` all pass (`reports/m24-validation.json`), `validate_command_queues.py` 227 queues 0 differences, `validate_kw_campaigns.py`, `validate_presentation.py`, `validate_byte_colours.py` |
| Human Nod yard | main and PVE: one power plant command, dispatch last (31 entries each), slots 1-3 unchanged, slot 4 Operations Center | same |
| AI | all `SkirmishOpeningMove` plans, the dispatch command and `FR_OpeningCrawlerDispatchNOD/GDI` byte-identical to the previous build; the command is still in the yard set | same |
| GDI / Scrin | byte-identical | GDI yard sets unchanged |
| File | `Tiberium_Noon.big` 2,044,606,601 bytes, SHA-256 `b919191fe3936e1f637a432a6eefec3969d0f2803c2bea2e97f7656f018fc83d` | `KW-edition.big` 1,415,395,452 bytes, 6060 entries, SHA-256 `fec80be8d7fceba90ccbec92bc4f18e4941382d7e1a1da221ae7d7c7ae2a43ed` |
| Deployed | Documents and project root, hashes equal, no `cnc3game` | Documents and project root, hashes equal, no `cnc3ep1` |
| Rollback | `_Build/ai-candidates/compile-112-061.big` (`b8865ba0...c479`) | `_Build/ai-candidates/compile-ai-069.big` (`e3e391b9...c4db`) |

Not changed: the TW validators of the AI opening plans are the byte-identity checks above (the plans are untouched, and the command remains in the set the AI uses); no description mentions the yard slot, so `gen_descriptions.py` was not re-run.

## What the owner should test

1. Nod MCV / Construction Yard (skirmish, and a PVE or campaign yard): one power plant button, in slot 1; slot 4 is the Operations Center. The dispatch command is now last, exactly where GDI's is, and you did not see GDI's there. If a second power plant icon still appears at the end of the Nod list, the grid shows that slot for Nod but not for GDI; tell me and the next step is a prerequisite or a separate AI yard (see `r13-opening-button.md`).
2. A Nod skirmish AI still builds its first power plant and its opening crawler dispatch.
3. GDI and Scrin yards unchanged.

Rollback: copy the rollback BIG over the installed one (game closed).
