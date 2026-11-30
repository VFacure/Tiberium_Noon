# Research clock on buildings that also train units: fixed in the engine (KWEngine 1.1.0)

**Where it is fixed:** `CNC3-KW_Engine_Improvements`, switch `[Engine] ResearchClock=1` (KWEngine 1.1.0); full analysis,
patch, proof and rollback in that project's `docs/RESEARCH_CLOCK.md`. No Tiberium Noon data changed: every research
queue keeps `Type="UPGRADE"`, so the earlier crash fix stays intact (`tools/validate_c42.py --single` PASSES on the
deployed 0.1.10 build).

**The real mechanism** (corrects the earlier notes below):
- A research click queues the upgrade into the building's **default** queue (`Object::doCommandButton`, `0x71E4D5`),
  which on the Hand of Nod, the Secret Shrine and every crawler is a **unit** queue.
- The command bar's clock reader (`0x9B4B0C`) looks in the UPGRADE queue when the building has one, does not find the
  research there and draws nothing. The clock sprite is also what darkens the button, so the missing grey-out is the
  same fault. The six addresses an earlier change listed were a rough list of default-queue lookups: four are cost/time readers,
  two are button-state functions that do not decide the clock for these (player-upgrade) researches.
- The engine fix teaches the reader to also look in the default queue when the UPGRADE queue lacks the research. It is
  display code only (its only caller is the command bar's upgrade button); where research and units are queued, the AI
  and the simulation are unchanged, so it cannot crash the AI like the earlier data change and cannot desync online play.

**Owner test:** start a research at the Hand of Nod, Secret Shrine or any deployed crawler (with a unit in production
too): the clock sweeps over the icon and the icon is dark until it finishes. `KWEngine.log` shows
`ResearchClock: installed`. Switch off: `[Engine] ResearchClock=0` in `KWEngine.ini`.

---

# Research clock on buildings that also train units (KW 0.1.7)

Build `compile-noon-009`. Source edits: `tools/author_c39.py` (records in `reports/c39-authoring.json`). Proof:
`tools/validate_c39.py` (`reports/c39-validation.json`). **OWNER TEST** (no live testing by workers).

## The report

After 0.1.6 the clock came back on research-only buildings (Tech Center, Armory, and so on), but buildings that research
*and* train units still showed nothing: no clock over the icon and the tech is not greyed out while it researches. The
research does run and finish. Named by the owner: Hand of Nod, Secret Shrine, the deployed crawlers.

## Why TW shows it and KW does not

The data is the same in both games. TW's Secret Shrine (decompiled from the Firestorm 1.12 base) has the same two queues
as KW's: one `Type="UPGRADE"` and one `Type="INFANTRY"`. The difference is in the KW engine.

Read from `cnc3ep1.dat` 1.2 (read-only disassembly, no game launch):

- A KW object keeps its production queues in a map keyed by the queue's `Type`
  (`Object::getProductionUpdate(type)`, `0x70126c`). Type values: `INVALID` -1, `MAIN_STRUCTURE` 0, `OTHER_STRUCTURE` 1,
  `INFANTRY` 2, `VEHICLE` 3, `AIRCRAFT` 4, `UPGRADE` 5.
- Asked with `-1` it returns the map's first entry, which is the queue with the lowest Type.
- Nine places ask with `-1`, among them the functions that read a production entry's progress and state for the command
  bar (`0x67ca00`, `0x574720`, `0x574794`, `0x67d476`, `0x9b4ba1`, `0x9b4cb7`). Unit production is looked up by the unit's
  own queue type (`0x6681c1`), so units are not affected.

So on a building with an `UPGRADE` queue next to an `INFANTRY`, `VEHICLE`, `AIRCRAFT` or `OTHER_STRUCTURE` queue, the
command bar always reads the unit queue, never the research queue: the research runs, but the clock and the grey-out look
in the wrong place. A research-only building has one queue, so it works. Stock KW never mixes the two (every stock building
with research has a single `UPGRADE` queue), which is why nobody hit it before.

## The fix

The research queue on those buildings gets the untyped Type `INVALID` (-1), which is the lowest key, so it becomes the
first entry and the command bar finds the research. Every unit and structure keeps its own typed queue, and units are still
routed by their own queue type. `author_c39.py` checks that nothing these buildings make has an untyped production type
(it would otherwise go into the research queue): all of them are `INFANTRY`, `VEHICLE`, `AIRCRAFT` or `OTHER_STRUCTURE`.

Every structure fixed (all objects in the build with a research queue next to a unit or structure queue):

| Object | Queues (before) | Research queue now `INVALID` |
|---|---|---|
| `NODHandOfNOD` (Hand of Nod) | INFANTRY, UPGRADE | `ModuleTag_FSC_CyberneticResearch` |
| `NODHandOfNODPVEGameMode` | INFANTRY, UPGRADE | `ModuleTag_FSC_CyberneticResearch` |
| `NODSecretShrine` (Secret Shrine) | UPGRADE, INFANTRY | `ED4A53AD` |
| `BlackHandHandOfNOD`, `MarkedOfKaneHandOfNOD` | aliases of the Hand of Nod, regenerated from it every build | same |
| `BlackHandSecretShrine`, `MarkedOfKaneSecretShrine` | aliases of the Secret Shrine | same |
| `FSC_GDIDefensiveCrawler_Deployed` | OTHER_STRUCTURE, INFANTRY, UPGRADE, VEHICLE | `ModuleTag_FSC_OverkillResearch` |
| `FSC_GDIOffensiveCrawler_Deployed` | VEHICLE, UPGRADE, OTHER_STRUCTURE | `ModuleTag_FSC_ResearchQueue` |
| `FSC_GDISupportCrawler_StructureAircraft` | AIRCRAFT, VEHICLE, UPGRADE, OTHER_STRUCTURE | `ModuleTag_FSC_OverkillResearch` |
| `FSC_NODDefensiveCrawler_Deployed` | OTHER_STRUCTURE, INFANTRY, UPGRADE, VEHICLE | `ModuleTag_FSC_ResearchQueue` |
| `FSC_NODOffensiveCrawler_Deployed` | VEHICLE, UPGRADE, OTHER_STRUCTURE | `ModuleTag_FSC_ResearchQueue` |
| `FSC_NODSupportCrawler_StructureAircraft` | AIRCRAFT, VEHICLE, UPGRADE, OTHER_STRUCTURE | `ModuleTag_FSC_ResearchQueue` |
| the six `FR_AI_` copies of those crawlers (AI players) | same as their human objects | same |

GDI and Scrin have no fixed structure that both trains and researches in this build; Scrin has no crawlers. The Steel
Talons, ZOCOM, Reaper-17 and Traveler-59 players build the main-family objects listed above.

Decompile proof (`reports/c39-validation.json`, `research`): in each of the 19 compiled objects exactly one 32-bit field
differs from 0.1.6, from 5 (`UPGRADE`) to -1 (`INVALID`); size, imports, relocations and references are identical.

## The crawler perma-block

The crawler's research queue keeps its module id, size and entries; only its Type changes, and packing, unpacking and the
transform objects are untouched. The owner's earlier report (a crawler packed mid-research blocked that research) is not
reintroduced by any data this build changes, but the queue that the engine treats as the crawler's first queue is now the
research queue, so this is exactly what the live test must look at.

Owner test:
1. Hand of Nod and Secret Shrine (Nod, Black Hand, Marked of Kane): start a research; the clock sweeps over its icon and
   the tech is greyed out until it finishes. Train infantry at the same time: their sidebar clocks and the rally exit work.
2. Every deployed crawler (GDI and Nod: Defensive, Offensive, Support): same, with a unit queued in the crawler too.
3. Pack a crawler mid-research, deploy it again: the research can be started again (or continues) and finishes.

---

# The research (production) clock overlay was missing in KW (KW 0.1.5)

Build `compile-noon-007`. **PENDING LIVE TEST** (the owner's no-live-testing order of 2026-11-19).

## The report

No tech or upgrade in KW shows the rotating clock on its icon while it researches: the click seems to do nothing, then
the tech is suddenly done. The owner linked it to an old fix for a crawler packed mid-research blocking that research.

## What it was not

Every data layer between the click and the clock was compared with stock KW 1.2 (bytes decoded from the installed
game's streams) and with TW, where the clock works:

| Layer | Finding |
|---|---|
| Research commands (`LogicCommand`, `PLAYER_UPGRADE`) | same as stock and TW |
| Button templates (`UnitAbilityButtonTemplate` with `PlayerUpgrade` data, 20 bytes) | same layout and type hash as stock KW research buttons |
| Button state data (`ButtonSingleStateData`) | same layout as stock |
| The clock image `PackedTextureImage:Button_ClockCountdown` and its page `PackedImages_006` | stock, not overridden by the mod |
| Production queues (`ProductionUpdate`) | every research building and crawler has a KW `UPGRADE` queue; attributes equal TW's |
| The crawler research queue (`ModuleTag_FSC_ResearchQueue` / `ModuleTag_FSC_OverkillResearch`) | present since the first KW port (Oct 2026); no later commit changed it, so no "fix" there removed the clock |

No commit in the predecessor history (`Flaming_Resonance`, 46 commits) or this repository changes research mechanics
in a way that could hide the clock.

## The cause

The clock is drawn by KW's command-button movie (`aptui/standardcommandbutton`, timers `timerOverlay0/1`). It darkens
the button with a dark translucent sprite, atlas cell `(0,0)-(64,64)` of `Texture:apt_StandardCommandButton_1`
(geometry 101): navy, mean alpha 157 in stock KW.

The Firestorm UI completion step (`tools/complete_gold_hud_ui.py`, the earlier era, every build since) copies a Firestorm
atlas cell over the KW cell when their hues differ. Its hue test reads RGB only. Firestorm's atlas has that cell
**fully transparent** (alpha 0) with leftover colour bytes, so the test passed and the step pasted an empty cell over
the clock sprite. In 0.1.4 that cell is alpha 0 (3,204 pixels lost against stock, all inside it, and nowhere else in the
atlas). The timer still ran; it was just invisible. The spell-button atlas has the same kind of transparent donor cell
(`(132,1)-(196,65)`, geometry 105), but its hues were close enough that the old test never copied it: that atlas was
not damaged and is byte-identical after the fix.

## The fix

`complete_gold_hud_ui.py` now skips a donor cell that is much less opaque than the KW cell (`opacity` check, logged as
`skip_transparent_donor` in `_Build/reports/ui-complete.json`). The KW timer cell stays stock. Atlas proof against stock
KW 1.2: `apt_StandardCommandButton_1` 0 pixels with lost alpha (was 3,204); `apt_TacticalPlayerPowerCommandButton_1`
unchanged from 0.1.4. Only atlas pixels change; the movie code and geometry stay byte-identical (the tool asserts it).

This covers every research and upgrade (main factions, subfactions, structures and crawlers) and any production
button that uses the same timer, because they all share this one movie.

## The crawler regression check

The fix touches only UI pixels. The crawler research queues, the research commands and the upgrade templates are
byte-identical to 0.1.4 (`tools/compare_builds.py` noon-006 vs noon-007, `reports/noon-007-vs-noon-006.json`), so the
behaviour that keeps a research from being blocked when a crawler packs mid-research is unchanged.

Live check (PENDING):
1. Any faction: start a research at a tech building: the clock sweeps over its icon until it finishes.
2. Deploy a crawler, start its uplink research, pack the crawler mid-research, deploy it again: the research can be
   started again (or continues) and finishes; it is not blocked.
3. Queue a unit at a factory: its icon shows the clock too.
