# Deploy notes: descriptions overhaul (compile-112-057 TW, compile-ai-062 KW)

## Tooltip fit: the owner must check in game

Nothing in the data this project holds limits tooltip lines or characters (searched the decompiled 1.12 base and the recovered sources; the standard's 16-line and 52-character figures are the curators' proposal, not an engine limit). I cannot launch the game. **Open these and check that no line is cut off or runs past the box.**

Line counts include the Type block (2 lines: type line plus strong-vs line) and the Description lines.

| Kind | Longest texts (lines) |
|---|---|
| Units (limit 16 by standard) | MutantSalvager 16 (2 objects); MutantGhostStalker 14, GDICommando_EA 14, AlienIrradiator 14, AlienCorrupter 14; NODTiberiumTrooper 13, NODSaboteur 13, NODCyborgCommando 13 |
| Structures (no limit set) | GDICommandPost **31**; NODTechAssemblyPlant 29; NODTiberiumLiquidationFacility 28; NODSecretShrine 28; FSC_NODSupportCrawler_StructureVehicle 27; NODOperationsCenter 26; GDISpaceCommandUplink 26; GDIArmory 26 |

Distribution: units 6 to 16 lines (most 6 to 10); structures 15 to 31 lines (78 of 115 structure texts are below 20 lines). A structure over roughly 20 lines is the risk; start with GDICommandPost.
If a long text is cut, shorten the label, never touch gameplay data: labels are in `data/mod.str` (TW) and the same file feeds KW.

## Shared labels (text compromise)

Several objects point at one label, so one label has one text. Where the curators wrote different text for objects sharing a label, one text was chosen (see `STEP3_REPORT.md`, `overrides/MERGED_READBACK.md`). Fixing them properly needs the objects' `Description`/`TypeDescription` attributes pointed at their own labels, which is an object-data change and was out of scope.
