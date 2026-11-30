# Maps in the KW edition

**Result: the KW edition does not prefix map names and does not hide or remove any stock map. Nothing to change.**
This is the KW mirror of earlier work (TW, where Firestorm had prefixed names with `[FS]` and dropped stock maps). The KW edition never inherited that.

Proof: `python tools/validate_maps.py` (report `reports/maps-validation.json`), ALL PASS on the shipped `build/Tiberium_Noon.big` (0.1.12, `compile-noon-014`).

## Where the skirmish list comes from

Kane's Wrath builds its official map list from the stock **MapMetaData** streams: `data/mapmetadata` in `Meta/1.0/maps.big`, the 1.1 and 1.2
patches, and the bonus maps (`BonusContent/BonusMaps.big`). The list shows each map's name from the `MAP:` strings. The user map cache
(`%APPDATA%/Command & Conquer 3 Kane's Wrath/Maps/MapCache.ini`) lists only user maps. On this machine that is just `!RemoveZoomLimits`.

## What the KW edition ships

| Check | Stock KW | KW edition |
|---|---|---|
| Map metadata (the official map list) | 3 MapMetaData streams | **none**: no MapMetaData asset in `static_mod`, no metadata file in the archive, so the stock list is used unchanged |
| Map folders | 86 (38 `map_mp_*` skirmish maps, 31 Global Conquest battle maps `bamap_*`/`eamap_*`, 13 campaign `cm_*`, the tutorial, 4 meta-game worlds) | 14 folders, all overrides of stock folders: the 13 campaign maps and `map_sp_tutorial_pc` (campaign data). No skirmish map is added, renamed or removed |
| Map names (`MAP:` strings) | 93 | all 93 present and **unchanged** in the built `cnc3.csf`; 38 extra labels are TW campaign mission names (not in the skirmish list) |
| Name tags (`[FS]`, `[TR]` ...) | none | none in any string of the build |

The stock skirmish maps (all 38 `map_mp_*`) therefore show in the KW edition exactly as in stock Kane's Wrath, with their stock names. This
includes the TW-era maps Kane's Wrath carries, such as the Tournament maps. **Live check (owner):** the skirmish map list looks the same as stock KW.
