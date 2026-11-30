# TW 0.1.16: campaign free crawlers, and formation ghosts drawn as a sheet

Owner reports of 2026-11-29, after a week of play. Both are fixed at their cause in data build `compile-112-077`. Nothing was
tested in the game by an agent; the live checks are items 19 and 20 of `docs/TESTING.md`.

## 1. The free crawler powers turned off in campaign missions

**What happened.** The seven free-choice powers (the GDI and Nod Offensive, Defensive and Support crawler deliveries, and the
Scrin free Mobile Portals) each listed two forbidden upgrades: `Upgrade_FSC_FreeCrawlerChosen`, granted by the choice token when
one power is used (the design: picking one crawler disables the others), and `Upgrade_FR_CampaignAIBlocked`.

The second one belongs to the campaign AI. Every campaign map places one hidden `FR_CampaignAIBlocker` per AI player, at
world (0,0), and the blocker grants that upgrade to its owner so the campaign AI does not run the skirmish crawler machinery.
That upgrade has no `DO_NOT_TRANSFER`. Four missions hand an AI player, or that player's default team where its blocker
sits, to the human:

| Mission | Script | Action |
|---|---|---|
| GDI 1-1 Pentagon | `G_a_ACTI_Pentagon Transfer` (end of Act I) | `PLAYER_TRANSFER_OWNERSHIP_PLAYER Plyr_GDI_b -> Plyr_GDI_a` |
| GDI 1-2 Langley | `G_A_ACTI_rest of base` | `PLAYER_TRANSFER_OWNERSHIP_PLAYER Plyr_GDI_c -> Plyr_Gdi_a` |
| Nod 3-2 Sarajevo | `NB1 - Transfer Control of PlyrNOD_B/C` | the player and its default team, to `PlyrNOD_A` |
| Nod 4-5 Ayers Rock | `_Objective 1 - Transfer`, `_Objective 2 - Transfer` | four players and three default teams, to `NOD_A` |

So the human inherited the blocker, and every unused free power stayed disabled for the rest of the mission.

**The fix.** The seven templates now forbid only `Upgrade_FSC_FreeCrawlerChosen`. The blocker keeps doing its job for the AI
(its silos, opening crawlers, controllers and dispatch commands still forbid it), and the human can no longer lose the free
powers to anything but the choice.

**Validator.** `python tools/validate_campaign_free_crawlers.py` reads the archive. It checks that each free template forbids
exactly the choice upgrade, that each of the 43 campaign maps gives each human player one free provider on its default team,
and that no script action in any map can disable or revoke the powers. That covers power availability or countdown, an
upgrade grant of the choice or the provider's retirement, a delete, kill or transfer of the provider or its team, and a kill
or full transfer of the human. It passes on 0.1.16, and fails on the 076 input on the templates. The 13 blocker hand-overs
are listed in its report (`reports/validate-campaign-free-crawlers.json`); they are harmless now.

## 2. Formation ghosts drawn as a large coloured sheet

**What happened.** A formation ghost is the unit's preview mesh drawn with the `FXFormation` texture on UV channel 0 and the
interlace mask `FXInterlacedMask2` on channel 1. `FXFormation` is an atlas. Its tint swatch, bottom left, is nearly
transparent, which gives the faint ghost. The rest holds opaque bars, a large disc and icons. Every stock preview measured
keeps channel 0 inside the swatch (U 0.036 to 0.261, V 0.801 to 0.973) and maps the mask planarly (channel 1: U = a·y + b,
V = c·z + d, exact).

The Wolf's preview mesh, made by the predecessor project's flattening tool (`wolf_preview_112`, never checked in the game),
carries the tank skin's UVs in both channels (U -0.66 to 1.97). Its ghost samples the whole atlas and wraps past it, so it
paints the opaque shapes in solid house colour: the red sheet, with no ghost model. Firestorm's `FXFormation3` is a single
opaque grey with no alpha, so any ghost drawn with it is a solid shape as well.

**Every unit with the same cause.** `tools/validate_preview_uvs.py` decompiles all 115 preview meshes of the archive's stream.
On the 076 input, ten of them sample opaque texels:

| Unit | Preview mesh | Cause |
|---|---|---|
| Wolf (GDI) | `FSC_Wolf_FormationPreview` | skin UVs (710 of 2,551 on opaque texels) |
| Stealth Tank EP1 (Nod) | `FSC_Fix069_NUM_VEHICLEE_FP` body and treads | skin UVs |
| Indra (Nod) | `FSC_NUARTY_FP` | one UV set, all on the opaque disc |
| Raider Tank EP1 (Nod) | `FSC_NUSCORPTANK_FP` | one UV set, mostly on the disc |
| Colossus (GDI) | `FSC_GUTITAN_FP.GUTITAN` | FXFormation3, skin UVs |
| Devil's Tongue (Nod) | `FSC_NUDEVIL_FP.NUDEVIL_FP` | FXFormation3, skin UVs |
| Enlightened squad (Nod) | `FXIMPCYBORG_FP` | channel 0 partly on opaque texels |
| Purifier (Nod), generator part | `NUPURIFIER_FP.S_GENERATOR` | one UV set, partly on opaque texels |
| Terror Drone (Nod) | `NUTERRORDRONE_FP` (Firestorm art) | FXFormation3, skin UVs |

**The fix.** For each of the ten meshes, both UV channels are regenerated to the stock convention: channel 0 is the mesh's own
UV layout scaled into the swatch, and channel 1 is the stock planar map (a = c = 0.00898, b = 0.51, d = 0.002). The three on
`FXFormation3` now use the stock `FXFormation`. Geometry, shader and every other field are unchanged; the decompile-and-diff in
`_Build/tools/verify_b42_077.py` proves it. Nine previews drawn with Firestorm's own `FXFormation_FS` atlas are listed by the
validator and left as Firestorm made them.

## Build

`_Build/tools/author_b42_077.py` (the earlier recipe: decompile the shipped copies into source, compile a control, edit, compile)
-> `build_b42_077.py` (incremental merge into 076: 17 assets changed, every other asset byte-identical, shipped bytes
restored wherever the control only rounds a float; the Terror Drone, compiled by Firestorm from art, is taken whole after its
control decompiles to exactly the shipped mesh) -> `verify_b42_077.py` (31 checks). Release: `Rebuild_Tiberium_Noon.py` 0.1.16.
