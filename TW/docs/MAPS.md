# Skirmish maps (TW)

Since 0.1.14 and corrected in 0.1.15 the skirmish list shows the vanilla-exclusive stock Tiberium Wars maps next to the Firestorm ones, and no map name carries the `[FS]` prefix or an ` (FS)` suffix.

## What was wrong

The Firestorm base archive ships `data/mapmetadata.*`, the stream that lists the skirmish maps. The stock game ships a stream with the same path (`MP/1.9/patch9.big`, asset `MapMetaData:Multiplayer`), so the game read Firestorm's copy and never the stock one. Firestorm's copy (`MapMetaData:TheMapCache`) lists its own maps and the campaign maps only, with display names written out as `[FS] <name>`. Nothing was deleted: the 25 stock skirmish map files are still in the game folder, they were just not on the list.

## What the build does

`tools/map_metadata.py`, called by `Rebuild_Tiberium_Noon.py`, rewrites that stream in place:

1. every `[FS] <name>` becomes `<name>` (same string length, the freed five bytes are NUL). Map ids, folders and map files are unchanged. No suffix: a Firestorm map that revamps a stock map keeps the plain name. There are no `[FS]` strings in `mod.str` or in any language file.
2. the stock asset `MapMetaData:Multiplayer` is appended to the stream as one more asset, **without the 13 stock maps Firestorm revamped** (their records are cut out of the fixed-size record array, the string pool is untouched). Its bytes are read from the game folder at build time (`TN_TW_GAME`), checked against pinned SHA-256 values and not stored in this repository. The five Kane's Wrath maps stay in the stock `mapmetadata_kanemultiplayer` stream, which Noon does not override.

Checked offline by `python tools/validate_maps.py` (`reports/validate-maps.json`): no `[FS]`, no `(FS)`, no listed stock map matching a Firestorm map, every other stock map listed with its map file present, every Firestorm map folder listed, no two skirmish names equal. **Not tested in the game** (the owner tests live).

## Stock maps left out: Firestorm has a revamp (13)

How the pairing was found: the stock map and the Firestorm map have the same player count and (nearly) the same start positions and size in the map metadata. "Start distance" is the mean distance from each stock start position to the nearest Firestorm one, as a share of the map's larger side (0.000 = identical positions). The `.map` files are compressed, so their bytes cannot be compared. Pairs from the owner's name-based list are marked N; the two weakest layout matches (Bender, Chuck1 4-player) are judgement calls: to bring one back, delete its line from `STOCK_REVAMPED` in `tools/map_metadata.py` and rebuild.

| Stock map | Stock name | Firestorm revamp | Players | Stock size | Firestorm size | Start distance |
|---|---|---|---|---|---|---|
| `MAP_MP_2_BASS1` | Tournament Dustbowl | `FS_Tournament_Dustbowl` (Tournament Dustbowl) | 2 | 410x510 | 390x490 | 0.005 |
| `MAP_MP_2_BLACK2` | Tournament Arena | `FS_Tournament_Arena` (Tournament Arena) | 2 | 500x400 | 500x400 | 0.000 |
| `MAP_MP_2_BLACK5` | Small Town USA | `FS_Smashed_Town_USA` (Smashed Town USA) | 2 | 360x360 | 360x360 | 0.000 |
| `MAP_MP_2_BLACK9` | Pipeline Problems | `FS_Pipeline_Nightmares` (Pipeline Nightmares) | 2 | 360x540 | 360x540 | 0.000 |
| `MAP_MP_2_BLACK7` | Tournament Tower | `FS_Tournament_Tower` (Tournament Tower) | 2 | 500x350 | 440x290 | 0.000 |
| `MAP_MP_3_BLACK1` | Unfair Advantage | `FS_Unfair_Advantage` (Unfair Advantage) | 3 | 360x510 | 360x510 | 0.000 |
| `MAP_MP_4_BENDER` | The Battle for Middle Egypt | `FS_Unfriendly_Skies` (Unfriendly Skies) | 4 | 560x560 | 540x540 | 0.036 |
| `MAP_MP_4_BLACK6` | Backwater Brawl | `FS_Backwater_Brawl` (Backwater Brawl) | 4 | 410x410 | 410x410 | 0.000 |
| `MAP_MP_4_RAO` | Redzone Rampage | `FS_Redzone_Rampage` (Redzone Rampage) | 4 | 340x340 | 340x340 | 0.000 |
| `MAP_MP_8_BASS` | The Rocktagon | `FS_The_Rocktagon` (The Rocktagon) | 8 | 750x750 | 750x750 | 0.000 |
| `MAP_MP_2_WILL1` | Tournament Rift | `FS_Infested_Rift` (Infested Rift) | 2 | 568x430 | 568x430 | 0.000 |
| `MAP_MP_2_CHUCK1` | Tournament Coastline | `FS_Tournament_Coastline` (Tournament Coastline) | 2 | 610x435 | 490x415 | 0.190 N |
| `MAP_MP_4_CHUCK1` | Coastline Chaos | `FS_Jaded_Serenity` (Jaded Serenity) | 4 | 610x435 | 610x440 | 0.059 |

The Firestorm names have no suffix. `MAP_MP_2_CHUCK1` (Tournament Coastline) was paired by name (the layouts differ).

## Vanilla-exclusive stock maps listed (12)

| Map id | Display name |
|---|---|
| `MAP_MP_2_BLACK3` | Barstow Badlands |
| `MAP_MP_2_BLACK10` | Deadly Sertão |
| `MAP_MP_2_SIMON` | Riverside Rumble |
| `MAP_MP_2_BLACK6` | Black's Big Battle |
| `MAP_MP_3_BLACK2` | Triple Threat |
| `MAP_MP_4_BASS` | Downtown Dustbowl |
| `MAP_MP_4_BLACK1` | Crater of Carnage |
| `MAP_MP_6_Hayes` | Dead Six |
| `MAP_MP_6_BLACK2` | Six Shooter Showdown |
| `MAP_MP_8_BLACK1` | Bordertown Beatdown |
| `MAP_MP_2_BLACK12` | Schlachtfeld Stuttgart |
| `MAP_MP_4_CHUCK2` | Wrecktropolis |

Stock Kane's Wrath maps listed by the game itself (never hidden): Tournament Desert Redux (`map_mp_2_black1`), Ground Zero (`map_mp_2_black4`), Tiber River Valley (`map_mp_2_black8`), Frontier Fracas (`map_mp_4_ssmith_01`), Tiberium Gardens III (`map_mp_5_black1`).

## Firestorm maps (76)

| Map id | Display name |
|---|---|
| `FS_A_Path_Beyond` | A Path Beyond |
| `FS_All_That_Glitters` | All That Glitters |
| `FS_Animosity` | Animosity |
| `FS_Asteroid_Outpost` | Asteroid Outpost |
| `FS_Backwater_Brawl` | Backwater Brawl |
| `FS_Battlebase` | Battlebase |
| `FS_Beachhead_II` | Beachhead II |
| `FS_BlueZone_Battle` | BlueZone Battle |
| `FS_Brimstone_Flower` | Brimstone Flower |
| `FS_Chained_Lakes` | Chained Lakes |
| `FS_Cityscape_II` | Cityscape II |
| `FS_Cityside` | Cityside |
| `FS_Desert_Storm` | Desert Storm |
| `FS_Devils_Tongue` | Devils Tongue |
| `FS_Dire_Retribution` | Dire Retribution |
| `FS_Divided_Haven` | Divided Haven |
| `FS_Downtown_Breakdown` | Downtown Breakdown |
| `FS_Dunes` | Dunes |
| `FS_Electromagnetic` | Electromagnetic |
| `FS_Fields_Of_Fury` | Fields of Fury |
| `FS_Fields_Of_Isis` | Fields of Isis |
| `FS_Forest_Fires` | Forest Fires |
| `FS_Forgotten_Forest` | Forgotten Forest |
| `FS_Forsaken_Sands_Of_Tiberium` | Forsaken Sands Of Tiberium |
| `FS_Ghost_Town` | Ghost Town |
| `FS_Grassy_Knoll` | Grassy Knoll |
| `FS_Hostile_Dawn` | Hostile Dawn |
| `FS_Hurricane_Lands` | Hurricane Lands |
| `FS_Ice_Age` | Ice Age |
| `FS_Infested_Rift` | Infested Rift |
| `FS_Jaded_Serenity` | Jaded Serenity |
| `FS_Lacuna_River` | Lacuna River |
| `FS_Marauders` | Marauders |
| `FS_Mountain_Pass` | Mountain Pass |
| `FS_Mountain_Ridge` | Moutain Ridge |
| `FS_Mutant_City` | Mutant City |
| `FS_Night_Of_The_Mutants` | Night of the Mutants |
| `FS_NODs_Gardens` | Nod's Gardens |
| `FS_Pipeline_Nightmares` | Pipeline Nightmares |
| `FS_Pockets_II` | Pockets II |
| `FS_Redzone_Chaos` | RedZone Chaos |
| `FS_Redzone_Dustbowl` | Redzone Dustbowl |
| `FS_Redzone_Rampage` | Redzone Rampage |
| `FS_Redzone_Simulation` | Redzone Simulation |
| `FS_River_Oasis` | River Oasis |
| `FS_Scorpion_Canyon` | Scorpion Canyon |
| `FS_Smashed_Decision` | Smashed Decision |
| `FS_Smashed_Town_USA` | Smashed Town USA |
| `FS_Snowplow` | Snow Plow |
| `FS_Snowy_Tower_Defense` | Snowy Tower Defense |
| `FS_The_Pit` | The Pit |
| `FS_The_Rocktagon` | The Rocktagon |
| `FS_Tiberian_Gardens_V` | Tiberium Gardens V |
| `FS_Tiberian_Gardens_VI` | Tiberian Gardens VI |
| `FS_Tiberian_Gardens_VIII` | Tiberian Gardens VIII |
| `FS_Tiberian_Twilight` | Tiberian Twilight |
| `FS_Tournament_Airstrip` | Tournament Airstrip |
| `FS_Tournament_Arena` | Tournament Arena |
| `FS_Tournament_Arena_2v2` | Tournament Arena (2v2) |
| `FS_Tournament_Badlands` | Tournament Badlands |
| `FS_Tournament_Coastline` | Tournament Coastline |
| `FS_Tournament_Dustbowl` | Tournament Dustbowl |
| `FS_Tournament_Odyssey` | Tournament Odyssey |
| `FS_Tournament_Stadium` | Tournament Stadium |
| `FS_Tournament_Tower` | Tournament Tower |
| `FS_Tournament_Tundra` | Tournament Tundra |
| `FS_Tournament_Underground` | Tournament Underground |
| `FS_Tunnel_Turmoil` | Tunnel Turmoil |
| `FS_Twisted_Arena` | Twisted Arena |
| `FS_Twisted_Tunnels` | Twisted Tunnels |
| `FS_Unfair_Advantage` | Unfair Advantage |
| `FS_Unfair_Advantage_2v3` | Unfair Advantage (2v3) |
| `FS_Unfriendly_Skies` | Unfriendly Skies |
| `FS_Volcano_Valley` | Volcano Valley |
| `FS_Wasteland_Dam` | Wasteland Dam |
| `FS_YellowZone_Carnage` | YellowZone Carnage |
