# KW in-game UI palette (KW 0.1.6)

Scope: the in-game UI only, exactly the TW (Firestorm) scheme. Menus, lobby, options and loading windows are byte-identical to 0.1.5 (`tools/validate_m32.py`, check `menus`).
Plan and evidence: `_shared/docs/UI_PALETTE_MAP.md`, `_shared/docs/ui_palette_compare.json` (re-run after the change).

## What was done

| Step | Result |
|---|---|
| (a) installed build predates earlier work? | No. The installed 0.1.5 (`compile-noon-007`, hash `eb54c554...`) was built on 2026-11-20 from the candidate that already carries earlier work (2026-11-16) and earlier work. |
| (b) faction tints | `native_InGameUISettings_FS.xml` gets six `FactionSettings` rows: SteelTalons and ZOCOM = GDI gold (230,190,13); BlackHand and MarkedOfKane = Nod red (255,97,96); Reaper17 and Traveler59 = Scrin purple (186,153,255); the three base rows are untouched. **Not done as briefed:** KW's stock `InGameUISettings` asset could not be copied and overridden, because SageRecover rejects it (it decompiles but does not recompile), so no stock row was changed. Which of the two assets the engine reads for the subfaction players is still unknown: OWNER TEST. If the cyan/blue cast stays on a subfaction, the stock asset has to be overridden by another route. |
| (c) atlas cells | `tacticalhudbuildqueuepage` (1 cell), `tacticalhudmaincommandbar` (8 + 2 cells), `tacticalhudcommandmodebar` (6 cells), `standardcommandbutton` (7 of the 9 GDI hover/dark cells: the other two have no TW donor) are copied from the TW atlas. The navy Scrin swirls in `standardcommandbutton` (448-511 x 0-63) and `tacticalplayerpowercommandbutton` (128-191 x 0-63) are hue-remapped to TW purple (265). All in `tools/complete_gold_hud_ui.py` (`PLAN`). |
| (d) radar frames | Not changed. `tacticalhudradar` is 1024x1024 in KW and 64x64 in TW: there is no donor, and the data does not say which cells still read silver (the coloured trim cannot be told apart from the metal by value). Needs a screenshot. |
| `tacticalhud` frame | Untouched (identical to TW). |

## Proof

`python tools/validate_m32.py <noon-007.big> <noon-008.big>` (report `reports/m32-validation.json`): stream, tints, csf, atlas, menus, entries all pass. `tools/ui_palette_compare.py`: 0 differing tiles in `tacticalhudbuildqueuepage`, `tacticalhudmaincommandbar`, `tacticalhudcommandmodebar`; `standardcommandbutton` 14 (KW-only swirl cells without a donor, one KW-only cell where TW differs), `tacticalplayerpowercommandbutton` 12 (KW-only swirls), `tacticalhudselectiondetails` 130 (different layout, not a signal).

The on-screen look is an OWNER TEST (not booted).
