# Tiberium Noon

**Firestorm and Tiberium Resonance, together, for both Command & Conquer 3 games.**

Tiberium Noon is a cross-game mixed fork of the Firestorm and Tiberium Resonance mods. It brings Firestorm's expanded
armies, subfactions and Firestorm-look HUD together with Resonance's crawlers and reworks, balanced as one mod. It
comes in two editions: one for *Command & Conquer 3: Tiberium Wars* and one for *Command & Conquer 3: Kane's Wrath*.

## Features

**Kane's Wrath edition**
- All six subfactions are playable: Steel Talons, ZOCOM, Black Hand, Marked of Kane, Reaper-17 and Traveler-59. Each
  has its own roster, spells, crawlers and skirmish AI, and each of the nine sides has a themed uplink upgrade.
- Crawlers whose queues follow War Factory order. The AI fields crawlers too, and in campaign you pick your free
  crawler whenever you like.
- Six Firestorm spells restored, and Zone Lancer and Zone Enforcer Jump Jets.
- A skirmish AI that no longer over-builds epic units. The five stock personalities carry the Firestorm reworks.
- KW's stock main menu, with the Firestorm HUD in game.

**Tiberium Wars edition**
- One archive with stock menus. Map names carry no prefix, and every stock map is listed.
- Firestorm balance and spells, with Zone Lancers and Zone Enforcers that jump, and Combat Support Airfields.
- Resonance crawlers, which the AI also builds.
- A skirmish-start crash is fixed.

**Both editions**
- The same Tiberium Silo and Growth Accelerator balance.
- Fixed formation-move ghosts: they no longer draw as a large house-coloured sheet.

The full lists are in [`KW/CHANGELOG.md`](KW/CHANGELOG.md) and [`TW/CHANGELOG.md`](TW/CHANGELOG.md).

## Install

Download the files for your game from the [Releases](https://github.com/VFacure/Tiberium_Noon/releases) page. You
can check them against `SHA256SUMS`.

**Kane's Wrath (patched to 1.02)**
1. Create `Documents\Command & Conquer 3 Kane's Wrath\Mods\Tiberium_Noon\`.
2. Put `Tiberium_Noon_KW.big` and `Tiberium_Noon_KW.skudef` in it, renamed to `Tiberium_Noon.big` and `Tiberium Noon_1.0.skudef`
   (the launcher reads the skudef name as *name_version*, so keep the space and the version).
3. Start Kane's Wrath, open the mod launcher and choose Tiberium Noon.

**Tiberium Wars (patched to 1.09)**
1. The archive is over 2 GiB, so it comes in two parts. Join them in order (Windows command prompt):
   `copy /b Tiberium_Noon_TW.big.part001 + Tiberium_Noon_TW.big.part002 Tiberium_Noon.big`
2. Create `Documents\Command & Conquer 3 Tiberium Wars\Mods\Tiberium_Noon\`.
3. Put `Tiberium_Noon.big` in it, and `Tiberium_Noon_TW.skudef` renamed to `Tiberium Noon_1.0.2.skudef`
   (keep the space and the version: the launcher shows that name as the mod's name and version).
4. Start Tiberium Wars and choose the mod under Game Browser, then Mods.

To uninstall, delete the `Tiberium_Noon` folder.

Both editions are data only: no DLL or engine patch is needed, and no file hash of the game is checked. In Kane's
Wrath, the optional KWEngine adds one display fix, the research clock on buildings that also train units (see
[`KW/README.md`](KW/README.md)).

## Credits

Tiberium Noon is built on the work of the **Firestorm** team and the **Tiberium Resonance** authors. Their mods
are the heart of this one, and our thanks go to them. The game and its assets belong to **Electronic Arts**,
which allows them to be used for modding. Tiberium Noon is a free, non-commercial mod. See [CREDITS.md](CREDITS.md)
for the full credits and the licences of third-party tools.

## For modders

This repository holds two editions. They are separate projects, each with its own sources, build pipeline, docs,
tests and version:

| Folder | Edition | Game |
|---|---|---|
| [`KW/`](KW/) | Kane's Wrath edition | standalone `Tiberium_Noon.big` on stock KW 1.2 |
| [`TW/`](TW/) | Tiberium Wars edition | Tiberium Wars 1.09 |

Read each edition's `README.md` and `BUILDING.md` before you change it. A stable release carries the files of both
editions. Each edition's `RELEASE_FILES.md` lists exactly which files that edition puts in a release.

The repository holds sources, tools and docs only. Built `.big` files, compiled streams and third-party binary media
are not in git.
