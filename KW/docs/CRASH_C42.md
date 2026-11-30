# The skirmish crash after the second harvester (KW 0.1.9)

Build `compile-noon-011`. Source edit: `tools/author_c42.py` (record `reports/c42-authoring.json`). Proof:
`tools/validate_c42.py` (`reports/c42-validation.json`). **OWNER TEST:** a KW skirmish of 5+ minutes against Hard/Brutal
AIs (one Nod or Nod subfaction, one GDI), past the point where each AI has its second harvester and its first crawler.

## The report

Owner live test of KW 0.1.8: in a skirmish the whole game crashes right after the second Tiberium Harvester appears.

## The evidence on disk

Windows Error Reporting kept four reports of the owner's test (`C:\ProgramData\Microsoft\Windows\WER\ReportArchive\AppCrash_cnc3ep1.dat_5cc663d5...`),
2026-11-20 23:35, 23:37, 23:39 and 23:41, one game after the other. All four are identical: `cnc3ep1.dat` 1.2.0.0,
exception `c0000005` (access violation), offset `0x5bd625`, so address `0x9bd625`. No minidump was written (WER had no
LocalDumps key); full dumps are now enabled for `cnc3ep1.dat` (`HKLM\...\Windows Error Reporting\LocalDumps\cnc3ep1.dat`,
DumpType 2, `%LOCALAPPDATA%\CrashDumps`), so a repeat leaves the bad pointer on disk. The KW profile folders hold no crash
log. (The older reports at `0x376502`, 2026-11-07, and `0x1b6d0c`, 2026-11-15, are other builds of other projects.)

## Where it crashes (read-only disassembly of `cnc3ep1.dat` 1.2)

`0x9bd625` is in `0x9bd4be`, a method of `Sage::UICommon::BuildQueue::Registry` (RTTI of its vtable `0xae3e98`). The
registry is the UI's list of production queues per player and type. For one object it walks the object's module list
(`[object+0x2a8]`), asks each module for its production interface (vtable `+0x84`), reads the queue's Type (`+0xb0`, the
module data's `Type`) and registers every **typed** queue in a six-slot table (types 0..5). Queues typed `INVALID` (-1)
are skipped: the registry never tracks them. The fault is the read of the next module pointer of the object being
registered. Objects reach this function from a pending list that is filled when an object is created (`0x9bc7fe`, only
if `getProductionUpdate(-1)` is not null) and drained lazily when the UI next asks the registry (`0x9bdc07`).

## The root cause: an earlier change made the research queue the AI's default queue

A KW object keeps its production queues in a map keyed by queue Type, and `Object::getProductionUpdate(-1)`
(`0x70126c` -> `0x701228`) returns the **lowest key**: the object's default queue (`docs/RESEARCH_OVERLAY.md`, earlier work).

An earlier change gave the research queue of 15 source objects (19 compiled, with the four Black Hand / Marked of Kane aliases) the
untyped Type `INVALID` so that the command bar would show its clock. That made the research queue the default queue of:
`NODHandOfNOD`, `NODHandOfNODPVEGameMode`, `NODSecretShrine`, the six deployed crawlers `FSC_<GDI|NOD><Defensive|Offensive|Support>...`
and their six AI copies `FR_AI_FSC_...`.

An earlier change counted nine places that ask for the default queue. There are 37 (`push -1; call 0x70126c/0x701228`), and the
skirmish AI is one of them:

- **`AIPlayer` vtable slot 0x64 -> `0x7aaf50`**: finds the factory for the unit it wants (`0x79e539`), takes the factory's
  **default** queue, and if that queue is empty queues the unit **into it** (interface slot `0x28`, `0x6f1f2e`, which does
  not check the queue's Type against the unit's).
- `0x7f38e2` (work order "factory busy?") reads the default queue's entry count; `0x7f9ac6` (work order cancel) looks for
  the unit in the default queue and cancels it there; `0x7e8d17` reads the default queue's first entry.

So from 0.1.7 on, the AI's infantry at the Hand of Nod and Secret Shrine, and every unit the AI orders from a deployed
crawler, are built **inside the research queue**, a queue that the UI registry, by design, does not track, while the human
side, the command bar and production completion look units up by the unit's own queue type (`0x6681c1`). No stock KW
object is in this state: in the whole compile input, the only objects with an `INVALID` queue next to a typed queue are
exactly the 15 earlier edited (`validate_c42.py` `source`). Stock structures that train units have one unit queue (or, the
construction yards, two typed structure queues); the 450 `INVALID` queues in the data are all on objects whose queues are
all untyped (unit upgrade queues).

Timing matches the report: the Nod AI's Hand of Nod and the GDI/Nod AI's first crawler (the opening "power plant"
`FR_OpeningCrawlerDispatch*` or the earlier controller route) arrive just after its second harvester, and the AI's first
order there is the first unit queued into a research queue. The crash inside the build-queue registry, four times out of
four, is consistent with the registry walking an object whose production state the engine never expected (the exact
bad pointer is in no dump; see above).

### What was checked and ruled out

- **The earlier AI data** (`validate_c42.py` `ai_refs`, on the new build): all 1,263 `UnitOverride` entries name objects that
  exist; every `States` name exists; every share is positive except the three builder epics at `-1 %`, which an earlier change traced
  in the engine (`0x7f985f`: a negative share excludes the unit; docs/AI_PERSONALITIES.md); no strategy's shares exceed
  100 %. The earlier personalities, states and openings stay as they are.
- **The registry's own bounds**: its per-player table has six slots (`0x9bd25b`: `push 6`), indexed only after the
  `cmp eax, -1` guards (`0x9bd500`, `0x9bd642`); queue Types in the data are -1..5 only.
- **Destroyed objects in the pending list**: the destroy notification (`GlobalObjectObserver` slot `0x20`, sent from
  `~Object` at `0x76d43c`) fires before the production map and the module list are torn down (`0x76d455`, `0x76d466`),
  so the registry still finds and removes a pending object; stock behaviour, unchanged by any of our data.

## The fix

`tools/author_c42.py` puts `Type="UPGRADE"` back on exactly the 15 queues an earlier change changed (read from
`reports/c39-authoring.json`, asserting the earlier text). The default queue is then a typed unit or structure queue again:
`INFANTRY` on the Hand of Nod and the Secret Shrine (stock behaviour), `OTHER_STRUCTURE` on the crawlers (the order the
crawlers had before earlier work, the same module order as the TW data). Nothing else changes; the earlier AI tuning is kept whole.

**The cost:** the earlier research clock on these 15 buildings goes back to the 0.1.6 behaviour: the research runs and
finishes, but the clock and the grey-out do not show while a unit queue sits next to it. A data-only way to have both does
not exist: anything that makes the research queue the lowest key also makes it the AI's default queue. It needs an engine
change (the command bar's -1 lookups at `0x67ca00`, `0x574720`, `0x574794`, `0x67d476`, `0x9b4ba1`, `0x9b4cb7` asking for
The UPGRADE queue when one exists), fixed in earlier work as the KWEngine 1.1.0 switch `ResearchClock` (see `docs/RESEARCH_OVERLAY.md`; the real cause turned out to be the clock reader `0x9B4B0C`, not these lookups).

## Proof

- `python tools/validate_c42.py --single _Build/ai-candidates/compile-noon-010.big` -> **FAIL** (19 objects with the
  research queue typed INVALID); the same on `compile-noon-009`; **PASS** on `compile-noon-011`.
- `python tools/validate_c42.py compile-noon-010.big compile-noon-011.big`: `default_queue`, `source`, `ai_refs`, `diff`
  (the 19 objects differ by that one 32-bit field, -1 -> 5; no other stream asset changed, none added or removed) and
  `entries` (CSF version label only). Results in `reports/c42-validation.json`.
- All pipeline validators of the build (STATUS.json).

## Owner test

1. Skirmish on any 2-4 player map, 5+ minutes: one Hard or Brutal Nod AI (or Black Hand / Marked of Kane) and one GDI AI.
   No crash past the second harvester, the AI's first crawler and its first infantry from the Hand of Nod.
2. The AIs keep building infantry from the Hand of Nod and units from their crawlers.
3. Known and expected: no research clock over the icon on the Hand of Nod, Secret Shrine and deployed crawlers while
   they research (as in 0.1.6); the research still completes.
