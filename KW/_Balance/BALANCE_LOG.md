# Port of the TW balance overhaul to Tiberium Noon

Started 2026-11-13. Rollback build: `compile-ai-056` (installed SHA-256 22a7cefb977bd429354640712c5682fc53d832f9681658aec3b0d23aef1e8d08), kept at `_Build/ai-candidates/compile-ai-056.big`.

## Method
KW `_Build/source/assets` is a copy of the TW addon source (`Tiberium_Noon_TW/_AddonBuild/source/assets`) plus KW-only edits (XML header, AI-controller modules left out, KW crawler/MCV files). The overhaul was ported with a 3-way merge per file: base = TW source at commit 26e42de (pre-overhaul), ours = KW file, theirs = TW HEAD, with the TW `FR_AI*`/`OCL_FR_*` module lines removed from base and theirs (KW carries its AI through its own files). All 153 changed TW files merged with zero conflicts.

## Ported
- 153 changed TW assets (armor templates, weapon templates, the AttributeModifier, ~100 GameObjects) merged into KW.
- 54 native-name armor/weapon overrides (LASER/BLAST rows, sonic and flame weapons as BLAST, Flame Tank scalar, Black Hand, Juggernaut launcher, Zone Raider/Shatterer sweeps, Disruptor, Grenadier, Incinerator Tower, Mobile Artillery) copied into `assets/`, and the `Static.xml` includes pointed from `../inputs/tw-golden/<name>` to `assets/<name>` (golden files themselves untouched).
- New armor `FSC_GenericWalkerArmor_GDIMastodon` added to `Static.xml`.
- The Drop Zone removal and AI opening relocation were already in KW (commit 748d2bc5).

## Not ported
- TW-only start objects (`*DeploymentDropPod*`, `AlienDeploymentMeteor*`, `NODDeploymentBurrowPod*`): KW has its own kw-converted equivalents; not balance.
- KW-specific files that differ from TW by design: MCVs, Construction Yards, Delivery crawlers, Deployment Pod Beacons, Alien Drone Platform, crawler `AISpecialPowerUpdate` entries, High Confessor `SkirmishAIInformation` line.

## Build, deployment, rollback
- Build `compile-ai-060` (full rebuild; builds 058 and 059 failed closure validation because the new armor `FSC_GenericWalkerArmor_GDIMastodon` is not in the frozen golden index that `compile_core.py` regenerates `Static.xml` from; fixed by an explicit extra include in `tools/compile_core.py`).
- SHA-256 `d24f0c8c7b7eedff93a1ec26eb70fc96ee7d933bef84928d1b8f867e7672540c`. Deployed to `Documents\Command & Conquer 3 Kane's Wrath\Mods\Tiberium_Noon\KW\Tiberium_Noon.big` (hash verified; project root copy identical).
- Validators: runtime closure, 13 campaigns + tutorial, 229 command queues (0 differences), source parity (5579 assets, 0 unexplained), presentation (0 missing): all passed. A scan of the changed source found no Range/Distance value changed.
- Rollback: copy `_Build/ai-candidates/compile-ai-056.big` (SHA-256 22a7cefb977bd429354640712c5682fc53d832f9681658aec3b0d23aef1e8d08) over the installed `Tiberium_Noon.big`.
- Cleanup: 98 superseded build folders and 3 old BIG files deleted, 40.24 GB freed (plan and sizes in `reports/m13-cleanup-plan.txt`).

## For the owner to check in play (not live-tested)
- GDI Mastodon (new armor class, HP and cannon), Mammoth, Flame Tank, Black Hand, Juggernaut, Specter/Basilisk, Scrin units, Underminer, Shard Walker, Stealth Tank price.
- LASER/BLAST damage against every armor; sonic and flame weapons as BLAST.
- Nod Drop Zone is no longer buildable; the AI opening crawler button.

## Follow-up: compile-ai-061 (2026-11-15)
The free-crawler choice crashed KW (stock use-after-free in `AiOrdersManager`, triggered by the synchronous `Upgrade_FSC_FreeCrawlerChosen` grant). The grant now comes from the deferred retire token. compile-ai-061 is installed (SHA-256 da3773920979ecec2fba2c34a8d07fade960fd532da92b329bac7e6a91886f04). The rollback is now `_Build/ai-candidates/compile-ai-060.big`; 056 was deleted.
