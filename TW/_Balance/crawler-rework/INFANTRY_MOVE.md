# Crawler rework, part 2: four infantry move to the Barracks / Hand of Nod

2026-11-16. Source edits only, for Tiberium Noon (TW) and the KW edition (KW). Nothing was built, deployed or played; the reviewer builds.

## What was found

| Unit (object) | Display name | Producer before | Queue before | Cost / time | Gate before |
|---|---|---|---|---|---|
| `GDICommando_EA` | Falcon Commando | GDI Dropship Bay, GDI Defensive Crawler (deployed) | VEHICLE | 2,000 / 20 s | `NeededUpgrade Upgrade_FSC_GDIOrbitalCommandUplink_Infantry` |
| `GDIZoneDefenderSquad` | Zone Defenders | same | VEHICLE | 1,600 / 16 s | same |
| `NODDecimatorSquad` | Cyborg Decimator | Nod Dropship Bay, Nod Defensive Crawler (deployed) | VEHICLE | 1,000 / 9 s | `Upgrade_FSC_NODSubterraneanOperationsUplink_Infantry` |
| `NODObliterator` | Cyborg Obliterator | same | VEHICLE | 2,000 / 20 s | same |

The Nod Drop Zone has no command for any of them (it was removed as a buildable in compile-112-056 and never produced these). The queue a unit enters is the unit's own `ProductionQueueType`: all four carried `VEHICLE` although they are `INFANTRY` units, which is why they sat in the dropship / vehicle queue. The Defensive Crawler already has an INFANTRY queue (`ModuleTag 999647B9`, with the `QueueProductionExitUpdate`) and a VEHICLE queue (`ModuleTag_FSC_DropshipProduction`), in both the player and the AI forms.

## What changed (identical in TW and KW)

1. **Queue:** `ProductionQueueType="VEHICLE"` to `"INFANTRY"` on the four `GameObject`s (TW `_Build/source/assets`, KW `_Build/source/assets` and the converted copies `_Build/source/kw-converted/render_GameObject_*.xml`, which are what the KW build actually compiles).
2. **Removed from the Dropship Bays:** `GDIDropshipBayCommandSet` (16 to 14 entries), `NODDropshipBayCommandSet` (15 to 13).
3. **Added to the Barracks / Hand of Nod** (main and PVE sets), appended after the last production entry so every existing slot keeps its index: `GDIBarracksCommandSet` and PVE 17 to 19 (Zone Defender, Falcon Commando after the Zone Lancer); `NODHandOfNODCommandSet` and PVE 15 to 17 (Decimator, Obliterator after Cybernetic Augmentation).
4. **Defensive Crawlers** (player sets `FSC_GDI/NODDefensiveCrawler_DeployedCommandSet` and the AI mirror sets `FR_AI_FSC_GDI/NODDefensiveCrawler_DeployedCommandSet`): the same four commands, still present, moved up beside the base Commando so the infantry block is contiguous; everything else keeps its relative order. The entry count and the Tiberium Silo slot do not change.
5. **Not touched:** cost, build time, stats, weapons, the uplink gate, `AllUnitsConstruct_CommandSet` (a debug set, its order already matches the canonical order), the stock `NeutralDropshipBayCommandSet` (not in the source; see below), the Support Crawler and the exit animations.
6. Metadata: `_Build/roster.json` (queue types, the canonical menu order `gdi/INFANTRY`, `nod/INFANTRY`, the stored Defensive menus, a new `infantry_move_119` record); KW `reports/command-queue-overrides-057.json` (eight approved queue changes, so `validate_command_queues.py` accepts them).
7. Descriptions: see below.

Script (reproducible, asserts every edit): `_Build/tools/move_infantry_119.py <source root> [--apply]` (13 edits per port, byte-preserving; already applied to both ports, the exact diffs are in git).

## Decision for the owner: the uplink gate (kept)

All four units carry `GameDependency / NeededUpgrade = <faction> Infantry Uplink`. That was already the gate when they sat in the Dropship Bay, and the uplink can only be researched at a Defensive Crawler. I kept it, as ordered ("keep existing tech requirements"). Consequence to know: a player with a Barracks/Hand of Nod and **no** Defensive Crawler sees the four buttons but cannot build them until the uplink is researched, exactly as before at the Dropship Bay. The vanilla requirements (Zone Defender: Armory; Falcon Commando: Medical Bay and Armory; Obliterator: Tech Assembly Plant; Decimator: none) were replaced by the uplink in round 070.

Options if you want base players to have them: (a) also offer the uplink research at the Barracks / Hand of Nod; (b) give the units the vanilla structure requirements and make the crawler variants separate `FSC_` objects (the Rhino pattern: heavier, new objects, descriptions, AI). Not done; logged in `DECISIONS.md`.

## AI check (the lesson from `FR_AI_CRAWLERS_REGRESSION.md`)

* AI crawler forms `FR_AI_FSC_GDIDefensiveCrawler_Deployed` / Nod: both have INFANTRY and VEHICLE `ProductionUpdate`s (TW `CrawlerAI.xml`, KW `kw-generated/CrawlerAI.xml`); their mirror command sets list the four commands (reordered like the player sets). The AI therefore still finds a producer for them.
* AI opening plans (`OpeningCrawler042.xml`, `kw-generated/OpeningPlans.xml`), controller sets (`FR_AIController*`), the research timers and grants, `StrategicRecruitment.xml` (strike-force elements are objects, queue independent): none names the four units as a production order; only campaign alias lists mention them. Nothing to change.
* `scripts.lua` squad-delay table references the Zone Defender and the Decimator by hash for reinforcement timing: queue independent.
* KW full-rebuild inputs (`compile_core.py`): the compile reads the golden-index file list, mapped through `source-conversion-map.json` to `kw-converted/render_GameObject_*.xml` for these four objects, so those converted copies had to change too (done). `kw-generated/CrawlerAI.xml` is hand-edited; if `author_crawler_ai.py` regenerates it, it clones the real crawler sets, which now carry the new order. Recovered-native and the golden index hold none of the four command sets.
* **Fragile spot for the reviewer (KW):** `_Build/inputs/tw-commandsets.json` (frozen acceptance reference) and `tw-golden-index.json` were being rewritten by another agent while I worked. `validate_command_queues.py` asserts `before_commands == gold` for each queue override I added. If gold is regenerated from the current TW source (which already has the new sets), my eight entries in `reports/command-queue-overrides-057.json` must be deleted instead, because gold then already equals the new state. The golden-index XML hashes of the four GameObjects and eight command sets also change; refresh or whitelist them in the source-parity step.

## Neutral dropship bay (not changed)

The stock `NeutralDropshipBayCommandSet` (CDM tower; not in the source) still lists the four commands. The units are INFANTRY-queue now, so a neutral bay that only has a VEHICLE queue cannot produce them; the units were already blocked there by the uplink gate. If neutral bays must keep them, they need an INFANTRY `ProductionUpdate`; the GDI/Nod Dropship Bays do not need it (the units left their sets).

## Descriptions

`_Balance/descriptions/overrides/gdi.json` (GDI Barracks: now lists Falcon Commando, 13 units, "and 5 more") and `nod.json` (Hand of Nod: now Cyborg Decimator, Cyborg Obliterator, Templar). The two Defensive Crawler entries already listed the four units and still produce them, so they are unchanged; the Dropship Bay override says "Units of the capturing faction". `gen_descriptions.py --overrides`: ALIEN 95/95, GDI 214/214, NEUTRAL 63/63, NOD 161/161 compliant (the tool then crashes on `resolved-labels.json`, which has no `faction` key: a pre-existing quirk of the last step, after all validation). `merge_overrides.py` re-run into the scratchpad (`merged_mod.str`: only the two Desc labels differ from compile-112-057); `overrides/resolved-labels.json` refreshed; KW `_Build/inputs/tw-final-r6-localization.str` replaced by the merged table (3 lines changed). **the reviewer: the TW build must take `mod.str` from the same merge** (base = compile-112-056 `mod.str`, out = new file), otherwise the TW and KW tooltips disagree. The Barracks list names the Zone Defender "Zone Defenders" like its unit entry; it falls in "and N more". `audit.*` and `drafts.json` were regenerated by the generator (they were stale versus compile-112-057).

## Needs a live test (owner)

* Barracks / Hand of Nod show the four buttons (disabled without the uplink, enabled after researching it at a Defensive Crawler); units appear from the Barracks door.
* Defensive Crawler: the four units now come out of the infantry queue (exit animation for Decimator and Zone Defender is the reviewer's item).
* Dropship Bays no longer list them; Rhino/Thunderhead/Titan/Armadillo etc. still do.
* Skirmish AI with a Defensive Crawler still builds them (AI forms keep both queues).

Rollback: `git revert` the part-2 commit, or restore the 13 files per port from git.
