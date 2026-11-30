# Global Conquest: subfaction armies outside the map edge

2026-11-17. **No root cause established; no build shipped.** Compile-ai-072 stays the current build. This note records
what was examined, what is proven, what is ruled out, and the one live test that will decide the question.

## Owner's report

In Kane's Wrath Global Conquest real-time battles, only the six subfactions (Steel Talons, ZOCOM, Black Hand, Marked of
Kane, Reaper-17, Traveler-59) spawn outside the map edges, so they cannot be destroyed and the battle cannot be won. The
owner suspects broken subfaction spawn coordinates. (A separate VICTORY-button DLL is the owner's workaround.)

## How the engine places a Global Conquest army (KW 1.2 `cnc3ep1.dat`, static disassembly)

| Step | Address | What it does |
|---|---|---|
| Battle slot setup | `0x5e4726` | One record per participating army (stride `0x90`). Start slot = participant field `+0x10` (`0x592ca2`); base handle stored at record `+0x28`; PlayerTemplate resolved by faction-name hash, else by the Side of the first strike-force unit, else a default (`0x572df0`, plain hash match, no `PlayableSide` filter). |
| Map choice | `0x5e4ac2`→`0x5ab82a` | Map drawn from the zone's `Group<N>Player` list, N = army count, **+1 when a base is in the battle**. |
| Army loop | `0x5c1651` | For each army: spawn its units as a formation (`0x5b69b4`), then `0x59324d`. An army that defends a base (record `+0x28` ≠ 0) has its units placed at `Player_{armyCount+1}_Start`; the base itself goes to its own slot. |
| Formation | `0x5b69b4` | Creates each unit (`0x59da85`, side-agnostic), picks `1Wide`…`8Wide` by √count, centres it with `0x59d671`. |
| Start lookup | `0x59d671`→`0x593ab2` | Reads `Player_N_Start` / `Player_N_Start_Rally`. **If the waypoint does not exist, the return value is ignored and the formation is centred on world (0,0,0).** |
| Base layout | `0x5ab0fb`, `0x596e8c` | Base maps (`01_PP` present): structures go to KindOf-named waypoints (`%02d_PP`, `%02d_Refinery`, `%02d_WarFactory`, `%02d_Barracks`, `%02d_AirField`, `%02d_Tech`, `%02d_Defenses`, …); a structure with no waypoint is skipped, not misplaced. Other maps: base built around `Player_{slot+1}_Start`. |

World (0,0) is a corner of the terrain **inside the non-playable border** (border 30–50 cells, 300–500 world units), i.e.
"outside the edge of the map" and unreachable. That fallback reproduces the reported symptom exactly. Nothing in this
path branches on the side: subfaction and main-faction armies go through identical code.

## What was checked and ruled out

* **Start waypoints of the stock GC maps.** Every map in every stock `MetaGameMapZoneData` group has
  `Player_1_Start` … `Player_N_Start` for its group size N (2: 22 maps, 3: 18, 4: 3), and all 241 starts lie inside the
  terrain (`reports/kw-mode-map-audit.json`). The (0,0) fallback therefore cannot fire on stock maps with the stock zone
  lists, for any faction. Tiberium Noon does not edit maps or zone lists.
* **PlayerTemplates.** Ours differ from stock only in `PlayableSide` (No for subfactions, the "selection killed"
  mechanism), `StartingBuilding` (the same Firestorm deployment beacon as their main faction), `InitialUpgrades` (own
  faction upgrade plus `Upgrade_AnyFaction` and the main-faction upgrade), colours and money caps. No `StartingUnit` or
  `StartingUnitOffset` exists in stock or ours. The engine's template lookup does not consult `PlayableSide`.
* **Strike-force data.** Subfaction GC armies still use the stock `<Subfaction>_SFBuildTemplate` (main factions use our
  `StrategicRecruitment.xml`). Of the 116 subfaction strike-force entries, 115 have a definition in the build sources;
  `MOKCyborgInfantrySquad` has none there (it may resolve from the stock stream). A template the engine cannot find is
  skipped by the unit creator (`0x59da85` returns null), so it cannot be misplaced. Formation width/depth match the
  main-faction counterparts; geometry is present.
* **Army definitions.** The six subfaction `ArmyDefinition` aliases (`CampaignArmyAliases.xml`) are included through
  `ModeDefinitions.xml`.
* **Helpers created at the spellbook** (free-choice, supply, bootstrap) and the AI crawler controllers are all
  `IGNORE_FOR_VICTORY`; they cannot hold a battle open.
* **Map-edge creation in recovered subfaction objects.** 21 `CREATE_AT_EDGE_*` OCL special powers exist (bombing runs,
  Bloodhound/Hunter-Killer/Airborne call-ins, Red Shadow, mines, Overlord's Wrath). They are stock support powers fired on
  demand, not at battle start, and most of their host structures are replaced by Firestorm aliases in our build.

## A difference found on the way (not the cause, not changed)

The six subfaction MCV aliases (`SteelTalonsMCV`, …) were generated from the TW Firestorm MCV and carry an older AI seed
(`ObjectCreationUpgrade ModuleTag_FR_AIControllerSeed`) instead of the AI auto-deploy chain the three main MCVs have
(`ModuleTag_FR_AIStart*`, from `OpeningCrawler042.xml`). A subfaction AI that brings an MCV into a GC battle may therefore
not unpack it the way a main-faction AI does. This affects AI behaviour, not position, and was left alone because the item
forbids speculative edits.

## Owner test that decides it

1. In the stuck battle, note the **map name** on the loading screen, whether the battle involved a **base**, and how many
   armies took part.
2. Zoom fully out (Zoom Limit Remover) and look past the playable boundary at the four corners. If the enemy army sits in a
   tight block at one corner, it is the engine's missing-waypoint fallback above: send the map name and the line from the
   game's map list, and the missing waypoint can be checked and added to that map (or the map removed from the zone list).
   If instead the enemy is strung along an edge, or arrives later from the edge, it is something created during the
   battle, and the screenshot will show which units.
3. Fight the same kind of GC battle against the same subfaction with the mod **off** (stock KW). If stock does it too, the
   fault is engine/map-side and not Tiberium Noon's.

## Verified statically

Disassembly of the addresses above in KW 1.2 (`RetailExe/1.2/cnc3ep1.dat`), the stock zone and
strike-force data in `_Build/stock-mode-assets`, the map waypoint audit, and the build sources. Nothing was played; no
build, deployment or release changed.
