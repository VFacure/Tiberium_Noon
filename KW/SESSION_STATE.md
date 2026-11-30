# Tiberium Noon (KW) - session state

Notes kept as the work goes, so a restart loses nothing. Newest at the bottom.

## 2026-11-19

### Repository
- 00:40 Repo root created: `Tiberium_Noon/.git`, root README, CREDITS.md, .gitignore, .gitattributes. Private GitHub repo
  `VFacure/Tiberium_Noon` created and pushed (commit 9872091). Description and topics as the owner asked.

### Move (owner amendment 2)
- 01:05 Everything of the predecessor KW project except its `.git` was moved into `Tiberium_Noon/KW/` (same-drive renames).
  Verified: 56,684 files, 13,524,048,508 bytes before and after, same inventory, 203/203 SHA-256 sample equal
  (`docs/move-verification.json`). The old folder keeps only its `.git`.
- Earlier partial copies (made before amendment 2) were set aside in `Tiberium_Noon/_kw_copy_tmp` (48,346 files,
  5,995,659,941 bytes, byte copies of files that now live in KW). To be deleted after stage A builds (logged in FORK_PLAN).
- 01:15 Historical material (old round reports, deploy/launch/diagnostic tools, old cleanup and final-build notes, the 4K
  launcher, old diagnostics) moved to `KW/_archive/` (git-ignored, nothing deleted). List: `_archive/ARCHIVED.json`.
  `_Build/followup-035-baseline` was moved back: the source-parity report points into it.

### Shared assets (owner correction 2)
- The Unpacked folders stay where they always were; nothing of them was moved by the KW maintainer.
- `_assets/` is a cloned library. KW reads only `Tiberium Resonance Unpacked/Unpack/references/TW/*.manifest`; cloned with
  `tools/clone_assets.py` to `_assets/resonance-unpacked/Unpack/references/TW` (35 files, 30,583,141 bytes, verified).
  Manifest: `_assets/MANIFEST/resonance-unpacked.json.gz`. Path setting: `tools/noon_paths.py`.
- Nothing in KW reads any other mod folder.

### Rebrand (stage A)
- Old names scrubbed outside `_archive` (32 files; grep empty). Files renamed: `Rebuild_Tiberium_Noon.*`, docs without the
  old prefix, balance log into `docs/BALANCE_LOG.md`.
- Visible strings: the only mod-identity string in the CSF was `Version:Format2` (" Firestorm V1.12"); now
  " Tiberium Noon v0.1.0" via `branding.json`.
- Packaging: every build goes to `_Build/builds/<name>.big`; skudef `Tiberium_Noon.skudef` = `mod-game 1.2` + `add-big Tiberium_Noon.big`.
- Internal identifiers (FR_*, FSC_*, Command_FR_*) are kept: renaming them is not needed and risks the AI and the stream.

### Builds
- 01:25 Stage A full rebuild `compile-noon-000` started from `Tiberium_Noon/KW` (log `_Build/compile-noon-000.log`).
- 01:26 Stage A `compile-noon-000` built (7a352717...). Proven against the predecessor's last build: gameplay stream
  45263/45263 assets, cdata 5922/5922, streams 26/26 payload-identical; only the version label and an INI comment differ
  (`reports/stage-a-vs-072*.json`). Committed and pushed in three parts.
- Order 4: `Projects/Resonance_FreeCrawler` deleted after the safety check (`docs/FREECRAWLER_DELETION.md`, 7.8 GB freed).
  The temporary pre-move copies deleted (6.07 GB freed).

### Stage B
- Root cause (`docs/SUBFACTION_RESTORE.md`): subfaction players stayed on their native side while all their production
  is main-family objects (side GDI/NOD/Alien); the stock subfaction AI therefore had nothing it could build. The alias
  file was also stale (old MCV AI seed).
- Fix: templates selectable on the family side (`author_kw_player_templates.py`), aliases regenerated from the current
  main objects on the family side (`author_campaign_structure_aliases.py`); both are pipeline steps now.
- 02:05 `compile-noon-001` built (f1485008...), all validators pass, `validate_subfactions.py` all passed.
- 02:13 Deployed to `Documents/.../Mods/Tiberium_Noon` (`reports/deployment-0.1.0.json`). Star smoke-tests it.

## 2026-11-19: subfactions not selectable in the real game

- 08:25 Live, deployed `compile-noon-002`: the Side dropdown lists Random, GDI, Nod, Scrin only.
- 08:35 Cause proven live. KW lists one skirmish faction per PlayerTemplate Side, and stage B had put the subfactions on
  their family's Side. A 12 KB overlay that changes only the six Side lines shows all nine
  (`reports/live-c34/05-*.jpg`). Engine side-name to faction-id chain: `cnc3ep1.dat` 0x5408F8.
- Fix: native Side kept (`author_kw_player_templates.py`); the family's 12 skirmish personalities and their opening
  moves copied onto each subfaction Side (`author_subfaction_ai.py`, new pipeline step, `SubfactionAI.xml`).
  `validate_subfactions.py` gained `side_list` (what the game shows) and checks the subfaction-side AI in the stream.
- 08:57 `compile-noon-003` built (63396c16...), all pipeline validators and all seven subfaction checks passed. Against
  noon-002: 0 stream assets changed, 168 added.
- 08:59 Deployed (`reports/deployment-0.1.1.json`; noon-002 kept as `*.rollback`).
- 09:05 Live, deployed noon-003: all nine factions listed; Steel Talons human gets the Firestorm start; Black Hand AI
  builds a full base. Screenshots in `reports/live-c34/`. Live-test tools: `tools/live/`.

## 2026-11-19: silo and Growth Accelerator balance (KW port of TW)

- 11:15 KW's own values read first: identical to TW's "before" (silos 500 / 5 / 3000 / 40 per s / cap 8; accelerator
  1500 / 15 / 3000 / 80 per s / cap 4, Overlord's Blessing x2). No difference from TW to report.
- Change in the mapped compile inputs (`kw-converted/render_*`), not the frozen accepted source:
  `tools/author_balance_c35.py --write` (11 fields, old values asserted) + `reports/balance-c35-approved-fields.json`,
  accepted by `validate_gameplay_source_parity.py`. Strings: `balance-strings.json`, applied by `build_kw_localization.py`.
  Subfaction aliases regenerate from the main objects on every build, so they inherit it.
- 11:28 `compile-noon-004` built (e6eb7c02...), all pipeline validators passed. New `tools/validate_balance_c35.py`:
  6/6 checks passed against noon-003 (9 stream assets changed, field bytes only).
- 11:31 Deployed (`reports/deployment-0.1.2.json`; noon-003 kept as `*.rollback`).
- Live, real game: nine factions listed; Steel Talons silo tooltip $1000 / 0:10 / $80 per second; two silos pay +80;
  third refused. Screenshots `reports/live-c35/`. Accelerator income and silo health left to the owner's test.
- Cleanup: superseded builds deleted by plan (compile-ai-071/072, noon-001/002 bigs; ai-072 and noon-000..003
  core/modes), 11.36 GB freed, logged in `reports/cleanup-c35-plan.json`. Kept: noon-004, noon-003 (rollback),
  noon-000 (stage A baseline for validate_subfactions.py).

## 2026-11-19: crawler queues, tech audit, AI opening silos, KW AI crawler route

- 14:00-14:55 First session: noon-004 live (`reports/live-c36/`): Support Crawler MRT/Harvester greyed; AI never gets
  its first crawler. Data authored by `tools/author_c36.py` (queues, order proxies, silo OCLs, AI deploy power, icons,
  Centurion row). The PC restart killed the session mid-build (mode compile exit 0xC000026B, empty logs).
- 15:24 Resumed `compile-noon-005` from `compile_modes.py`: mode compile passed. `validate_gameplay_source_parity.py`
  taught the reviewed the earlier queues and `reports/c36-approved-fields.json`.
- 15:40 Audit correction: fault (c) does exist in KW (Mammoth Tank and Mammoth Tank MK.II show Rail Guns; text listed
  only Rail Accelerators). TW 0.1.4's text fixes ported, each checked against KW data: `tools/author_tech_text_c36.py`
  -> `tech-strings-c36.json` (57 labels: 24 lines added, 42 "(Tank Armory)" -> "(Tech Center)"; 5 TW edits not
  supported by KW data, listed in `docs/TECH_AUDIT.md`). Applied by `build_kw_localization.py`; rebuilt from there.
- 15:46 `compile-noon-005` (0f65dd91...). `validate_c36.py` ALL PASS; pipeline validators pass; subfactions pass
  except isolation (an earlier change intended changes only).
- 15:48 Deployed (`reports/deployment-0.1.3.json`; noon-004 kept as `*.rollback`). Cleanup: noon-003 big and noon-004
  core/modes deleted by plan, 2.56 GB freed (`reports/cleanup-c36-plan.json`).
- Live checks PENDING (owner needs the PC): listed in `STATUS.json` `live_tested.pending`.

## 2026-11-19: approved tech coverage, text-only claims, Air Supremacy removed, Jump Jets

- 19:32 Relaunched session; the earlier the earlier session (17:32) had left no work in the tree. No live testing (owner on the PC).
- 19:33 All data authored by `tools/author_c37.py` (asserted anchors, refuses to edit twice): 47 files, 79 object edits,
  2 queues, 43 labels; records `reports/c37-*.json`, `tech-strings-c37.json`, `kw-generated/TechCoverageC37.xml`.
  Hooks: `compile_core.py` (`C37_REMOVED`, new include), `build_kw_localization.py`, both queue/parity validators.
  `tools/kw_source_resolve.py` answers "which file does the build compile this asset from".
- Findings: the Zone Defender already has Jump Jets in KW. Owner decisions 2, 3, 6, 7 (Blink Packs, Black Templars,
  Sonic Weaponry, Stealth Generators) already work in the data: the gates sit in SpecialPower/Upgrade templates, on the
  squad, or on the deployed form, which the earlier audit did not follow (audit fixed). Only Ion Atmosphere needed wiring.
  The Kodiak's HE Ammo and the Saboteur's Blue Tiberium Core were text-only (removed); Engineer Battle Drones, Power
  Plant Blue Tiberium Core and Disruption Tower Disruption Modules are real (kept).
- The shared coverage analyzer reads stale `source/assets` duplicates over the compiled renders, and caches in the
  system temp: the edits were mirrored onto the duplicates (`--mirror-assets`, not compiled) and the analyzer re-run
  with a private temp. Every proposal unit is at two or more (`reports/tech-coverage-c37-KW.json`).
- 19:33 `compile-noon-006` started (branding 0.1.4).
- 20:01 `compile-noon-006` built (3a169f4d...), all pipeline validators passed. `tools/validate_c37.py` ALL PASS against
  noon-005. Subfactions pass except isolation (accumulated intended changes). Audit: no open owner decision.
- 20:05 Deployed (`reports/deployment-0.1.4.json`; noon-005 kept as `*.rollback`). Cleanup: noon-004 big and noon-005
  core/modes deleted by plan, 2.56 GB freed (`reports/cleanup-c37-plan.json`).
- Live checks PENDING: `docs/TECH_COVERAGE_IMPLEMENTED.md` (end).

## 2026-11-20: Jump Jets usable + fumes, research clock, AI roster

- 00:33 Resumed (the 23:55 session stopped at the usage limit having changed nothing). No live testing (owner on the PC).
  (D) Disruption Tower dropped by the owner's correction: not touched.
- (J) Cause: an earlier change added only the chained `Command_ZoneTrooperSquadFireJumpJets`; KW has no button for it. Stock
  `GDIZoneTrooperSquadCommandSet` (decoded) also holds `GetToJumpJetRange`, the clickable one. Fix and jump draw states
  with the stock Zone Trooper fumes: `tools/author_c38.py`. All other jump units checked (docs/JUMP_JET_FUMES.md).
- (P) Cause: `complete_gold_hud_ui.py` auto-copy compared RGB only and pasted a transparent Firestorm cell over KW's dark
  timer-overlay cell (geometry 101). Opacity guard added (docs/RESEARCH_OVERLAY.md). Not the crawler research fix.
- (A) TW and KW AI data equivalent at every layer checked (docs/AI_ROSTER.md, `tools/dump_ai_roster_c38.py`); open, live.
- 02:33 `compile-noon-007` started; killed at 90 min in the parity validator (machine shared with TW verification),
  resumed from there; 03:08 built (eb54c554...), all pipeline validators pass. `tools/validate_c38.py` ALL PASS.
- 03:20 Deployed (`reports/deployment-0.1.5.json`; noon-006 kept as `*.rollback`). Cleanup: noon-005 big and noon-006
  core/modes deleted by plan, 2.56 GB freed (`reports/cleanup-c38-plan.json`).

## 2026-11-20: KW 0.1.6

- Localisation sweep: `tools/author_m32.py` writes `tech-strings-m32.json` (62 labels; TW decisions reduced to fragments and applied to the KW live text, KW sweep texts for the rest, Disruption Tower removed from the Disruption Modules texts); applied by `build_kw_localization.py` after earlier work. Battle Drones kept (the repair drones the Engineer, MRT, Orca and production structures spawn carry the gun). Blink Packs adds the Conqueror Battleship; EMP Retrofitting adds the Cyborg Decimator.
- UI palette: see `docs/UI_PALETTE.md` (six subfaction tint rows in `_FS`, atlas cells copied, navy Scrin swirls to purple; stock `InGameUISettings` not overridden, radar trim not identifiable).
- `compile-noon-008` built (ef21526d...), all pipeline validators pass; `tools/validate_m32.py` ALL PASS. Deployed (`reports/deployment-0.1.6.json`, noon-007 kept as `*.rollback`). Cleanup: noon-006 big and noon-007 core/modes deleted by plan (2.56 GB, `reports/cleanup-m32-plan.json`).

## 2026-11-20: KW 0.1.7

- (P) Cause read from `cnc3ep1.dat` 1.2: the object's queues sit in a map keyed by Type and the command bar asks for the
  first (lowest) one, so a unit queue always hides the UPGRADE queue. Research queue Type -> INVALID on the Hand of Nod,
  its PVE copy, the Secret Shrine, six crawlers and six AI crawler copies (`tools/author_c39.py`; docs/RESEARCH_OVERLAY.md).
- (J) the earlier states sat after the draw's transition states; moved to the stock position; TW lifetime override on the
  five jump templates (docs/JUMP_JET_FUMES.md).
- (A) Only the five vanilla skirmish personalities, for all ten sides, carrying the Firestorm reworks
  (`author_subfaction_ai.py`; compile_core skips the Firestorm ones). First build attempt failed: Random pointed at the
  per-faction Firestorm ids; now remapped. Epic bias: data findings only, tuning waits for the TW maintainer (docs/AI_PERSONALITIES.md).
- `compile-noon-009` built (7968c622...), all pipeline validators pass; `tools/validate_c39.py` ALL PASS. Deployed
  (`reports/deployment-0.1.7.json`, noon-008 kept as `*.rollback`). Cleanup: noon-007 big and noon-008 core/modes deleted by
  plan (2.56 GB, `reports/cleanup-c39-plan.json`).

## 2026-11-20: KW 0.1.8

- Cause of the AI's epic/heavy-unit bias, found (docs/AI_PERSONALITIES.md): the AI data is the same as TW's (personalities,
  Firestorm states, KW/TW stock states and budgets decompiled and compared); the engine is not. KW 1.2's unit builder
  sorts its candidate lists by the low 32 KindOf bits (`0x806871`/`0x8069bc` -> `std::sort 0x8051ff`), TW 1.9 does not, and
  the shared Shape pick anchors BEST on the list's first entry. Firestorm's Hard/Brutal "BEST 0.25" therefore picks the top
  KindOf class (PRELOAD/SIEGE/HUGE/AIRCRAFT: heavy, siege, epic units) in KW. Reproduce: `tools/analyze_unit_builder_c40.py`.
- Fix, data route (no engine hook needed; every lever verified in the engine code): `tools/author_subfaction_ai.py`
  `tune()`: Hard/Brutal MIDDLE 2; UnitOverride mix per family with every roster unit (exact probabilities); builder epics
  -1% until 15:00 (`TN_<family>LateEpic` 6%); epic team states as `_TN` copies with TimerHeuristic 900s; mega-rush
  openings without epic orders. Dump: `tools/dump_ai_build_c40.py`.
- `compile-noon-010` built (6cfcb563...), all pipeline validators pass; `tools/validate_c40.py` ALL PASS. Deployed
  (`reports/deployment-0.1.8.json`, noon-009 kept as `*.rollback`). Cleanup: noon-008 big and noon-009 core/modes deleted by
  plan (2.56 GB, `reports/cleanup-c40-plan.json`). Backlog item removed. OWNER TEST: live AI game.


## 2026-11-21 -> KW 0.1.10

- crash root cause = the earlier research queues typed INVALID became the AI's default production queue (docs/CRASH_C42.md); `tools/author_c42.py`, `tools/validate_c42.py`.
- `tools/author_c43.py` (all tweak items, queue order), `tools/c43_queues.py` (master-order model), `tools/validate_queue_order.py` (pipeline), `tools/validate_c43.py`. Docs: `docs/BALANCE_0.1.10.md`, `docs/QUEUE_ORDER.md`.
- One build `compile-noon-012` (0.1.10), all validators green, deployed 21:15 (rollback = 0.1.8). Owner test pending (no worker boots the game).

## 2026-11-22 -> KW 0.1.11

- `tools/author_c45.py` (six restored spells), shared doc `_shared/docs/SPELL_PARITY.md`, validator `_shared/tools/validate_spell_parity.py`. Earlier work: `tools/author_c46.py`, `tools/c46_sides.py`, `tools/validate_c46.py`, `docs/SUBFACTION_UPGRADES.md`.
- One build `compile-noon-013` (0.1.11), validators green, deployed 15:56 (rollback 0.1.10). `validate_c42.py` now finds the research-queue field by context (an earlier change moved it). Owner test pending.

## 2026-11-30 -> KW 0.1.13

- Free crawlers in campaign: the human free powers forbade `Upgrade_FR_CampaignAIBlocked` (the campaign AI block, granted by a helper in each AI default team); now only the pick (`Upgrade_FSC_FreeCrawlerChosen`) disables them. Temple Prime hands the player's default team (with the providers) to PlyrNOD_D for good; `tools/kw_provider_keep.py` (in `patch_kw_campaigns.py`) hands the providers straight back. No single first-objective trigger was found in the data; see docs/C109_CRAWLERS_AND_GHOSTS.md.
- Formation ghosts: the Wolf's preview was its body mesh (tangent frame, body UVs); 21 other units used mod body models as ghosts. All 22 now use the matching stock previews. `DO_NOT_TRANSFER` on the AI block is set in source but KW's compiled UpgradeTemplate carries no option bits (all-zero payloads, even for upgrades that always had it).
- `tools/author_c109.py --write` (applied), `tools/validate_c109.py` (pipeline, ALL PASS). `compile-noon-015` (675b4dff...), every validator green, deployed 01:12 (rollback 0.1.12). `tools/compare_builds.py` hashes bin/imp/relo only, so it does not see reference-only changes (the 22 ghosts): checked by reference hash instead. Cleanup: noon-013 big, core and modes deleted by plan (2,554,797,134 bytes, `reports/cleanup-c109-plan.json`). Owner test pending.

## 2026-11-30 -> KW 1.0

- Version 1.0 everywhere the edition records it (`branding.json` in-game string ` Tiberium Noon V1.0`, STATUS.json, README); the skudef carries no version. New `CHANGELOG.md` with the 1.0 entry (everything since the fork).
- `compile-noon-016` (588ca01d...), every pipeline validator green; gameplay stream 45368/45368 equal to 0.1.13 (`reports/c110-compare-015-016.json`; map stream files differ only in container bytes, their 1188 assets equal). Deployed 02:37 (0.1.13 kept as `*.rollback`). Release copies `build/release/Tiberium_Noon_KW.big` + `.skudef` + SHA256SUMS (not split, under 2 GiB); RELEASE_FILES.md updated.
- Cleanup by plan (`reports/cleanup-c110-plan.json`): noon-000/010/012/014 bigs and noon-012/014 core and modes, 7,940,526,829 bytes freed. Kept: 016 (current), 015 (rollback).
