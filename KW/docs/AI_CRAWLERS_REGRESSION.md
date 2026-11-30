# Tiberium Noon: the AI stopped spawning its crawlers

2026-11-15, the KW maintainer. Reported by the owner after playing compile-ai-063: the skirmish AI does not spawn its
crawlers (GDI and Nod).

## Cause

**The full rebuild never compiled the AI opening plans.** `tools/compile_core.py --full` builds `Static.xml` from
three inputs only: the frozen golden index, the recovered-native declarations, and `kw-generated/CrawlerAI.xml`.
The 32 skirmish opening plans (`SkirmishOpeningMove`, 16 GDI and 16 Nod, including the PVE variants) that carry the
crawler order lived only in the delta overlay `_Build/source/OpeningCrawler042.xml`. That file was compiled by the
old incremental AI-delta builds (`compile_ai_delta.py`, up to compile-ai-056). The first full from-source rebuild
(compile-ai-060) and every one after it (061, 062, 063) took the plans from
`_Build/recovered-native/SkirmishOpeningMove/*.xml`, which are the stock Firestorm plans:

* no `FR_OpeningCrawlerDispatchGDI/NOD` order, so nothing asks the yard to build the dispatch helper that spawns the
  random deployed crawler (`FR_OCL_SelectInitialCrawlerGDI/NOD`);
* the Nod plans still order `NODDropZone`, which the Nod yard stopped building in earlier work, so that order can never run.

With no opening crawler there is no first AI-owned crawler, so none of the follow-on AI machinery starts either
(the controller seeds `FR_AIController*`, the free uplink and weapon grants, the paid research).

### Evidence

* Compiled `compile-ai-063-core/Static_mod.bin`, plan assets read with `tools/manifest.py`:

  | plan | bytes | contains `FR_OpeningCrawler` | contains `NODDropZone` |
  |---|---|---|---|
  | `SkirmishOpeningMove:GDIStandardCrane_FS` | 1108 | no | no |
  | `SkirmishOpeningMove:NODStandardCrane_FS` | 1108 | no | **yes** |
  | `SkirmishOpeningMove:NODBrutalCrane_FS` | 1208 | no | **yes** |

  The four dispatch objects, both `Command_FR_OpeningCrawler*` commands and both `FR_OCL_SelectInitialCrawler*`
  OCLs *are* in the core (they come from `CrawlerAI.xml`); only the plans that use them are missing.
* `recovered-native/SkirmishOpeningMove/*.xml`: 0 occurrences of `FR_OpeningCrawlerDispatch`.
  `OpeningCrawler042.xml`: 32 (one per plan). `Static.xml` has no include of `OpeningCrawler042.xml`.
* `PORT_BALANCE_LOG.md`: builds 058 and 059 failed because `Static.xml` is regenerated from the frozen
  golden index; 060 was the first full rebuild. The last owner-observed good state (`0affe29b`, "an AI-owned
  offensive crawler", README) was an incremental delta build that did include the overlay.
* The 32 overlay plans are the stock plans with exactly one change each: the first power-plant order is replaced
  by the dispatch order (same order count, same attributes), plus, for Nod, `NODDropZone` replaced by
  `NODWarmechFacility`. Checked field by field against `recovered-native`.

## Suspects examined and excluded

| Suspect | Result |
|---|---|
| (a) earlier work (`5012b495`): `Upgrade_FSC_FreeCrawlerChosen` granted by the retire token instead of the choice token | **Excluded as the cause.** The choice token exists only when the free-crawler power runs (the human's choice, or the hidden provider); it moves the grant by one frame. The AI opening path does not use it: the plan builds the dispatch helper, which fires `FR_OCL_SelectInitialCrawler*` about 7 s later (build time) and only checks that `Chosen` is *not* held. Both before and after earlier work the upgrade is already granted long before that. The KWEngine note `KW_CRASH_20261115.md` also shows an earlier change did not stop the crash (second crash on compile-ai-061), the guard does. Earlier work is harmless and stays; reverting it is not needed and would not restore the AI. |
| (b) earlier work (`748d2bc5`): Drop Zone removal, `Command_FR_OpeningCrawlerNOD` in Nod yard slot 4, plan edit | The *source* is right (overlay plans use `NODWarmechFacility`, the dispatch command is in the yard sets, both checked in `assets/`). It was the **delivery** of the plan edit that failed, see the cause. The slot move is not involved (GDI is broken too, its command did not move). |
| (c) earlier work (`dfa07031`) merge of 153 TW assets | No KW-only AI file was overwritten or dropped: `FR_AIController*`, `kw-generated/CrawlerAI.xml`, the dispatch objects/commands/OCLs and the opening-plan source are unchanged since `0affe29b` apart from the intended edits (the grep of changed files that mention `FR_AI`/`FreeCrawler`/`FR_OCL`/`OpeningCrawler` lists only the tokens, the Nod yard sets, `NODPurifier` (line endings and one balance armor name) and `Static.xml`). The one the earlier effect is the one in the cause: the first full rebuild. |
| (d) descriptions, sounds, UI builds | They changed no AI file (diff 062 to 063 per `FINAL_BUILD_063.md`: 101 sound-only GameObjects and UI atlases). |
| (e) KWEngine `FastConditionEvents` / `UpdatePrefetch` | No way found that they decide AI orders; both are claimed result-neutral in `NEUTRALITY_KW.md` and were not changed. Not the cause here: the defect is visible in the data, in the compiled plans. No engine code touched. |
| Scrin | Scrin has no opening plan overlay (the 32 plans are GDI and Nod). Its route is the seeded controller `FR_AIControllerAlien` (`OCL_FR_InitControllerAlien`, seeded from the converted `AlienMCV`/`AlienDronePlatform`/beacon objects) and the `FR_AIFreeAlienMobilePortals` power. Those are in `CrawlerAI.xml` and the `kw-converted` files, which the build does include; unchanged by this item. |

## What was changed

1. `_Build/source/kw-generated/OpeningPlans.xml` (new, authored): the 32 plans, extracted verbatim from
   `OpeningCrawler042.xml`.
2. `tools/compile_core.py`: includes `OpeningPlans.xml` and skips the `recovered-native/SkirmishOpeningMove` files
   of the same ids, so each plan is defined once. Nothing else in the pipeline changed.
3. No gameplay number, command set, object or upgrade changed. Human players are not affected: only the AI's
   opening orders change, and only for the 32 plans that already existed.

## Verification

Statically verified (see `docs/FINAL_BUILD_064.md` for the build results):

* the compiled plan assets of the new core contain the dispatch order, and the Nod plans no longer order
  `NODDropZone`;
* every compiled plan id still resolves and the plan count is unchanged;
* the pipeline validators (runtime closure, campaigns, command queues, source parity, presentation).

Not verified, needs a live skirmish (the owner plays; the AI path was never provable offline):

* that the AI GDI and Nod actually spawn their deployed crawler at the start and then research and produce;
* that the Nod AI's Warmech Facility order is accepted at time 0 (it works in the TW build);
* Scrin AI crawler/portal behaviour.
