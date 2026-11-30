# R13 - Hide the AI opening-crawler button from humans

Outcome: **investigated, not changed.** No asset was edited, so there was no rebuild, deploy or hash check. Deployed build 055 is untouched. `KW` is untouched for the same reason.

## What the data allows

1. **No visibility option exists.** `LogicCommandOptions` holds only `NEED_TARGET_*`, `FIRED_BY_SCRIPT`, `OPTION_ONE/TWO/THREE`, `AUTO_ABILITY_TRIGGERED`, `NEED_TARGET_POS` and `OK_FOR_MULTI_EXECUTE`. None hides a button or restricts it to AI players. The yard's UI button is stock-driven from the built object's portrait, and the addon has no UI `CommandButton` for this command.
2. **No AI-only player flag exists at time 0.** The AI builds `FR_OpeningCrawlerDispatchGDI/NOD` with `Order Time="0s"` (`SkirmishOpeningMove`, ~16 plans per faction in `OpeningCrawler042.xml`). The player upgrades the addon has are not AI-specific:
   - `Upgrade_FR_AIControllerCreated` is granted by `FR_AIController*`, which every player gets, because 1-3 s after any unit spawns it runs `OCL_FR_InitControllerGDI`. Humans get it too.
   - `Upgrade_FR_AIChoice*` is granted only through `AISpecialPowerUpdate` (AI only), but only after the controller exists and its 3 s update runs. That is after the 0 s order.
   - `Upgrade_FR_CampaignAIBlocked` marks campaign AI, the opposite set.
3. **A prerequisite would not hide the button.** A `GameDependency` upgrade requirement on the dispatch object would grey it out for humans, not remove it. It would also hold the AI's 0 s order until the upgrade arrives, and the engine's retry behaviour for a failed opening `Build=` order is not documented.
4. **An AI-only yard is a large change.** The AI's yard comes from `SpellMakesAStructure="GDIConstructionYard"`, the same template humans get. A separate AI yard needs a `ReplaceSelfUpgrade` clone, and every prerequisite, script and `EquivalentTo` that names the yard would have to follow it. That changes AI behaviour, which this item forbids.

## Decision

The safe options all need the owner's call and a live test, as `DECISIONS.md` already records. I added the three options and a recommendation there. No gameplay number or AI behaviour was changed.

## What a live test must look at (if a change is approved)

- Human GDI and Nod yard: no second power plant button, and nothing buildable in the last slot.
- Skirmish AI (GDI and Nod, a few opening plans): the first power plant still lands at the start and one random deployed crawler appears beside it.
- PVE yard sets mirror the main ones and must change together.
