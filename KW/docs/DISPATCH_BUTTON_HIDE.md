# The AI crawler-dispatch button is hidden from human players (KW, compile-ai-071)

KW port of the TW change. The cause, the engine evidence, the mechanism and its limits are in
`Tiberium_Noon_TW/_Balance/DISPATCH_BUTTON_HIDE.md`. Short version: an earlier change moved the Nod dispatch command to
the last slot, but the last slot is visible in both GDI and Nod yards, so the extra power plant icon stayed. Now the
human yard sets do not contain the command at all, and AI yards get it back.

## KW specifics

- **Engine.** `cnc3ep1.dat` 1.2 has the same grant routine at `0x5703C1` (the TW routine is at `0x569708`; KW's enable byte is at `+0x1E6`) and the same eight names at
  `0xA34ED8`..`0xA34FA4`. KW already relied on it: the `FR_AIController*` objects deploy the AI crawler on
  `Upgrade_Easy/Medium/HardAI*` (`kw-generated/CrawlerAI.xml`).
- **Brutal.** KW's data, like TW's, declared only Easy, Medium and Hard. `Upgrade_BrutalAISinglePlayer/MultiPlayer`
  are now declared in `kw-generated/CrawlerAI.xml`. Pre-existing gap, **not changed** here (out of scope): the
  `FR_AIController*` crawler-deploy upgrades still list only Easy/Medium/Hard, so a Brutal KW AI does not take that
  path. Logged in `ROADMAP.md`.
- **Files** (`tools/author_aihide_071.py`):
  - `_Build/source/assets/LogicCommandSet_{GDI,NOD}ConstructionYard[PVEGameMode]CommandSet.xml`: dispatch removed, last entry.
  - `_Build/source/kw-generated/CrawlerAI.xml`: the four `FR_AI_` sets (the previous lists) and the two Brutal
    templates. New assets live here because `compile_core.py` builds `Static.xml` from the frozen golden index.
  - `_Build/source/kw-converted/render_GameObject_*ConstructionYard*.xml` (what the core compiles) and their twins in
    `_Build/source/assets`: one `CommandSetUpgrade ModuleTag_FR_AIDispatchCommandSet`.
  - `reports/command-queue-overrides-057.json`: the four reviewed yard overrides no longer add the dispatch.
- **Build.** Full rebuild `python Rebuild_Tiberium_Noon.py compile-ai-071`, every pipeline validator, then
  `tools/validate_c30.py` (report `reports/c30-validation.json`). Results and hashes are in `README.md` and `STATUS.json`.

## What the owner should test

The same as TW: human GDI and Nod MCV/yard in skirmish and campaign show no extra power plant icon; GDI and Nod AIs
(Brutal included) still get their one deployed opening crawler; Scrin and the post-free-crawler menu are unchanged.
