# Main menu revert (0.1.1)

Tiberium Noon TW shows the stock Tiberium Wars main menu screen and its stock background. The custom main menu and its
background map came from the Firestorm base archive; 0.1.1 no longer ships them.

## What was found

Every main menu related path in the merged archive of 0.1.0 (7,332 entries), and where it came from:

| Path | Entries | Source | Stock file it shadows | 0.1.1 |
|---|---|---|---|---|
| `data/aptui/mainmenu.{bin,imp,manifest,relo,version}` | 5 | base | `data/aptui/mainmenu.*` in the game's `Core/1.0/Apt.big` (`.version` also in patch5 and patch7) | **removed**, stock takes over |
| `data/maps/official/fs_mainmenu_shellmap/*` (`.map`, `.tga`, `map.version`, `map.xml`, `map_12.{bin,imp,manifest,relo}`, `overrides.xml`) | 9 | base | none (new map, not a stock path) | **removed** |
| `data/ini/gamedata.ini` lines `ShellMapName` and `MapName` | 1 entry, 2 lines | base | `data/ini/gamedata.ini` in `Core/1.0/Misc.big`, unchanged through patch9 | **repointed**: `Maps\ShellMap1\ShellMap1.map` and `Assault.map`, the values in the stock file |
| `data/mapmetadata.bin` (a `FS_MainMenu_Shellmap` map description) | 1 | base | stock `mapmetadata` | kept, see below |
| `data/aptui/shellbuttons.*`, `data/aptui/shellcontent.*` | 10 | base | `Core/1.0/Apt.big` | kept, see below |
| `data/aptui/options.bin`, `data/aptui/timeline.bin` (mention `ShellMap`) | 2 | base | `Core/1.0/Apt.big` | kept, see below |
| `data/mod.manifest`, `data/mod_l.manifest`: `AudioEvent:Gui_ShellMapMouseOver_FS` | stream | data build | none | kept, see below |
| `data/mod.str` version label | 1 | data build | stock `mod.str` | kept |

The 14 removed entries are all base-only paths: the data build (`compile-112-064`) holds none of them, so nothing it
ships changes.

The stock shell map is set in the stock `gamedata.ini` (read from `patch9.big`, RefPack decoded): `ShellMapName =
Maps\ShellMap1\ShellMap1.map`, `MapName = Assault.map`. The Firestorm `gamedata.ini` differs from the stock one in many
other lines (gameplay and engine settings), so it stays; only these two lines return to the stock values.

## What was kept, and why

- **`mapmetadata.bin`**: one file for every map's description, shared with the skirmish and mission lists. It carries
  the `FS_MainMenu_Shellmap` description among many others. Rewriting it is outside the main menu screen; the game does
  not list a shell map and the map file is no longer shipped, so the entry is unused.
- **`shellbuttons.*`, `shellcontent.*`, `options.*`, `timeline.*`**: shared windows (the button strip, the content frames,
  the options and the timeline screens), used by more than the main menu. They are outside the scope.
- **`Gui_ShellMapMouseOver_FS` audio event**: lives in the compiled data stream, which is byte-identical to the data
  build. It is only referenced by the removed menu; an unused audio event is harmless.
- **Version label**: it lives in `data/mod.str` and is shown as the mod name. It does not depend on the custom menu,
  so it stays (`Tiberium Noon V0.1.1`). Whether the stock main menu screen itself shows it needs the live test.

## Equivalence

`python tools/verify_merge.py` proves against the two inputs that the only differences from the previous layout are
the 14 dropped paths, the version label in `data/mod.str`, and the two shell map lines in `data/ini/gamedata.ini`.
The 0.1.0 build (sha256 `e715bd4d...`) is the baseline; a diff of the two build reports lists the same 14 removals
and the two changed entries, nothing else.

## 0.1.2: the rest of the revert

The live test of 0.1.1 showed a menu that still looked like Firestorm: the Firestorm logo and a dark world-map
background. A boot of the stock game (no mod) and of 0.1.1, side by side, shows what is **stock** and what is not:

| On screen | Stock Tiberium Wars (Kane Edition) | 0.1.1 | Cause | 0.1.2 |
|---|---|---|---|---|
| Blue planet, TUTORIAL / CAMPAIGN / SKIRMISH / MULTIPLAYER / PROFILES / OPTIONS / QUIT, teal buttons, hexagon frames, ruler strip | yes | same | **stock look**, nothing to revert (stock TW does have a Tutorial button) | unchanged |
| Logo | `COMMAND & CONQUER 3 TIBERIUM WARS KANE EDITION` | `COMMAND & CONQUER FIRESTORM` | The 064 data stream redefines the stock images `OnDemandTextureImage:MainMenuLogo`, `:MainMenuLogoKane`, `:DemoMainMenuCnc3Logo` (same ids as stock) and points all three at the Firestorm-only texture `OnDemandTexture:FS_MainMenu` | the four assets are removed from the stream (`compile-112-065`), so the stock definitions apply |
| Background | animated video of a collapsed bridge in a storm | black, faint world map | The base `data/ini/video.ini` has `Video MainMenu` / `Filename = NONE` (stock: `Filename = MainMenu`) | that one line is restored in the merged file |

What was tried and found irrelevant: leaving `data/aptui/shellcontent.*` out changed nothing on screen (tried as an experiment with an
otherwise identical build), so `shellbuttons.*`, `shellcontent.*`, `guifx.*`,
`popupfactionlogo.*`, `options.*`, `timeline.*` and every other aptui window stay as before; none of them draws the
Firestorm look on this screen. No HUD, loading screen, cameo, unit art, music or gameplay data was touched.

`data/ini/video.ini` otherwise differs from the stock file in two ways the owner did not ask to change and that are not
the main menu: the EA logo movie is skipped (`EALogoMovie` lines commented out) and trailing whitespace. They stay.

### How the stream was changed

`_Build/tools/build_menu_065.py` takes the 064 `data/mod.manifest`, removes the four assets above (nothing else
references `FS_MainMenu`; the three images exist unchanged in the stock stream), checks every remaining asset is
byte-identical, regenerates the low-detail alias `data/mod_l.*` with the 055 recipe, and packs `compile-112-065.big` as the
064 archive with `data/mod.*` and `data/mod_l.*` replaced (every other entry copied byte for byte; report
`_Build/reports/build-menu-065.json`). The merged archive is then built as before.

### Proof and live check

- `python tools/verify_merge.py`: 24 checks passed on 0.1.2 (the current `reports/verify-merge-0.1.3.json` repeats them and adds the balance checks), among them: 065 holds exactly the entries
  of 064 with only `data/mod.*` and `data/mod_l.*` different; its stream is the 064 stream minus the four named assets,
  same names and hashes for the rest; `video.ini` differs from the base only by the main menu video line; the 064
  gameplay validators still pass.
- Live: the installed 0.1.2 (hash equal to the build) boots to the stock logo and the stock background video.
  Screenshots in `reports/live-0.1.2/`: `main-menu-stock.png` (no mod), `main-menu-0.1.1-before.png`,
  `main-menu-0.1.2.png` (from `build/`) and `main-menu-0.1.2-installed.png` (from the Documents mod folder). The background
  video fades in and out, so two frames of it differ.
