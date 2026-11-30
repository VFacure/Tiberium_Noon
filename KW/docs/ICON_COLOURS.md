# Spell button and ability icon colours

2026-11-16. The KW maintainer. KW only; the TW addon is the reference and was not changed.

## What the owner saw

In KW 068 the spell (support power) buttons and the ability icons showed **Nod red on blue** and **GDI gold on blue**.
In the TW addon the same buttons look right.

## Cause

The blue is a **runtime tint**, not the art. `InGameUISettings_FS` (Firestorm's in-game UI settings, which FR compiles
for KW) gives each faction a command-button `ImageTintColor`. Its red and blue channels were swapped when the asset
was recovered from Firestorm's compiled data, so KW compiled a blue tint for GDI and Nod.

SAGE stores a byte colour as B,G,R,A (the D3DCOLOR order). The native recovery that wrote `_Build/recovered-native`
read those bytes as R,G,B,A:

| Faction | Firestorm/TW stored bytes | TW engine reads | recovered XML (wrong) | KW 068 stored bytes | KW 068 reads |
|---|---|---|---|---|---|
| GDI | `0d be e6 ff` | R230 G190 B13, **gold** | R13 G190 B230 | `e6 be 0d ff` | R13 G190 B230, **blue** |
| Nod | `60 61 ff ff` | R255 G97 B96, **red** | R96 G97 B255 | `ff 61 60 ff` | R96 G97 B255, **blue** |
| Scrin | `ff 99 ba ff` | R186 G153 B255, purple | R255 G153 B186 | `ba 99 ff ff` | R255 G153 B186, pink |

Cross-checks:
* KW's own stock `InGameUISettings` gives Nod R255 G97 B96, exactly the corrected Firestorm value.
* The KW compiler wrote the recovered XML in B,G,R order (the 068 bytes above), the same order TW uses, so the engines agree and only the XML was wrong.

### What was ruled out first

* **The spell-button atlas** (`tacticalplayerpowercommandbutton`): in 068 it is pixel-identical to TW's (Firestorm's) atlas. The
  only differences are the three KW-only backdrop swirl cells, which TW leaves empty. They read dark gold, dark red and
  dark navy, value 0.12, and do not produce a blue button.
* **The icon textures and mapped images**: every `Texture:` and `MappedImage:` payload FR shares with TW is byte-identical. The only differing textures are the eight HUD atlases (`data/aptui`), all accounted for by earlier work.

## The same swap elsewhere

The recovery swapped **every** asymmetric byte colour (R different from B) the same way. All 30 are compiled into KW,
and each was checked against the TW binaries: TW holds the recovered values in stored order, and KW 068 holds the swap.

| Asset | Fields | Before (KW 068 showed) | After (TW) |
|---|---|---|---|
| `InGameUISettings_FS` | 3 button tints | GDI/Nod blue, Scrin pink | GDI gold, Nod red, Scrin purple |
| `InGameUISettings_FS` | subtitle `TextColor` | cyan R0 G204 B255 | amber R255 G204 B0 |
| `MultiplayerColor:ColorRed` | 4 colours | blue R0 G0 B210 | red R210 G0 B0 |
| `MultiplayerColor:ColorGold` | 4 | blue R13 G190 B230 | gold R230 G190 B13 |
| `MultiplayerColor:ColorOrange` | 4 | blue R0 G125 B230 | orange R230 G125 B0 |
| `MultiplayerColor:ColorPurple` | 4 | R135 G25 B75 | purple R75 G25 B135 |
| `MultiplayerColor:ColorDeepPink` | 4 | R147 G20 B255 | R255 G20 B147 |
| `MultiplayerColor:ColorPink` | 4 | R238 G177 B250 | R250 G177 B238 |
| `MultiplayerColor:ColorGreen` | banner colour | R150 G250 B130 | R130 G250 B150 |
| `FXList:FX_TwilightNuclearBombHitBlue` | 1 FX colour | R240 G120 B120 | R120 G120 B240 |

Float colours (move/attack-move markers, captions, message colours, power-meter colours) are a different type and were not
swapped. The only small asymmetric one, `AttackMoveMarkerColor` 1,0,0, is a float and stays red.

Not changed: 11 vertex colours in 2 of the 2,475 recovered W3D meshes are asymmetric. That is negligible and not part of this
item. If a mesh ever shows a wrong-hued vertex tint, the same swap is the first thing to check.

## Fix

* `tools/fix_recovered_byte_colours.py --write` writes R/B-corrected copies of the eight affected recovered files to
  `_Build/source/kw-converted/bytecolour/`, registers them in `_Build/reports/source-conversion-map.json` (`compile_core.py`
  regenerates `Static.xml` from that map on every build, so editing `Static.xml` directly does not stick), and corrects
  the byte colours in `_Build/source/kw-converted/native_InGameUISettings_FS.xml`. The recovered files themselves are
  left as they were. They are the evidence, and the tool derives the values from them, so it is idempotent.
* `tools/convert_native_settings.py` re-applies the correction after it regenerates the converted UI settings, so a
  rerun cannot bring the blue back.
* `tools/validate_byte_colours.py` is now a pipeline step (after `validate_presentation.py`). It proves that every asymmetric
  byte colour in the staged stream equals TW's stored bytes. Optional: pass `<big> --tw <TW big> ...` to also read the TW BIGs. Run against 068 it
  fails 26 of 30. Red passes by coincidence, because its bytes also occur elsewhere in that payload.
* `tools/validate_c27.py` checks the build against 068 (see `FINAL_BUILD_069.md`).

## What the owner should look at in game (KW)

1. **GDI**: a support power (spell) button on the left and an ability button of a selected unit (for example a crawler's
   deploy/uplink buttons). The frame and detail should read gold, as in the TW addon, with no blue cast.
2. **Nod**: the same buttons should read red, with no blue cast.
3. **Scrin**: purple, not pink.
4. Skirmish setup: the player colours **Red, Gold and Orange** should now be red, gold and orange. In 068 they were blue
   shades if they came from the mod's list. Purple, Pink and Deep Pink also change slightly.
5. Subtitles or EVA captions that use the subtitle colour should be amber, as in TW.

If a button still shows blue after this, the next lead is the backdrop swirl cell of the power atlas (TW leaves it
empty). The decisive experiment: blank those three cells, as in TW, and compare.
