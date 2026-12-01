# Formation ghosts drawn with the unit's body (TW 1.0.1)

Owner report of 2026-11-30: the Hunter Tank's formation-move ghost shows a large red sheet on the ground, as the Wolf's did
before 0.1.16. Fixed at the cause in data build `compile-112-078`. Nothing was tested in the game by an agent; the live check is
item 21 of `docs/TESTING.md`.

## The cause

A formation ghost is drawn from each draw module's `FORMATION_PREVIEW` model state (a draw without one falls back to its default
model). A working ghost is a **preview mesh**: a small mesh drawn with the preview shader (`DefaultW3D*`) and the `FXFormation`
atlas, which gives the faint striped ghost. 0.1.16 fixed preview meshes whose UVs left the atlas's tint swatch. These units had a
different fault: their ghost is not a preview mesh at all, but the unit's **body model**, or a mod `_FP` mesh that is a copy of the
body drawn with the unit shader (`Objects*.fx`: the skin, its normal map, house colour). Drawn as a ghost it is a flat
house-coloured shape with no recognisable model. Some units have no ghost state on their main draw, so the body is drawn.

The shader is the test, not the vertex format: the stock TW preview meshes carry tangent data too.

## The units fixed

Each ghost now shows the stock preview mesh of the nearest stock unit, referenced by the plain name the stock unit itself uses
(no new art: the silhouette is the stock unit's, the size is right). Rank variants follow their base unit.

| Unit (and ranks) | Old ghost | New ghost (stock unit) |
|---|---|---|
| Hunter Tank, Paladin Tank, Sheppard Tank*, Shockwave* | body model / none* | `GUPREDTANK_FP_FS` (Predator) |
| Rhino, Thunderhead (each: Veteran, Heroic, Elite) | body model | `GUPREDTANK_FP_FS` (Predator) |
| Juggernaut EP1 | body model | `GUBEHEMOTH_FP` (Juggernaut) |
| Mammoth Tank EP1, Mastodon* | body model / none* | `GUMAMM_FP_FS` (Mammoth) |
| Bulldog* | none* | `GUPITBULL_FP_FS` (Pitbull) |
| Arcus, Orca EP1, Paladin (aircraft), Hurricane | body model / body-shaded `_FP` | `GUORCA_FP_FS` (Orca) |
| Hammerhead EP1 | body-shaded `_FP` | `GUHAMHEAD_FP` (Hammerhead) |
| GDI Defensive, Offensive and Support Crawler, Support Crawler in flight* | body model / body-shaded `_FP` / none* | `GUMCV_FP_FS` (GDI MCV) |
| Nod Defensive, Offensive and Support Crawler, Support Crawler in flight* | body model / body-shaded `_FP` / none* | `NBMCV_FP` (Nod MCV) |
| Centurion, Eiffel* | body model / none* | `NUMECH_FP_FS` (Avatar) |
| Montauk, Underminer*, Scorpion Tank EP1*, Widow* | body model / none* | `NURADR_FP_FS` (Raider Tank) |
| Flame Tank EP1* | none* | `NUFLAMETANK_FP` (Flame Tank) |
| Cobra, Harpy (helicopters) | body-shaded `_FP` | `NUVENOM_FP_FS` (Venom) |
| Salamander, Basilisk (jets) | body-shaded `_FP` | `NUVERT_FP_FS` (Vertigo) |

\* No ghost state on the main draw: one is added. The Underminer's radar draw ghosted its body sub-model; it now ghosts
`FXINVISBONE`, the stock way to hide a secondary draw in the ghost. 40 units in all; everything else in them is unchanged.

Left as EA made them (listed by the validator, not changed): stock units whose ghosts carry stock radar or crystal attachments
(the Kodiak, Leviathan, Armadillo, Mutant APC, Orca Battle Fortress, Alien Mobile Warp Beacon). The source holds a
`FSC_GDIArmadillo_Deployed` with a body-model ghost, but that object is not compiled into the archive.

## Validator

`python tools/validate_ghost_models.py` decompiles every GameObject of the archive's data stream and every mesh a ghost state
names. For every mod unit: each ghost model is `FXINVISBONE`, empty, or drawn only with a non-unit shader; and a movable unit
(selectable vehicle or aircraft with a locomotor) has a ghost state on its main draw. On the 1.0 build it fails 41 times; on
1.0.1 it passes (280 mod units, 130 ghost models). `tools/validate_preview_uvs.py` still checks the preview meshes' UVs.

## Build

`_Build/tools/author_ghosts_078.py` decompiles the 40 shipped units from the 077 stream into `_Build/source/assets`, compiles a
control against the shipped stream (equal to the shipped bytes), applies the edits and compiles the new copies.
`build_ghosts_078.py` merges them into the 077 stream: every other asset byte-identical, each reference a unit gains equal to the
one the stock unit holds, dependency order, and each changed unit's change marker (`instance_hash`) derived from its compiled
content so the same source always gives the same archive. `verify_ghosts_078.py`: each 078 unit, decompiled, is exactly the 077
unit with only its ghost edited (42/42).
