# KW in-game UI palette: map to the TW Tiberium Noon scheme

Prep for the apply step (the earlier part 2). Read-only analysis; nothing was built, deployed or launched (no live testing: PC not free).
Evidence: `_shared/tools/ui_palette_compare.py` (tile-by-tile comparison, output `_shared/docs/ui_palette_compare.json`) and the existing KW reports (`KW/docs/UI_COMPLETION.md`, `KW/docs/ICON_COLOURS.md`, `KW/_Build/reports/*hud*`).

## Short answer

1. **TW Noon ships no UI of its own.** Its in-game UI is the Firestorm 1.12 base's `data/aptui` assets (280 entries) plus `InGameUISettings_FS`; the TW build adds nothing to them (`TW/docs/MERGE_PLAN.md`, `KW/docs/PARITY_AUDIT.md`). So "the TW scheme" is the Firestorm scheme: GDI gold, Nod red, Scrin purple.
2. **KW's candidate atlases already match TW almost everywhere** (an earlier change ported them). The comparison found 5 places that still differ, listed below. The big metal frame atlas `tacticalhud` has **zero** differing tiles against TW, and it contains silver-grey metal in TW as well (17 silver tiles in both). So the silver the owner sees is **not** explained by the frame atlas; it has to come from one of the places in "Where the silver can come from".
3. **What the data cannot tell** is which of those places the owner is looking at. That needs one screenshot per faction after PC FREE (plan at the end). Everything below is ranked by how likely it is, and each item says exactly what to change.

## The TW palette (the target)

| Element | Value | Where it lives |
|---|---|---|
| GDI command-button tint | RGB 230,190,13 (gold) | `InGameUISettings_FS`, `CommandButton/FactionSettings Faction="GDI"/ImageTintColor` (stored B,G,R: `0d be e6 ff`) |
| Nod command-button tint | RGB 255,97,96 (red) | same, `Faction="NOD"` (`60 61 ff ff`) |
| Scrin command-button tint | RGB 186,153,255 (purple) | same, `Faction="Alien"` (`ff 99 ba ff`) |
| Subtitle text | RGB 255,204,0 (amber), panel RGB 0,0,0 A128 | `InGameUISettings_FS` `Subtitle/TextColor`, `PanelColor` |
| Timer flash, normal, ready | float 1,0.99,0.33 | `Timer/FlashColor, NormalColor, ReadyColor` |
| Message colours | float 1,1,1 and 0.384,0.75,1 | `Message/Color1, Color2` |
| Military caption | float 0.357,1,0.855 | `MilitaryCaption/Color` |
| Hue families of the atlas art | GDI gold about 43 degrees, Scrin purple about 265, Nod red about 0 | `data/aptui/tactical*` and the two button atlases |
| Sample cell colours (TW) | GDI selection panel (244,197,101); GDI hover (246,197,101); neutral selection panel white (239,239,239) to (255,255,255) | tile averages from `ui_palette_compare.json` |

Note the byte order: SAGE stores colours as B,G,R,A. `KW/docs/ICON_COLOURS.md` records that KW 068 had R and B swapped and that `tools/fix_recovered_byte_colours.py` corrected it; the candidate carries the corrected values (`KW/_Build/source/kw-converted/native_InGameUISettings_FS.xml`: GDI 230,190,13, Nod 255,97,96, Scrin 186,153,255). The float colours are identical in KW's stock settings and in the FS file.

## KW equivalents and what differs now

### A. Colour settings (`InGameUISettings`)

| Asset | Today in KW | TW | Action |
|---|---|---|---|
| `InGameUISettings_FS` (mod asset) | GDI 230,190,13; Nod 255,97,96; Scrin 186,153,255 (corrected); only three factions defined | same | none |
| KW stock `InGameUISettings` (not overridden) | defines **nine** factions: GDI, SteelTalons, ZOCOM = **110,231,255 (pale cyan, reads silver on grey cells)**; Nod, BlackHand, MarkedOfKane = 255,97,96; Scrin, Reaper17, Traveler59 = 161,153,255 | TW (Firestorm) has no subfaction rows | **Suspect 1.** If the engine takes the subfaction rows (SteelTalons, ZOCOM, BlackHand, MarkedOfKane, Reaper17, Traveler59) from the stock asset, those players keep cyan, red-pink and blue-violet tints. Change: override `InGameUISettings` (copy the stock file, set GDI, SteelTalons, ZOCOM = 230,190,13; Nod, BlackHand, MarkedOfKane = 255,97,96; Scrin, Reaper17, Traveler59 = 186,153,255), or add the six rows to `_FS`. Which asset wins is unknown from data: **needs the live check**. |
| Subtitle `TextColor` | 255,204,0 | 255,204,0 | none (stock KW and FS agree) |

### B. Texture atlases (`data/aptui`), candidate versus TW, 32 px tiles, channel tolerance 10

| Atlas | Same / differing tiles | What differs | Action |
|---|---|---|---|
| `tacticalhud` (frame) | 146 / **0** | nothing | **none**; the silver metal is in TW too |
| `tacticalhudcommoncommandbar` | 73 / 0 | nothing | none |
| `tacticalhudbuildqueuepage` | 31 / 1 | one pink-purple tile (221,153,179 against 210,138,172) | copy the TW cell at (224,0) |
| `tacticalhudmaincommandbar` | 65 / 10 | **green gradient strip** at x 320-383, y 0-127 (KW 116,246,55 and 191,249,169; TW white 239 to 255); two warm cells at (160,128) and (480,160) slightly off | copy the 8 TW cells at those positions (neutral white, not green); the other two are 3 to 20 channel units off, copy as well |
| `tacticalhudcommandmodebar` | 95 / 6 | green cells (188,246,128; 60,210,25) at x 160-255, y 128-191 where TW is neutral grey (215; 144) | copy the 6 TW cells |
| `standardcommandbutton` | 122 / 17 | (a) KW-only swirl cells (192-255 x 0-63, 448-511 x 0-63): KW gold/red/navy dark, TW empty; (b) cells (384-479, 192-287) GDI-gold hover and dark states about 35 percent darker in KW (144,104,67 against 206,159,101; 117,81,42 against 246,197,101) | (b) copy the 9 TW cells; (a) no donor: keep the earlier hue remap (gold, red) and remap the **navy** swirls at x 448-511 (Scrin) to the TW purple (hue 265, same S and V) |
| `tacticalplayerpowercommandbutton` | 68 / 12 | KW-only swirl cells x 0-191, y 0-63 (dark gold, dark red, dark navy), TW empty | no donor; keep the earlier gold remap, remap the navy pair at x 128-191 to purple |
| `tacticalhudselectiondetails` | 125 / 130 | **not a palette signal**: KW lays this atlas out differently (earlier work: 20 geometries differ), so tile-position comparison is meaningless here (for example KW purple where TW red at the same x). One silver-ish tile at (192,0) | compare by geometry mapping, as an earlier change's `complete_gold_hud_ui.py` does; no new action found. Re-check on the screenshot |
| `tacticalhudradar` | not comparable | KW's atlas is 1024x1024 with 380 tiles (26 silver-grey); TW's counterpart is 64x64 | KW-only frames (base GDI and Nod ported in earlier work, the Steel Talons and ZOCOM pair remapped). **Suspect 2**: KW's radar frames outside those cells keep the stock metal. Identify the cells on the screenshot, remap the metal's coloured trim only |
| `tacticalhud`'s KW-only variants | covered above | | |

Nod and Scrin: Nod is red in both games (an earlier change found every Nod cell identical or without donor); the Scrin cells in the two button atlases were copied or remapped in earlier work and only the navy swirls above remain.

### C. What must NOT change (menus)

Main menu, lobby, options, shell and loading windows: `mainmenu`, `shellbuttons`, `shellcontent`, `options`, `timeline`, `popupfactionlogo`, every `towgdi_*` shell window, and all `GUI:` strings matching mainmenu, frontend, creditsscreen, versionstring or modversion (`build_kw_localization.py` already skips them). The change set is limited to the atlases and settings named in sections A and B; `Rebuild_Tiberium_Noon.py` already runs the UI steps (`UI_COMPLETION.md`), so add the copies to `tools/complete_gold_hud_ui.py`, not a new tool.

## Where the silver can come from (ranked)

1. **Subfaction tints from KW's stock `InGameUISettings`** (cyan 110,231,255 on greyscale button cells). Affects Steel Talons and ZOCOM (GDI side) most; also pale blue-violet on Scrin subfactions. Cheapest fix, cleanest to test.
2. **The `tacticalhud` frame's metal.** Silver in TW as well, byte-identical, so it cannot be what differs; if the owner wants it darker or gold-toned than TW, that is a new design decision and needs the owner (not "exactly TW").
3. **Green and grey cells in `maincommandbar` and `commandmodebar`** (KW green where TW is white): read as washed-out silver-green strips on the bar.
4. **Radar frames outside the two remapped cells.**
5. **The deployed build may predate the candidate** (earlier work was staged, not live-tested): if the owner has not deployed 0.1.4 since earlier work, the original blue cells would also read as cold silver. Check the deployed `data/aptui` against `KW/_Build/candidate/data/aptui` first (hash compare) before any change.

## Risk

| Risk | Mitigation |
|---|---|
| Copying a donor cell between atlases whose layout differs paints the wrong element | copy only atlases of identical size and 64 px grid (the two button atlases and the command-bar atlases passed the size test here); the tool already asserts geometry and bitmap IDs are byte-identical |
| Overriding the stock `InGameUISettings` changes colours for every faction row | copy the stock file whole and change only the nine tint values; keep every other element byte-identical |
| Menu windows touched by accident | change set limited to the files named above; diff every other `aptui` asset against the previous build (must be byte-identical) |
| The cause is a tint, not a texture, and no texture work helps | do suspect 1 and the hash compare first, screenshot, then proceed |

## Verification plan

Static (can run now, no game): tool re-reads each written atlas and compares against the donor cell; decompiled diff of the `.bin` XML for `InGameUISettings` against the previous build shows only the nine tint values; byte-identical check of every other asset; `ui_palette_compare.py` after the change must show 0 differing tiles for the atlases in section B (except the declared KW-only swirls and the layout-different selection atlas).

Live (**PENDING LIVE TEST**, after Star writes PC FREE), one skirmish per row, screenshots at the same camera: GDI, Nod, Scrin base factions; Steel Talons, ZOCOM, Black Hand, Marked of Kane, Reaper-17, Traveler-59; each showing the sidebar command bar with a build queue running, a support-power button, the selection panel with a unit selected, the radar frame, and a 5-second subtitle. Then the same views in TW Noon for the side-by-side. Also the main menu, lobby and options screens once, to prove they did not change.
