# Tiberium Noon UI completion

Date: 2026-11-15. The reviewer. Source and tools only: **no build, no deploy**. The completed atlases are staged in
`_Build/candidate/data/aptui` and `Rebuild_Tiberium_Noon.py` now runs the steps, so the next full build carries them.

## What was blue, and why

The command-bar, selection and radar art lives in a handful of `data/aptui` texture atlases. KW's ActionScript
picks a cell per faction and per state, so the colour of a backdrop is the colour of the cell it points at.
The first port (`port_battle_hud_skin.py`, `port_kw_button_art_056.py`) copied Firestorm sprites **by geometry
name**, and only when the Firestorm sprite measured as gold. That left four kinds of cell blue:

| Place the owner saw | Atlas and cell (x0,y0,x1,y1) | Why it stayed blue |
|---|---|---|
| GDI building and unit icon backdrop (dark swirl) | `standardcommandbutton` (198,1,262,65) | KW-only cell. Firestorm has no swirl there (the Firestorm atlas is empty at that cell), so there was no donor to copy. |
| GDI spell backdrop (swirl, "blue with gold" because the frame was ported but the swirl behind it was not) | `tacticalplayerpowercommandbutton` (0,0,64,64) | Same: KW-only swirl, no donor. |
| Hover/outline and dark backdrop states | `standardcommandbutton` (199,133), (67,199), (133,199), (397,67) | KW names these shapes differently from Firestorm (shape ids shuffled), so the name match found a different sprite and the gold test failed. |
| Selection panel (GDI faction panel, emblem, bars) | `tacticalhudselectiondetails` (1,208), (413,1) and the bars at x>=838 and y 140-185 | KW lays this atlas out differently: 20 geometries were skipped as "different shape", and the one copy that did happen was wrong (see below). |
| Radar frame, subfaction variants | `tacticalhudradar` (386,1) and (386,185) | KW-only cells (Steel Talons and ZOCOM frames); Firestorm has no counterpart. |

How the cells were identified: the Firestorm and KW atlases use the same 64 px cell grid for the two button
atlases, so the comparison is by **position** (the same rectangle in both atlases), not by name. In KW the
three hue families are GDI blue (186-212 degrees), Scrin blue-violet (215-255) and Nod red; in Firestorm they are
gold (about 43), purple (about 265) and red. The Firestorm atlas is the KW art hue-rotated, with saturation
and value unchanged, which is why a hue remap reproduces its look where no donor exists.

## What changed

New tool `tools/complete_gold_hud_ui.py` (runs after the two earlier ports; output `_Build/ui-complete`, staged with
`--stage`; evidence in `_Build/reports/ui-complete.json`). KW code, geometry, bitmap ids and every non-texture asset
stay byte-identical (the tool asserts it, and re-reads each written stream and compares).

| Atlas | Change |
|---|---|
| `standardcommandbutton` | 15 cells copied from Firestorm at the same position (GDI gold hover/dark states; Scrin cells to Firestorm purple, including the pink Scrin swirl at (0,0)); the GDI dark swirl (198,1) hue-remapped to gold (209 to 39 degrees, saturation and value kept). |
| `tacticalplayerpowercommandbutton` | 2 Scrin cells copied ((199,67), (199,133)); the GDI swirl (0,0) remapped to gold (231 to 46 degrees). |
| `tacticalhudselectiondetails` | GDI faction panel (1,208) and GDI emblem (413,1) copied from Firestorm (gold); the Scrin faction panel (207,1) copied from the Firestorm purple panel; the small bars and swatches in the right strip remapped (GDI blue to gold, Scrin blue to purple). The neutral white panel at (1,1) is **restored to the original KW white**: the first port had painted the Nod-red Firestorm sprite over it (it matched `_16` by name, but the two atlases use that id for different cells). |
| `tacticalhudradar` | The two Steel Talons/ZOCOM blue frames (386,1) and (386,185) remapped to gold (207 to 38 degrees), so a KW subfaction GDI player gets a gold radar frame like base GDI. |

Texture format unchanged: uncompressed 32-bit BGRA DDS, the same layout the earlier port used.
Alpha is kept; the fully transparent blue fringe pixels of the swirls were remapped as well so filtering cannot bleed blue.

## Nod and Scrin

- **Nod**: red in both games. Every Nod cell measured identical (hue 0/359/356) or has no Firestorm donor. Nothing to change.
- **Scrin**: Firestorm repainted the Scrin blue-violet cells to purple. KW still had the stock blue-violet, now fixed in the button atlases
  (11 cells), the selection panel and the bar strip. The Scrin radar frames were already purple (the first port) and the Scrin
  variant frames at (752,1) and (752,185) already read purple (hue 256-258 against 265); left unchanged.

## Verified statically

- Every touched atlas re-read and compared; only texture bytes of the four main atlases differ from the base; changed pixel counts in the report
  (33,617 / 11,922 / 141,729 / 65,852) all fall inside the declared rectangles.
- Side-by-side renders against the Firestorm atlas (KW completed on the left, Firestorm on the right) matched by cell: GDI gold in all three
  places the owner named, Scrin purple, Nod red.
- Not verified: anything in the running game.

## What the owner should look at in game

1. A GDI building and unit command button: the dark backdrop behind the icon should be gold-brown, not navy. The hover and selected outlines should be gold.
2. A GDI spell (support power) button: backdrop gold-brown with the gold frame.
3. Select a GDI unit: the selection panel is gold, with the gold GDI emblem.
4. Radar: gold frame, for base GDI and for a Steel Talons or ZOCOM player.
5. A Scrin player's buttons and selection panel: purple, not blue. A Nod player: unchanged red.
6. Selection panel for an observer or neutral selection: white panel, not red (the restored cell).

## Not completed, and why

- **Not live-tested** (no game launched; the owner is playing).
- **Radar status strip** `TacticalHUDRadar_134` (459,369,641,384) is a thin blue line with no Firestorm counterpart; left as it is. It is a 15 px line.
- **Scrin swirl in the power atlas** (132,1) is blue-violet (254) against Firestorm's 263; the 9 degree gap is below the copy threshold, left.
- **Faction tint** (`InGameUISettings_FS`, GDI `ImageTintColor` 13/190/230) is the same asset Firestorm ships; not changed. KW's own stock
  `InGameUISettings` (GDI 110/231/255) is a different asset that the mod does not override; if the owner still sees a cyan cast on greyscale
  cells after this build, that tint is the next place to look.
- **Other atlases** (`commander`, `guifx`, `helpbox`, `tacticalhudcommandlistbox`, `energymeter`, and similar) have no Firestorm counterpart, so
  there is nothing to port from; they carry no faction-coloured backdrop.
- **38 differing textures** from the parity audit (unit skins re-encoded for KW) were not part of this item.
- The two earlier ports remain the base. Their selection-details copy list included the wrong red copy, now corrected in this pass rather than by
  editing the old tool.

## Rebuild order

`Rebuild_Tiberium_Noon.py` now runs, before packaging: `port_battle_hud_skin.py --stage`, `port_kw_button_art_056.py --stage`,
`complete_gold_hud_ui.py --stage`. The last step must stay last: it reads the first two outputs and overwrites the four atlases in the candidate folder.

## Spell (power) button detail was light blue, must be silver (2026-11-16)

Source only: not built, not deployed, not live-tested. The KW maintainer's next FR build carries it (`complete_gold_hud_ui.py --stage`).

- **Cause measured**: in `tacticalplayerpowercommandbutton` every cell outside the three KW-only swirls has a Firestorm counterpart at the same
  position, but the earlier `auto_copy` rule only copied a cell when its mean hue differed by more than 12 degrees. The silver/grey detail
  (frame outlines, edge lines, hover and pressed lines, the Scrin-state outline at (256,0)) is low-saturation with a blue cast, so it fell below the
  threshold and stayed KW blue-grey. Example: the outline at (264..319, 1..63) averaged RGB 161/174/208 in FR against 175/161/208 in Firestorm.
- **Fix**: `PLAN['tacticalplayerpowercommandbutton']` now copies the Firestorm pixels for (192,0,512,64) and (0,64,512,256). The three swirls
  (row 0, x<192) have no donor and keep the gold/red/purple remap. After the change the FR atlas differs from the Firestorm atlas only inside those three swirl cells.
- **Factions**: GDI, Nod and Scrin spell cells all come from that one atlas, so all three are covered. `standardcommandbutton` also has sub-threshold
  differences from Firestorm (about 9,700 px in edge lines), but that is the building/unit button atlas and not part of this item; left unchanged.
- **If still blue in game**: the runtime faction tint is the next lead. FR's KW stock `InGameUISettings` GDI tint is 110/231/255 and Firestorm's `_FS` is 13/190/230; both
  are cyan-leaning, and which asset the engine reads is unproven. The atlas is now identical to Firestorm, so any remaining difference is the tint, not the art.

## The remaining blue was the faction tint (2026-11-16)

The "If still blue in game" lead above was right. `InGameUISettings_FS` button tints had been recovered with red and blue swapped
(GDI 13/190/230 and Nod 96/97/255 instead of gold 230/190/13 and red 255/97/96). Fixed in compile-ai-069; see `FR_ICON_COLOURS.md`.
