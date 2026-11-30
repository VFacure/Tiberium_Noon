# Crawler exit animations (the earlier part 3)

2026-11-16. Zone Defender (GDI) and Cyborg Decimator (Nod) had invalid animations when leaving the Defensive Crawler. Nothing here was played; the owner must check it live.

## What the earlier fix (compile-112-051/052, KW compile-ai-054) changed

Tools: `KW\tools\fix_tw_crawler_infantry_051.py`, `_052.py`, `fix_kw_crawler_infantry_054.py`; sources `_Build\source\CrawlerInfantryExit051.xml` / `052.xml`.
It touched only the four Defensive Crawler **structure** objects (GDI and Nod, player and AI forms): `FS_BARRACKS` was added to `KindOf`, and the `QueueProductionExitUpdate` (module `09A084CF`) got `ExitDelay=1`, `UnitCreatePoint 110,0,0` and `NaturalRallyPoint 165,0,0`, so an infantry squad leaves the crawler the way it leaves a barracks. No unit object was edited.

## Why these two units were missed

`GameObject_GDIZoneDefenderSquad` and `GameObject_NODDecimatorSquad` are infantry squads (`UnitCategory=INFANTRY`, `KindOf INFANTRY HORDE`) but carried `ProductionQueueType="VEHICLE"`. The Zone Enforcer, Zone Lancer, Reaper and Templar squads carry `INFANTRY`. So both units were built in the crawler's vehicle (dropship) queue and left by the vehicle path with an infantry model, which the 051/052 fix (barracks exit for the infantry path) never covered. The Falcon Commando and the Cyborg Obliterator had the same flag.

## The fix

`ProductionQueueType` goes from `VEHICLE` to `INFANTRY` on `GDIZoneDefenderSquad`, `NODDecimatorSquad`, `GDICommando_EA` and `NODObliterator` (this was done by the TW maintainer, as part of moving the four units into the infantry queue; same change in TW and KW). They now enter the Defensive Crawler's infantry queue and take the barracks-style exit that the other infantry already use. No animation file, `ModelConditionState` or exit-module data was edited, because the exit module was already correct for infantry.

In the TW stream the four objects are native objects carrying appended patch data, so a fresh compile is not a drop-in. The build (`tools\build_crawler_058.py`) patches the one byte in place: offset 324 of each object header, `3` (VEHICLE) to `2` (INFANTRY). A control compile of the old and the new source shows that this byte is the only difference between them, and the deployed objects held `3` there. The Zone Enforcer and Templar objects carry `2` at the same offset. `verify_crawler_058.py` checks all of this.

## Not verified

Everything in game: that the two units now walk out of the crawler with valid animations, and that the Falcon Commando and Obliterator exit correctly. If the animation is still wrong, the next suspect is the crawler's infantry `QueueProductionExitUpdate` itself (create point 110, rally 165) rather than the units.
