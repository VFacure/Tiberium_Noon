# FR construction sounds

## Symptom
Owner (Tiberium Noon, KW 1.2): no sound when buildings are built.

## Cause
FR's structure objects are compiled from `_Build/source/kw-converted/render_GameObject_*.xml`, converted from the
Firestorm recovery XML. That XML carries **empty** `<AudioArraySound />` and `<AudioArrayVoice />` for the stock
structures. The compiled Firestorm/TW addon stream does reference the sounds (checked in
`compile-112-056/mod_crawler.manifest`): `GDI_BuildingPlaced` (GDI and Nod structures), `ALI_Building_Placed` (Scrin),
the `HumanFaction_*Building_*Damage*` multisounds, `ALI_Building_Light/HeavyDamage` and the `*_Select` events.
So the TW build plays them and FR did not. FR's own authored Firestorm structures (Arbalest and the like) were
unaffected: `FSC_Generic_AdvancedBuildingPlaced` is present in source, in the compiled stream and its payload is in the BIG.

## Evidence
- Compiled FR stream vs TW stream, per object: 340 of 1,721 shared GameObjects lose audio references in FR; 100 of them are
  structures that lose the construction sound (about 55 GDI, 35 Nod, 30 Scrin incl. PVE variants, walls, cranes, turrets).
  Example: `GDIPowerPlant` references in TW `GDI_BuildingPlaced`, `GDI_PowerPlantSelect`, `HumanFaction_MediumBuilding_Light/HeavyDamageMS`;
  in FR none.
- Every event named in FR source and in `data/ini/eva.ini` resolves (stock KW 1.2 streams or FR stream); the EVA lines
  (`BuildingConstructionStarted/Complete`) are present for all nine sides, and `MiscAudio` matches Firestorm.
  So the EVA path and the authored events are not the break; only the structure audio arrays are.
- One unrelated unresolved reference: `Multisound:VehicleEnter` (NODBunkerTruck) exists in neither stream; not a construction sound.

## Fix
`tools/restore_structure_audio_c21.py` (run with the TW `mod_crawler.manifest`) fills the empty arrays of the 101 structure objects
whose TW stream references a construction sound: `soundUnderConstruction` (placed), `soundOnDamaged`/`soundOnReallyDamaged`
(damage multisounds) and `voiceSelect` (select events). 391 entries. Sound arrays only: no gameplay fields. Validated: all 703
structure audio entries in the converted source resolve to events in stock KW 1.2 or the FR stream, and every file parses.

## Not done
- No build, no deploy (Star schedules the final FR build).
- Remaining audio the same recovery dropped on non-structure objects (unit move/idle loops, `*_Deploy`, ambient loops;
  about 240 more objects) is not construction related and was left alone. Worth a follow-up item if the owner notices silent engines.

## What to listen for
After the next FR build: place any GDI/Nod structure (power plant, refinery, barracks, turret, wall) and a Scrin one
(the Scrin placement sting); the placement/under-construction sound should play, then the EVA "construction complete".
Damaged buildings should creak/groan, and selecting a building should play its select line.
