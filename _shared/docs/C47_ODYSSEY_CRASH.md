# The TW crash at skirmish start ("[FS] Tournament Odyssey")

Fixed in TW 0.1.13 (data build `compile-112-076`). **OWNER TEST:** start several skirmishes against a Ruthless Nod AI (any map, Odyssey included);
the game must reach the battlefield every time.

## What crashed

Both minidumps (2026-11-22): access violation reading address 4 at `cnc3game.dat` 1.9 offset `0x257BE4`.

| Frame | What it is |
|---|---|
| `0x6b4c2b` | an object enters the world; the AI manager is told about it (`0x7e2d04`) |
| `0x7e2d5f` -> `0x7d7e50` | the owning AI player records the object's template |
| `0x7d6137` | first time it sees this template, it asks the template for its build list (`ThingTemplate` vtable slot 1) |
| `0x657b8c` | the build list: look the template's command set up in `TheLogicCommandStore` (the global at `0xC0CA90`, named by its registration string), walk its commands, read each command's type and object |
| `0x657be4` | command 20 of 20 is a NULL pointer: crash |

The command set object is the compiled `LogicCommandSet` itself: count at `+4`, pointer array at `+8`, each slot filled by an import when the
stream loads. A NULL slot means that import did not resolve.

The only command sets with 20 commands are `FSC_NODSupportCrawler_StructureAircraftCommandSet` and its AI copy `FR_AI_...`. The Nod AI opens
with one of three crawlers chosen at random (`FR_OCL_SelectInitialCrawlerNOD`: Offensive, Defensive or **Support**), and the Support Crawler's set's 20th command is
`Command_ConstructNODAirSupport`, which an earlier change added. So the crash depends on the AI's random opening, not on the map: two Odyssey games drew the
Support Crawler, and the one Coastline game drew another crawler.

## Why the import was NULL

The game resolves an asset's imports while it loads the stream, in stream order. An import of an asset that comes **later** in the same
stream stays NULL. TwBuild always writes dependencies first: every compiled stream (`mod_crawler.manifest`, the 064 baseline) has 0 forward
references. Our incremental merges since earlier work append their NEW assets at the **end** of the shipped stream, after the assets that import them.
The 0.1.12 stream had **683 forward references**. All of them loaded as NULL in game, not only the crash, for example:

- `Command_ConstructNODAirSupport` / `Command_ConstructGDIAirSupport` (the earlier airfields) on the Support Crawler sets, and the airfields' models and textures
- `Command_FSC_Construct_NODMantis` (the earlier ground Mantis) on the Dropship Bay and Defensive Crawler sets
- `FSC_AttributeModifier_NODEPPlatingArmorEffect` on about 10 Nod vehicles, `GDIZoneTrooperRailgunAccelerated` on the Zone Trooper, `FSC_GDIPaladinLaserEmitter_Overkill` on the Paladin

So the airfields, the ground Mantis and those upgrades may never have worked in TW. **They need a re-test on 0.1.13.**

## The fix

`TW/_Build/tools/stream_order.py` puts a stream in dependency order: every asset after all the same-stream assets it references, otherwise
the order is kept. It changes nothing on a compiled stream. `build_c47_076.py` rewrites the 075 stream with exactly the same 26,611 assets,
each byte-identical, in that order (7,614 positions move), with 0 forward references. It regenerates the LOD alias, and every other archive
entry stays byte-identical. Nothing else changes.

Guards:
- `TW/tools/verify_merge.py` now fails if the shipped data stream has any forward reference.
- Any future incremental build must call `stream_order.dependency_order` before writing (the 0.1.12 order was the bug).
- The KW candidate streams were checked: 0 forward references (KW compiles fully).

## The map validator (the item's other order)

`_shared/tools/validate_map_objects.py` checks every shipped map against the build. It flags any pre-placed object or map-text reference to an
asset that was in the previous build and is gone now. Odyssey and Coastline are clean. It flags `NODMantis` and the Air Supremacy upgrade in a
few **campaign** maps (removed on purpose by earlier work). Those maps are not skirmish maps; the finding is recorded for the owner.
