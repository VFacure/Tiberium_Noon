# Crawler queues and AI opening silos (TW 0.1.4)

Data build `compile-112-067`. Source: `_Build/source/CrawlerAI.xml` (AI copies) and `_Build/source/assets/LogicCommandSet_*.xml`
(player copies). Build: `_Build/tools/build_b07_067.py`. Proof: `_Build/tools/verify_b07_067.py` (17 decompile-and-diff checks,
`_Build/reports/verify-b07-067.json`) and `_Build/tools/verify_gameplay.py` (asserts the pool comes first).

## 1. Defensive Crawler vehicle queue

The Support Crawler's reduced vehicle pool now opens the Defensive Crawler's queue, in the War Factory's order. Nothing else in
the queue moved and nothing was lost.

| Side | Pool, in War Factory order | Changed sets |
|---|---|---|
| GDI | Pitbull (`GDIFalcon`), Predator, Harvester, MCV, MRT | `FSC_GDIDefensiveCrawler_DeployedCommandSet`, `FR_AI_FSC_GDIDefensiveCrawler_DeployedCommandSet` (the old trailing MCV moved into the pool) |
| Nod | Attack Bike, Scorpion Buggy, Raider Tank, Harvester, MCV | `FSC_NODDefensiveCrawler_DeployedCommandSet`, `FR_AI_FSC_NODDefensiveCrawler_DeployedCommandSet` |

**Support Crawler order.** The GDI Support Crawler had the MRT second (Pitbull, MRT, Predator, Harvester, MCV); it is now in War
Factory order (Pitbull, Predator, Harvester, MCV, MRT), player and AI copies. The Nod Support Crawler was already in War Factory
order and was not touched.

**Subfaction locks.** TW does not show this fault. Every TW crawler builds the MRT and the Harvester with the same stock buttons the
War Factory uses (`Command_ConstructGDIMRT`, `Command_ConstructGDIHarvester`, and the Nod equivalents), so any GDI or Nod player
can build them. TW has no Heavy Harvester and no subfactions, and it has no Scrin crawlers. KW had subfaction-locked buttons and
fixed them in earlier work; that is the only reason the two editions' changes differ here.

**Strings.** No tooltip names the queue order, so no string changed for this item.

## 3. Two Tiberium Silos with the AI opening crawler

In TW the "power plant crawler event" is the AI's opening dispatch: the Power Plant (`FR_OpeningCrawlerDispatchGDI/NOD`) fires
`FR_OCL_SelectInitialCrawlerGDI/NOD`, which places the AI's first crawler. That object creation list now also places two of the
faction's own silos first:

- `GDITiberiumSilo` / `NODTiberiumSilo`, `Count="1"` each, at offsets (-110, +75) and (-110, -75) from the spawn point, so they sit
  beside the crawler and not on it.
- Same two gates as the crawler nugget (`Upgrade_FR_CampaignAIBlocked`, `Upgrade_FSC_FreeCrawlerChosen`), so they appear only when
  the crawler does: skirmish AI, never the campaign AI.
- Created by the object creation list, so they are free and fully built, and owned by the AI player that fired it.
- Unlike the crawler nugget they carry no `IGNORE_ALL_OBJECTS`, so the engine will not force a silo onto another object.

**Differences from the request, and why.** The engine's object creation list takes fixed offsets, not a random valid spot, so the
spots are fixed and chosen to be clear of the crawler footprint. The list does not count existing silos; at the opening the AI has
none, so the cap of 2 cannot be passed by this event. Scrin has no crawler in TW, so no Growth Accelerators are placed (nothing
to attach them to).

**Live.** Seen in a skirmish: the allied GDI AI's two silos beside its opening crawler, paying out with the +80 income ticks
(`reports/b07/silos-gdi-ai-plus80-crop.png`). **PENDING LIVE TEST:** the Nod AI's silos, and the queue orders on screen.
