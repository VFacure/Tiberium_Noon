# Tiberium Noon: Kane's Wrath edition

Tiberium Noon is a cross-game mixed fork of Firestorm and Tiberium Resonance. This folder is its **Kane's Wrath 1.2**
edition: one standalone `Tiberium_Noon.big` on stock KW 1.2. It needs no other mod archive.

- Three main factions (GDI, Nod, Scrin) with the finished Firestorm roster, crawlers, powers, upgrades and AI.
- **Six subfactions playable again** (Steel Talons, ZOCOM, Black Hand, Marked of Kane, Reaper-17, Traveler-59).
  Each is its own entry in the skirmish Side list and plays like its main faction: same roster, spells, crawlers and
  AI. Each keeps its own name, Side and faction upgrade. The subfactions' unique stock units are not part of the player roster. See `docs/SUBFACTION_RESTORE.md`.
- Campaign (13 missions and the tutorial) and Global Conquest run on the stock maps with the mod's units.
- KW's stock main menu and front end; the in-game HUD uses the Firestorm look.
- **Silo and Growth Accelerator balance (0.1.2)**, the same as the TW edition: GDI and Nod Tiberium Silos cost 1000, build in
  10 s, have 6000 health, pay $80 per second, cap 2; the Scrin Growth Accelerator pays $40 per second ($80 with Overlord's
  Blessing), cap 4. See `docs/BALANCE_CHANGES.md`.
- **0.1.3**: crawler vehicle queues in War Factory order, the Support Crawler pool first in the Defensive Crawler,
  the GDI Support Crawler's Guardian MRT and Heavy Harvester buildable (`docs/CRAWLER_QUEUES_C36.md`); the AI's first
  crawler comes with two free silos; the AI fields its crawlers (`docs/AI_CRAWLERS.md`); tech icons and texts audited
  and fixed, same text fixes as TW 0.1.4 (`docs/TECH_AUDIT.md`).

Version: **1.0**, the first stable release (built, validated and deployed). Current build: see `STATUS.json`; changes: `CHANGELOG.md`.

## Install (owner)

Copy `Tiberium_Noon.big` and `Tiberium Noon_<version>.skudef` into
`Documents\Command & Conquer 3 Kane's Wrath\Mods\Tiberium_Noon\`, then pick **Tiberium Noon** in the KW mod launcher.
To uninstall, delete that folder.

**No DLL or engine patch is needed.** The mod is data only and runs on any Kane's Wrath 1.2 (retail, The First
Decade, Origin/EA App, Steam). One display fix lives in the optional
[KWEngine](https://github.com/VFacure/CNC3-KW_Engine_Improvements) 1.1.0 (`[Engine] ResearchClock=1`): on buildings
that both train units and research (Hand of Nod, Secret Shrine, the crawlers), it draws the research clock over the
upgrade's icon. Without it, research still works and finishes normally; only that clock is missing on those
buildings (`docs/RESEARCH_OVERLAY.md`).

## Build

Requirements: Windows, Python 3, an installed KW 1.2 (stock maps and streams are read from it, read-only), the
prepared `_Build` inputs in this folder, and the shared asset library (`../_assets`, see below).

```powershell
python ../_shared/clone_assets.py resonance-unpacked   # once: clone the third-party inputs the build reads
python Rebuild_Tiberium_Noon.py compile-noon-005
```

The build writes `_Build/ai-candidates/<name>.big` and `Tiberium Noon_<version>.skudef`;
`python tools/deploy_build.py <name>` promotes it to `build/` and installs it. It runs every validator on the way and stops
on the first failure. Promoting a build to `Tiberium_Noon.big` is a separate step. See `BUILDING.md` for the stages,
the validators, the path setting and the equivalence proofs.

## Layout

| Path | What |
|---|---|
| `Rebuild_Tiberium_Noon.py` | the whole build, one command |
| `tools/` | build stages, authoring tools, validators, traces |
| `_Build/source`, `_Build/recovered-native`, `_Build/inputs` | definitions and frozen references (XML/JSON in git) |
| `_Build/*` (rest) | prepared binary inputs and build output (local only) |
| `docs/` | how things work and why; `docs/SUBFACTION_RESTORE.md` for the subfactions (earlier work and stage B) |
| `branding.json` | the visible mod-identity strings |
| `balance-strings.json` | reviewed balance text changes in the tooltips |
| `RELEASE_FILES.md` | what this edition puts in a release |
| `SESSION_STATE.md` | running notes for agents |

## Test list for the owner

See `docs/SUBFACTION_RESTORE.md`, "Owner's live-test list".

## Notes for agents

- Internal identifiers such as `FR_*`, `FSC_*` and `Command_FR_*` are invisible to players and are kept on purpose.
- Never hand-edit a `.big`. Rebuild from source, run every validator, and compare against the previous build with
  `tools/compare_builds.py`.
- Credits: see `../CREDITS.md`.
