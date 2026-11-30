# Zone Defender and Cyborg Decimator appear, then vanish at once

2026-11-16. Fixed in KW `compile-ai-068` and TW `compile-112-061`. Nothing was played; the owner must test in game.

## Symptom

After earlier work (KW 067, TW 060) the owner built the Zone Defender and the Cyborg Decimator in both games: the squad now
spawned, and was removed the same moment. No other unit did this.

## Cause: the squad exit check in `scripts.lua` (both ports)

The mod's Lua (`data/scripts/scripts.lua`, from Resonance; TW and KW carry the same table) has an anti-exploit check for
squads. Squads using the `GenericSquadFunctions`, `GenericGroundSquadFunctions` or `GenericGroundAttackingSquadFunctions`
event lists call:

* `OnAppearingAtFactory` → `OnSquadAppearingAtBarracks`: store the frame;
* `OnLeavingFactory` → `OnSquadExitingBarracks`: if fewer than `SquadLookupTable(squad)` frames have passed,
  `ExecuteAction("NAMED_DELETE", self)`.

The threshold is the member count times a per-factory rate. Every Barracks / Hand of Nod squad uses `delay1` (one frame
per member): Rifle 6/6, Missile 2/2, Grenadier 4/4, Sniper 2/2, Medic 3/3, Zone Trooper 4/4, Zone Raider 4/4, Militant 7/7,
Rocket 2/2, Black Hand 6/6, Cyborg 3/3, Pummeler 3/3 (the number is the source `InitialPayload` count). Two GDI/Nod squads
did not:

| Squad (hash in the table) | Members | Threshold | Rate |
|---|---:|---:|---|
| `GDIZoneDefenderSquad` (`FCFB2118`) | 4 | 4 × `delay5` = **20** | dropship / special factory |
| `NODDecimatorSquad` (`BF15A95E`) | 2 | 2 × `delay5` = **10** | dropship / special factory |

These are the units that came from the dropship (the Defensive Crawler's vehicle queue) until the crawler rework. Built
in an infantry queue they leave after about one frame per member, below 20 / 10, and the script deletes them as they
exit. Before earlier work the units never appeared at all (their members said VEHICLE), so this check was hidden behind that
defect; once earlier work let them out, the check removed them. That is the "spawn then instantly despawn" the owner saw.

Why only these two: the Zone Enforcer, Zone Lancer, Templar and Reaper squads are `FSC_` copies that do not use the squad
event lists (verified in the source), so they are never checked. The Falcon Commando and Cyborg Obliterator are single
units, not squads. No other GDI or Nod squad has a `delay5` threshold (checked by the validators). The engine logs
(`KWEngine.log` 19:27, `TWEngine.log` 19:29) show nothing, as expected for a scripted delete.

## Fix

`tools/fix_squad_exit_delay_c26.py` sets the two thresholds to the barracks rate, `4 * delay1` and `2 * delay1`. That is
2 bytes in `_Build/source/data/scripts/scripts.lua` and in the staged `_Build/candidate/data/scripts/scripts.lua`, the
merged KW + Firestorm script that is packaged. TW uses the same tool on its source and on the 060 entry. The anti-exploit
check stays active for both squads.

## Also in this build: commandos last (owner's request, the earlier part 2)

The infantry buttons of the Barracks and Hand of Nod (main and PVE) and of the Defensive Crawlers (player and AI) now end
with the commandos. The other infantry keep their order, and every non-infantry button keeps its slot
(`tools/reorder_infantry_c26.py`; the slot tables are in `reports/c26-infantry-order-kw.json` and in
`Tiberium_Noon_TW/_Balance/crawler-rework/FINAL_BUILDS.md`).

* GDI: … Zone Enforcers, Zone Defenders, Zone Lancers, Zone Commando (`GDICommando`), Falcon Commando (`GDICommando_EA`).
* Nod: … Templar, Cyborg Decimator, Cyborg Obliterator, Cobra Commando (`NODCommando`).

The reviewed queue overrides (`reports/command-queue-overrides-057.json`) carry the new order for the six sets that have
frozen TW references.

## Verified (static)

* KW `compile-ai-068` (SHA-256 `a60cf8bb...06d0`): `tools/validate_c26.py` 23/23 pass (only the eight command sets
  changed versus 067, each a pure reorder; assembled orders equal the reviewed source order; non-infantry slots unchanged;
  requested tails; scripts.lua 2 bytes versus 067, Zone Defender 4 x delay1, Decimator 2 x delay1, no GDI/Nod squad left at
  delay5). All pipeline validators pass. Build record: `docs/FINAL_BUILD_068.md`.
* TW `compile-112-061` (SHA-256 `b8865ba0...c479`): `verify_infantry_061.py` all pass (same checks; the archive differs from
  060 only in the stream pair and the two `scripts.lua` bytes; `verify_gameplay.py` passes with the new canonical order).

## What the owner should test

1. Kane's Wrath and Tiberium Wars: build a Zone Defender squad (Barracks) and a Cyborg Decimator (Hand of Nod), after
   researching the faction's Infantry Uplink at a Defensive Crawler. They should walk out and stay.
2. The same from a deployed Defensive Crawler's infantry queue.
3. Falcon Commando and Cyborg Obliterator from both producers.
4. Button order in the Barracks, Hand of Nod and both Defensive Crawlers: commandos at the bottom of the infantry list,
   other buttons (upgrades, Jetpack Trooper, vehicles, pack, silo, MCV) unchanged.

If they still vanish, delete the two rows from `SquadLookupTable` (no check, as for the `FSC_` squads) and test again.
