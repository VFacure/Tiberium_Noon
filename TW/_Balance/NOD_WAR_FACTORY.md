# The missing Nod War Factory

Builds: TW `compile-112-064`, KW `compile-ai-072`. Nothing was played; the live checks at the end are the owner's.

## What the owner saw

In the game, the Nod MCV / Construction Yard menu read Power Plant, Tiberium Refinery, Hand of Nod, **Operations Center**, Airfield. The War Factory that should come after Hand of Nod was gone, in TW and in KW. GDI (War Factory in slot 4) and Scrin (Warp Sphere) were fine.

## What the data had, and why

**EA's internal id for the Nod War Factory is `NODDropZone`.** There is no `NODWarFactory` object in stock Tiberium Wars, in Kane's Wrath or in Firestorm 1.12. The proof is in the games' own English string tables (read straight out of the installed `Lang-english/1.0/English.big`, `cnc3.csf`):

| Game | `NAME:NODDropZone` | `NAME:GDIWarFactory` |
|---|---|---|
| Tiberium Wars | **War Factory** | War Factory |
| Kane's Wrath | **War Factory** | War Factory |

So the player sees "War Factory" on a button whose command is `Command_NOD_BuildDropZone`, which builds the object `NODDropZone`. That is also why the object's editor name is `NODWarFactory` and its portrait is `Portrait_NODWarFactory`. Nothing was copied or renamed: EA named it that way. Firestorm gave it a new model (`NBDRPZN_FS`) but kept the id and the War Factory name. Stock FS 1.12 and stock KW (Nod, Black Hand and Marked of Kane yards) all have it in slot 4, right after Hand of Nod.

The owner's **NPC Drop Zone** is a different thing entirely: the Firestorm capturable tech building (the Dropship Bay: `TechBuildingDropshipBay` and the per-faction `*DropshipBayCommandSet`). It spawns on maps, any faction can occupy it, and it was never in a construction yard.

### Which commit lost it

1. **r11 roster check** (`a2830a4`, 2026-11-13). The owner asked whether "a discontinued Drop Zone still occupies a slot". The agent read the slot-4 command id `Command_NOD_BuildDropZone` and reported it as a Drop Zone, without resolving the button text.
2. **Earlier work, `compile-112-056`** (`4c22672`, 2026-11-13). Following the owner's "no Drop Zone building at all", the command was removed from the Nod yard, PVE yard, crane, PVE crane and consumed-yard sets, and **42 War Factory orders in 14 Nod AI opening plans were turned into Warmech Facility orders**. That commit removed the real War Factory. Its write-up even notes "editor name NODWarFactory" and `FS_WAR_FACTORY`, but treats them as incidental. The Warmech Facility (`Command_NOD_BuildWarmechFacility`, slot 10) builds the same vehicles, so no check failed and the loss went unnoticed. KW inherited the same source edit and shipped it from its next full rebuild on.
3. Earlier work (062/070) and earlier work (063/071) did **not** touch the War Factory. They only moved and then hid the AI crawler-dispatch command. After earlier work the dispatch briefly sat in slot 4; once it left, the Operations Center moved into slot 4.

### How the wrong conclusion came about

An earlier change looked at the object data, saw the War Factory's id was `NODDropZone`, and concluded the War Factory "is the Drop Zone the owner ordered removed". The object part was right, but the conclusion was backwards: the owner's Drop Zone was never that object. The lesson: **identify a building by its in-game text (the `NAME:` string), never by its id or editor name.**

## The fix

| Set (TW and KW) | Change |
|---|---|
| `NODConstructionYardCommandSet` (also used by the KW Black Hand and Marked of Kane yards) | `Command_NOD_BuildDropZone` back in slot 4, after Hand of Nod |
| `NODConstructionYardPVEGameModeCommandSet` | `Command_NOD_BuildDropZonePVEGameMode` in slot 4 |
| `FR_AI_NODConstructionYardCommandSet`, `FR_AI_…PVEGameModeCommandSet` (AI yards) | same, slot 4 (the AI can build it again) |
| `NODCraneCommandSet`, `NODCranePVEGameModeCommandSet`, `FSC_Consumed_NODConstructionYardCommandSet` | same, slot 4, as before earlier work |
| 14 Nod `SkirmishOpeningMove` plans (`OpeningCrawler042.xml`) | an earlier change's 42 conversions reversed exactly (reverse of its diff): the AI orders War Factories again |

The Nod yard now reads: Power Plant, Refinery, Hand of Nod, **War Factory**, Operations Center, Airfield, …, the same as stock. Nothing else moved; every other entry keeps its order. These are **unchanged and byte-identical** to 063/071: every Drop Zone / Dropship Bay asset (the `NODDropZone` objects, their command sets, commands, PVE spawner and OCL; the Dropship Bay sets), the Warmech Facility, costs and prerequisites, the earlier dispatch hide (human yards still have no dispatch; the AI yards keep it last), all GDI and Scrin sets, and the two Nod Superweapon/MegaUnit plans that never ordered a War Factory. In KW, `reports/command-queue-overrides-057.json` no longer removes the command; the five Nod queues now equal the frozen TW reference again.

GDI and Scrin were right because they never had a command with a misleading id: `Command_ConstructGDIWarfactory` (slot 4) and the Scrin Warp Sphere were never touched.

## Evidence

| | TW `compile-112-064` | KW `compile-ai-072` |
|---|---|---|
| Method | incremental merge into deployed 063 (new compile vs HEAD control compile, no drift): 7 sets + 14 plans taken, 26,276 assets byte-identical | full `the KW rebuild script`, all pipeline validators |
| New check | `tools/verify_warfactory_064.py`: 42/42 (`reports/revision-112-r16-warfactory-validation.json`) | `tools/validate_c31.py`: 38/38 (`reports/c31-validation.json`). Note: KW compiles its AI plans from `kw-generated/OpeningPlans.xml`, reverted there too; the first rebuild missed that file, was caught by this check, and was discarded |
| Also | `verify_gameplay.py` passes; mod.str unchanged | 227 queues 0 differences; source parity 0 unexplained; campaigns pass |
| SHA-256 | `f3eef52958b9d034bc1ed0e120dca235e72590c73f494df0935f037517abbb33` | `95a6a13b6d8ac3b72bb2d3a54f8c1c79fce6c25c6b2077dd48149abd673f27b7` |
| Rollback | `_Build/ai-candidates/compile-112-063.big` (`85bbc721…06be`), copy over the installed BIG with the game closed | `_Build/ai-candidates/compile-ai-071.big` (`23af0195…5161`) |

## What the owner should test

1. Nod MCV in skirmish: the yard shows Power Plant, Refinery, Hand of Nod, **War Factory**, Operations Center, Airfield. The War Factory builds Nod vehicles.
2. The same in a Nod campaign mission (PVE yard) and from a Nod crane; in KW also as Black Hand and Marked of Kane.
3. Nod AI skirmish: the AI builds its War Factory and still dispatches its opening crawler.
4. GDI and Scrin yards unchanged; no power-plant dispatch button in any human yard.
5. The NPC Drop Zone on the maps behaves exactly as before.
