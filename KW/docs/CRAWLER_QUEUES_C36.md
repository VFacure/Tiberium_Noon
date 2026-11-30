# Crawler vehicle queues and the AI's opening silos (KW 0.1.3, `compile-noon-005`)

Owner's request, 2026-11-19, items 1 and 3 of earlier work. The same behaviour is built in the TW edition (TW 0.1.4);
the places where KW differs are named below. Everything is authored by `tools/author_c36.py` (old text asserted
first) and checked by `tools/validate_c36.py` (`reports/c36-validation.json`).

## 1. Vehicle queues

### The War Factory order (the reference)

| Faction | War Factory queue (`GDIWarFactoryCommandSet`, `NODDropZoneCommandSet` = Nod War Factory) |
|---|---|
| GDI | Falcon, Predator, *Wolverine*, Heavy Harvester, MCV, Guardian MRT, ... |
| Nod | Attack Bike, Scorpion Buggy, Raider Tank, Stealthed Harvester, MCV, ... |

The Support Crawler's reduced vehicle pool is its three units plus the MCV and the harvester. In War Factory order:

| Faction | Pool, in War Factory order |
|---|---|
| GDI | Falcon, Predator, Heavy Harvester, MCV, Guardian MRT |
| Nod | Attack Bike, Scorpion Buggy, Raider Tank, Stealthed Harvester, MCV |

### What changed

| Queue | Before (noon-004) | After (noon-005) |
|---|---|---|
| GDI Support Crawler (`FSC_GDISupportCrawler_StructureAircraftCommandSet`) and its AI copy | Falcon, **MRT, Predator**, Harvester, MCV | Falcon, Predator, Harvester, MCV, MRT |
| Nod Support Crawler (and AI copy) | Attack Bike, Scorpion, Raider, Harvester, MCV | unchanged: already in War Factory order |
| GDI Defensive Crawler (`FSC_GDIDefensiveCrawler_DeployedCommandSet`) and its AI copy | infantry ... MCV last | **Falcon, Predator, Heavy Harvester, MCV, Guardian MRT first**, then the infantry and the rest (the MCV moves from the end) |
| Nod Defensive Crawler (and AI copy) | infantry ... MCV last | **Attack Bike, Scorpion Buggy, Raider Tank, Stealthed Harvester, MCV first**, then the rest |

### The GDI Support Crawler's greyed Guardian MRT and Heavy Harvester

Seen live in noon-004 (`reports/live-c36/09-*`, `10-*`, `11-*`, `14-*`, `15-*`, `20-*`): in the Support Crawler's
vehicle tab the Guardian MRT and the Heavy Harvester stay grey for every GDI player, with no requirement in the tooltip
once a Refinery exists, and clicking them queues nothing. The War Factory builds both. So the owner's guess of a
subfaction lock does not hold in KW: it is not a faction lock; the main faction is refused too.

Cause, by elimination from the data: the five pool units use the same commands (`Command_ConstructGDIMRT`,
`Command_ConstructGDIHarvester`, ...) in the Support Crawler, the Offensive Crawler and the War Factory, and none of
them has a faction prerequisite. What the two refused units share, and the three accepted ones (Falcon, Predator, MCV)
lack, is `KindOf TRANSPORT` with a transport container (both garrison infantry). What the Support Crawler has and the
other factories lack is the airfield exit (`ParkingPlaceBehavior`, `AIRFIELD` / `FS_AIR_FIELD`, an earlier change made it
air-deploy only). An airfield factory does not hand out a transport vehicle; this is engine behaviour, inferred, not
traced in the executable.

Fix, without touching the engine, the units or their balance: the Support Crawler orders them through two order
objects, `FSC_SupportCrawlerOrder_GDIMRT` and `FSC_SupportCrawlerOrder_GDIHarvester`. Each is a copy of the real
unit's name, portrait, tooltip text, cost, build time, command points and prerequisites (the Harvester still needs a
Refinery) without the transport kind and container; the moment it is created it replaces itself with the real
`GDIMRT` / `GDIHarvester` (`ReplaceSelfUpgrade`). Players see and pay exactly the same. The War Factory, the Offensive
Crawler and the Defensive Crawler keep the plain commands (no airfield exit there).

Nod: the Stealthed Harvester is not a transport (`HARVESTER` only), so the Nod Support Crawler should not show the
fault; checked live (see *Live check*).

## 3. Two free silos with the AI's first crawler

The "power plant event" is the AI's opening dispatch: the AI builds `FR_OpeningCrawlerDispatchGDI/NOD`, which looks
and works like a Power Plant and spawns a random deployed crawler next to it. In KW the AI can also get its crawler
from its controller (see `docs/AI_CRAWLERS.md`), so the silos are tied to the crawler, not to one path:

- every AI crawler object (`FR_AI_FSC_<GDI|NOD><Offensive|Defensive|Support>...`) fires `FR_OCL_AIOpeningSilos<GDI|NOD>`
  once, half a second after it appears;
- that OCL picks one of four placement patterns at random (`FR_AIOpeningSiloPattern<f>A..D`), each placing two of the
  faction's own silo (`GDITiberiumSilo`, `NODTiberiumSilo`) 150 to 230 units from the crawler, with `SPAWN_AROUND` so
  the engine moves each to the nearest free spot instead of overlapping a building or the crawler;
- the silos are created complete, free and owned by the AI; a player upgrade (`Upgrade_FR_AIOpeningSilosGiven`)
  is granted right after, so a later crawler (a repack and redeploy, a second crawler) never adds more;
- the cap of 2 is kept: the AI gets them in the first seconds, before it could build any silo, and after that the
  normal cap stops it from building a third.

Humans are not affected (their crawlers are the human objects, not the `FR_AI_` copies). Campaign AI is blocked
(`Upgrade_FR_CampaignAIBlocked`), as for every crawler AI path.

**Scrin: skipped.** The Growth Accelerator must stand on a Tiberium field, and an object-creation list cannot test
the ground for Tiberium before placing, so the KW data has no way to place one "only if a valid spot exists". Placing
it blind would put accelerators off the field. Scrin gets no free building.

## Proof so far (compile-noon-005)

`tools/validate_c36.py` (`reports/c36-validation.json`) decompiles noon-005 and noon-004 and checks: the eight
crawler queues read back from the compiled stream equal the reviewed lists (`queues`); the two order objects are not
transport/harvester and replace themselves with `GDIMRT` / `GDIHarvester` (`proxies`); the six AI crawlers seed the
one-shot silo OCL, which places only the faction's silo and is guarded by `Upgrade_FR_AIOpeningSilosGiven` (`silos`);
and nothing else in the stream changed (`stream`). All passed.

## Live check

**PENDING LIVE TEST** (the owner needed the PC; no game launched for noon-005). The noon-004 screenshots that show the
faults are in `reports/live-c36/`. To check in noon-005:

1. GDI Support Crawler vehicle tab: Falcon, Predator, Heavy Harvester, MCV, Guardian MRT, in that order; MRT and
   Harvester (after a Refinery) can be bought and come out as the real units. Same for a Steel Talons / ZOCOM player.
2. GDI and Nod Defensive Crawler vehicle tab: the five pool units first, in War Factory order.
3. Nod Support Crawler: Stealthed Harvester buildable (expected: already fine).
4. A GDI or Nod AI: two of its own silos appear near its first crawler within a second of it deploying; its income
   rises by +80 per silo; it never gets a third from this.

## Where the two editions differ

- The GDI Support Crawler order objects exist only in KW: the greyed MRT/Harvester is a KW fault (KW's airfield exit
  refuses transport units); if TW shows no such fault it needs none.
- Silos: both editions place two of the faction's silos with the AI's opening crawler; Scrin gets none in either.
- AI crawler route: see `docs/AI_CRAWLERS.md`.
