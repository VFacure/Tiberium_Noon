# Kane's Wrath: Zone Defender and Cyborg Decimator never spawn

2026-11-16. Fixed in KW `compile-ai-067` and, because TW had the same defect, TW `compile-112-060`. Nothing was played; the
owner must test in game.

## Symptom

After the crawler rework (065/066) the owner, playing Kane's Wrath, could queue the Zone Defender and the Cyborg Decimator
in the Barracks / Hand of Nod and in the Defensive Crawlers' infantry queue, but the unit never appeared. Before the rework
(064) the same units were built in the Defensive Crawler's vehicle (dropship) queue and did appear, with invalid exit
animations.

## Cause

A squad is a container (`HordeContain`) that spawns its soldiers from `InitialPayload`: `GDIZoneDefenderSquad` spawns four
`GDIZoneDefender`, `NODDecimatorSquad` spawns `NODDecimator`. An earlier change moved the **squads** from `ProductionQueueType="VEHICLE"`
to `"INFANTRY"`, but the **member** objects kept `VEHICLE`. Squad and members then disagree about which production queue
they belong to.

Evidence, from the source the build compiles (`_Build/source/kw-converted`) and from the compiled stream:

| | Squad queue | Member queue (compiled byte 324 in 066) |
|---|---|---|
| `GDIZoneDefenderSquad` → `GDIZoneDefender` | INFANTRY | **VEHICLE (3)** |
| `NODDecimatorSquad` → `NODDecimator` | INFANTRY | **VEHICLE (3)** |
| Zone Enforcer, Zone Lancer, Zone Trooper, Templar, Reaper, Enlightened, Fanatic, Rifle, … (40 squads) | INFANTRY | INFANTRY (2) |

Of the 42 INFANTRY-queue squads in the build, these two are the only ones whose members are not INFANTRY, and they are
exactly the two units the owner saw fail. In 064 squad and members were both VEHICLE (consistent), and the units appeared.

How the engine uses the member's queue is an inference, not traced in the executable: a produced squad's soldiers leave the
factory through the factory's exit for the member's own queue; a structure whose only exit for that squad is the infantry
one (Barracks, Hand of Nod, the crawler's infantry queue) has nothing to hand a VEHICLE soldier to, so no soldier comes
out and the empty squad never shows.

## Ruled out (KW)

* The TW two-image defect: the KW objects are single-image, queue byte 2 (065, 066, 067).
* The squad objects themselves: source compared field by field with the working Zone Enforcer / Zone Trooper / Templar
  squads; no field common to the four moved units is absent from all working infantry. `KindOf`, `UnitCategory`,
  `BuildCompletion APPEARS_AT_RALLY_POINT`, `HordeContain`, `LocomotorSet`, `CommandPoints`, the AI controller seed
  `OCLUpdate` (the working FSC infantry carry it too) all match.
* The commands: `Command_FSC_Construct_*` (Barracks / Hand of Nod) and the stock-named `Command_Construct*` (crawlers) are
  `UNIT_BUILD`, byte-identical to the working Zone Enforcer / Templar commands, and reference exactly the unit.
* Assembly: the four objects and the members in the deployed stream are byte-identical to the compiled core; every
  reference of the units and members resolves (mod stream or stock catalogue).
* Owner logs: `KWEngine.log` of the 16:41 session shows no error; KWEngine touches no production or squad path.

## Fix

`tools/fix_squad_member_queue_c25.py --apply`: `ProductionQueueType` `VEHICLE` → `INFANTRY` on `GDIZoneDefender` and
`NODDecimator` (`_Build/source/kw-converted/render_GameObject_*.xml`, byte-preserving, one attribute each). The reviewed
change is recorded in `reports/spawn-fix-c25-approved-fields.json`, which `validate_gameplay_source_parity.py` now reads
(same pattern as the earlier list). Costs, build times, uplink gates, prerequisites and descriptions are unchanged; the
descriptions do not mention queues, so they stay true.

TW: the same two native member objects carried byte 324 = 3 in the deployed 059 stream. `compile-112-060`
(`_AddonBuild/tools/build_spawn_060.py`, `package_spawn_060.py`, `verify_spawn_060.py`, `deploy_spawn_060.py`) patches those
two bytes to 2; nothing else differs from 059.

## Falcon Commando and Cyborg Obliterator

They are single units (no squad, no members) and already INFANTRY in KW. Nothing in the data distinguishes them from the
working Commando. The owner reported only the Zone Defender and Decimator as tested; test the two others as well.

## Verified (static)

`tools/validate_c25_spawn.py compile-ai-067-core compile-ai-066-core` (report `reports/c25-spawn-validation.json`): only the
two members changed versus 066, each only at the queue byte (3 → 2); all four units and both members INFANTRY and
single-image in the deployed stream; every reference resolves; each unit has construct commands that build exactly it,
listed in the Barracks / Hand of Nod (main and PVE) and in the player and AI Defensive Crawler sets, which have INFANTRY
production; every INFANTRY squad has INFANTRY members; the 32 AI opening plans are byte-identical to 066 (FR_OpeningCrawler
orders, no NODDropZone). All validators of `Rebuild_Tiberium_Noon.py` passed.

## Owner test

1. Kane's Wrath, Tiberium Noon: build a Zone Defender squad from the Barracks and a Cyborg Decimator from the Hand of
   Nod (research the faction's Infantry Uplink at a Defensive Crawler first). Each should walk out.
2. Same from a deployed Defensive Crawler's infantry queue; check the exit animation.
3. Falcon Commando and Cyborg Obliterator from both producers.
4. The same in Tiberium Wars (TW Firestorm reference 060).

If the units still do not appear, the cheapest decisive experiment is `KWEngine.ini` `[Engine] Enabled=0` (rules the engine
hooks in or out), then a squad with a stock member (e.g. temporarily `InitialPayload Name="GDIZoneTrooper"`) to separate the
squad from its member.

Rollback: KW copy `_Build/ai-candidates/compile-ai-066.big` over the installed BIG; TW copy
`_AddonBuild/ai-candidates/compile-112-059.big`.
