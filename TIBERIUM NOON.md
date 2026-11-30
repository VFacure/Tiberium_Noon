# Tiberium Noon: how the project is built and organized

> **Last updated:** 2026-11-19. Describes the repository at commit `9872091`
> plus the work in flight that day (the `KW/` and `TW/` moves, the first `_assets` clone and the first builds).
> Anything marked **planned** did not exist yet when this was written. Check the date: if the tree has moved on,
> the editions' own `SESSION_STATE.md` files are newer than this page.

Welcome. This page is for the owner and for any agent who opens this repository cold, on any model. It explains what
Tiberium Noon is, where it came from, where everything lives, who works on what, and the rules that hold it together.
It doesn't replace the editions' own docs. It tells you which ones to read and in what order.

## Contents

1. [What Tiberium Noon is](#1-what-tiberium-noon-is)
2. [The family tree](#2-the-family-tree)
3. [Repository map](#3-repository-map)
4. [The two editions](#4-the-two-editions)
5. [Shared folders and the assets policy](#5-shared-folders-and-the-assets-policy)
6. [Builds, versions, releases and deployment](#6-builds-versions-releases-and-deployment)
7. [The history in brief](#7-the-history-in-brief)
8. [What the predecessors changed (the gameplay you inherit)](#8-what-the-predecessors-changed-the-gameplay-you-inherit)
9. [Conventions](#9-conventions)
10. [Working on the project](#10-working-on-the-project)
11. [The final cleanup](#11-the-final-cleanup)
12. [Open items and known limits](#12-open-items-and-known-limits)

---

## 1. What Tiberium Noon is

Tiberium Noon is a **cross-game mixed fork of Firestorm and Tiberium Resonance** for *Command & Conquer 3: Tiberium
Wars* (TW) and *Command & Conquer 3: Kane's Wrath* (KW). It started on **2026-11-19**.

- **One private repository:** `VFacure/Tiberium_Noon` on GitHub, checked out at `Projects/Tiberium_Noon/`.
- **Two completely separate projects inside it**, side by side: `TW/` (the Tiberium Wars edition) and `KW/` (the
  Kane's Wrath edition). Each has its own sources, tools, docs, tests, version and build. Neither builds from the other.
- **One standalone archive per edition:** `Tiberium_Noon.big` plus a launcher `Tiberium_Noon.skudef`. No other mod
  archive is needed on top of the stock game.
- **Every stable release carries the files of both editions.**

**Why a fork, and why a single `.big`.** The predecessors were add-ons layered on someone else's base archive. That
locked the owner out of the things the base archive owned, campaign missions above all, and layering made the project
hard to maintain. The two predecessor mods had also become, in the owner's words, "pretty much exactly the same" in
roster and design. So both lines were folded into one project with one standalone archive per game, where everything is
ours to change.

## 2. The family tree

```mermaid
flowchart TD
    FS["Firestorm 1.12<br/>(TW mod, base Firestorm_1.12.big)"]
    RES["Tiberium Resonance 0.3.01BT<br/>(TW mod)"]
    RFA["Resonant Firestorm Addon 1.12<br/>TW add-on over Firestorm_1.12.big<br/>final: v1.12-r11 (compile-112-064)"]
    FR["Flaming Resonance<br/>standalone KW 1.2 port of RFA 1.12<br/>final: v1.2.2 (compile-ai-072)"]
    TWN["Tiberium Noon TW/<br/>addon merged into the Firestorm base<br/>one standalone .big"]
    KWN["Tiberium Noon KW/<br/>Flaming Resonance + the six subfactions restored"]
    FS --> RFA
    RES --> RFA
    RFA --> FR
    RFA --> TWN
    FS --> TWN
    FR --> KWN
    TWN -. "one repo, one release" .- KWN
```

In words: **Firestorm** and **Tiberium Resonance** are the ancestors. Our **Resonant Firestorm Addon 1.12** sat on top
of `Firestorm_1.12.big` and drew on Resonance. **Flaming Resonance** ported that addon to Kane's Wrath as a standalone
archive. Tiberium Noon **TW** is the addon merged into the Firestorm base as one archive; Tiberium Noon **KW** is Flaming
Resonance carried forward.

## 3. Repository map

Root of `Projects/Tiberium_Noon/` as it stands today.

| Path | What it is | Owner | In git? |
|---|---|---|---|
| `README.md` | Short front page: what the repo is, the two editions. | the KW maintainer | yes |
| `CREDITS.md` | Authorship and third-party asset permissions. | the KW maintainer | yes |
| `.gitignore`, `.gitattributes` | Root ignore rules (both editions) and line-ending rules. | the KW maintainer | yes |
| `TIBERIUM NOON.md` | This document. | the reviewer | yes |
| `FINAL_CLEANUP_PLAN.md` | What gets deleted once both editions are stable. Never run without the owner. | the coordinator | yes (once committed) |
| `TW/` | The Tiberium Wars edition. | the TW maintainer | sources, tools, docs yes; builds no |
| `KW/` | The Kane's Wrath edition. | the KW maintainer | sources, tools, docs yes; builds no |
| `_assets/` | Shared, cloned library of original game and mod assets. | shared (the KW maintainer set it up) | only `_assets/MANIFEST/` |
| `_shared/` | **Planned.** Scripts, tools and docs common to both editions. | shared | yes |
| `_kw_copy_tmp/` | Temporary: partial copies made before the move into `KW/`, byte copies of files that now live in `KW/`. To be deleted after KW's first build. | the KW maintainer | no |

More underscore-named root folders may be added for shared things. Anything that belongs to one edition stays inside
that edition's folder.

**Root ignore rules, in short:** `*.big`, archives, compiled stream data (`*.bin`, `*.relo`, `*.imp`, `*.manifest`,
`*.version`, `*.pkl`), third-party media (`*.dds`, `*.tga`, `*.snr`, `*.sns`, `*.cdata`, `*.w3x`), native binaries
(`*.dll`, `*.exe`, `*.dat`), build output (`build/`, `dist/`, the `compile-*` folders), most of `KW/_Build/` (except
`source/`, `recovered-native/`, `inputs/`, `reports/`) and everything in `_assets/` except its manifests. `TW/` also
keeps its own `TW/.gitignore` with stricter TW rules.

## 4. The two editions

Both editions follow the same shape. Each will have its own `README.md`, `BUILDING.md`, `STATUS.json`,
`SESSION_STATE.md`, `RELEASE_FILES.md`, docs and tests. Where a file is not there yet it is marked below.

### 4.1 `TW/`: the Tiberium Wars edition

**What it is.** The final Resonant Firestorm Addon (`compile-112-064`, release `v1.12-r11`) merged with
`Firestorm_1.12.big` into one standalone `Tiberium_Noon.big`. Runs on stock Tiberium Wars **1.9**.

**How the merge works** (`TW/Rebuild_Tiberium_Noon.py`). The old launcher loaded the addon first and the base second,
so for a path present in both the game read the addon's copy. The merged archive therefore holds every addon entry in
addon order, then every base entry the addon does not shadow, in base order. The only intended byte change is the
in-game version label in `data/mod.str` (" Firestorm V1.12" becomes " Tiberium Noon V0.1.0"). Both inputs are pinned by
size and SHA-256 in `TW/inputs/INPUTS.json`; the build refuses to run if they drift.

**Status (2026-11-19).** The first build exists: `TW/build/Tiberium_Noon.big` v0.1.0, 7,332 entries (2,566 from the
addon, 4,766 from the base), SHA-256 `e715bd4d...4390`, recorded in `TW/build/build-report.json` and
`TW/build/SHA256SUMS`. Not deployed and not tested in game yet.

**Where to read first.**

| File | What it tells you |
|---|---|
| `TW/SESSION_STATE.md` | What was done, newest at the bottom. Start here. |
| `TW/README.md` | The predecessor addon's full revision history (being rewritten for Tiberium Noon). |
| `TW/Rebuild_Tiberium_Noon.py` | The merge build; `--plan` prints the plan only. |
| `TW/_Balance/` | Balance proposals, implementation logs and design notes inherited from the addon (crawler rework, War Factory, descriptions, Unit Overhaul). |
| `TW/_AddonBuild/` | The predecessor addon's build tree (source `mod.xml`, roster, tools, reports). |
| `TW/DECISIONS.md`, `TW/BACKLOG.md` | Open questions for the owner and waiting work for this edition. |
| `TW/ASSET_PACKS.json`, `TW/ASSET_INDEX.json`, `TW/Restore-Release-Assets.py` | How large assets were restored from release packs in the predecessor. |
| `TW/runtime-support/` | The Large Address Aware tool for the TW engine. |

**Planned:** `TW/BUILDING.md`, `TW/STATUS.json`, `TW/RELEASE_FILES.md`, `TW/docs/MERGE_PLAN.md` (cited by
the build script; today `TW/docs/` holds only `legacy/` and the rebrand log `rebrand-log.json`), a Tiberium Noon `README.md`, and repointing the TW tools that read
`Tiberium Resonance Unpacked/Unpack` to the `_assets` library through one `ASSETS_ROOT` setting.

### 4.2 `KW/`: the Kane's Wrath edition

**What it is.** Flaming Resonance (final release `v1.2.2`, `compile-ai-072`) carried into Tiberium Noon: one standalone
`Tiberium_Noon.big` on stock Kane's Wrath **1.2**. It needs no Resonance, Firestorm or TW archive.

**Its first big job: restoring the six subfactions.** Resonance's author disabled the KW subfactions (Steel Talons,
ZOCOM, Black Hand, Marked of Kane, Reaper-17, Traveler-59): unselectable and kneecapped. That breaks:

- campaign missions whose enemy is a subfaction (in Mission 2 the Steel Talons enemy units do not spawn);
- Global Conquest battles, where subfaction armies spawn outside the map edge and the battle cannot be won
  (`KW/docs/GC_SUBFACTION_SPAWN.md`, investigation earlier work, no root cause shipped yet);
- the subfactions' AI.

Tiberium Noon KW restores them, makes them selectable, and gives each subfaction the same roster and spell list as its
main faction. **The three main factions must stay behaviourally identical to the last tested build.**

**Status (2026-11-19).** Stage A (rebrand) is done: old names scrubbed outside `_archive`, files renamed, the one
mod-identity string set through `KW/branding.json` (" Tiberium Noon v0.1.0"), internal identifiers kept. The first full
rebuild `compile-noon-000` was started (log `KW/_Build/compile-noon-000.log`). Subfaction restoration is the next stage.

**Where to read first.**

| File | What it tells you |
|---|---|
| `KW/SESSION_STATE.md` | What was done, newest at the bottom. Start here. |
| `KW/BUILDING.md` | The full build pipeline, stage by stage, and the hard-won loader lessons. Read before any build. |
| `KW/Rebuild_Tiberium_Noon.py` (`.ps1` wrapper) | One command runs every compile, assembly, patch and validation stage. |
| `KW/docs/` | Design and fix notes: `BALANCE_LOG.md`, `PARITY_AUDIT.md`, `GC_SUBFACTION_SPAWN.md`, `NOD_WAR_FACTORY.md`, `DISPATCH_BUTTON_HIDE.md`, spawn/despawn bugs, icons, sounds, descriptions, `move-verification.json`. |
| `KW/tools/` | Conversion, assembly, campaign patching and validators; `noon_paths.py` is the one path setting. |
| `KW/THIRD_PARTY_ASSETS.md` | What third-party material the edition uses and under which permissions. |
| `KW/_archive/` | Historical material moved aside (git-ignored, nothing deleted); `ARCHIVED.json` lists it. |

**Planned:** `KW/README.md`, `KW/STATUS.json` (the predecessor's sits in `KW/_archive/`),
`KW/RELEASE_FILES.md`, the subfaction restoration and its validators.

## 5. Shared folders and the assets policy

**The Unpacked folders stay where they are.** `Projects/Firestorm Unpacked` and `Projects/Tiberium Resonance Unpacked`
live outside this repository, untouched, so nobody can confuse what is unpacked original material with what is Tiberium
Noon. Nothing in this repository writes to them.

**`_assets/` is a cloned library.** The builds read only the clone. Rules:

- **True copies, never hard links,** so nothing done here can change an Unpacked folder.
- **De-duplicated and shared** by both editions; each source keeps its original relative layout under a slug folder
  (today: `_assets/resonance-unpacked/`).
- **Git-ignored except the manifests** in `_assets/MANIFEST/` (today: `resonance-unpacked.json.gz`), which record what
  was cloned so a fresh clone can be checked.
- **One configurable root per edition.** KW resolves every third-party input through `KW/tools/noon_paths.py`:
  `ASSETS_ROOT` defaults to `Tiberium_Noon/_assets` and can be overridden with the environment variable
  `TIBERIUM_NOON_ASSETS`. The clone is made by `KW/tools/clone_assets.py`. TW's equivalent is **planned**.
- What is cloned today: KW reads only `Tiberium Resonance Unpacked/Unpack/references/TW/*.manifest` (35 files, about
  30.6 MB), cloned to `_assets/resonance-unpacked/Unpack/references/TW`. The TW edition's merge build reads its pinned
  inputs from `TW/inputs/` and needs nothing from `_assets` yet.

**`Resonance_FreeCrawler` is not part of this project.** It is an old, buggy FreeCrawler mod; nothing here reads it, and
its deletion is waiting on the owner's confirmation.

**`_shared/`** (**planned**) holds scripts, tools and docs common to both editions.

**Never committed:** `.big` files, extracted assets, textures, models, audio, compiled streams, native binaries. **Committed:**
sources, tools, docs, tests, manifests and small files of our own.

## 6. Builds, versions, releases and deployment

| | TW edition | KW edition |
|---|---|---|
| Archive | `Tiberium_Noon.big` | `Tiberium_Noon.big` |
| Launcher | `Tiberium_Noon.skudef`: `mod-game 1.9` + `add-big Tiberium_Noon.big` | `Tiberium_Noon.skudef`: `mod-game 1.2` + `add-big Tiberium_Noon.big` |
| Build command | `python TW/Rebuild_Tiberium_Noon.py` (output `TW/build/`) | `python KW/Rebuild_Tiberium_Noon.py <fresh-name>` (output `KW/_Build/builds/<name>.big`) |
| First version | 0.1.0 (built) | 0.1.0 (stage A, building) |
| Needs | stock TW 1.9 | stock KW 1.2; optionally the KWEngine plugin package for the engine improvements |
| Installs to | `Documents/Command & Conquer 3 Tiberium Wars/Mods/Tiberium_Noon` | `Documents/Command & Conquer 3 Kane's Wrath/Mods/Tiberium_Noon` |

- **Versions are per edition**, built and numbered independently.
- **Releases** carry the files of both editions; each edition's `RELEASE_FILES.md` (**planned**) lists exactly what it
  contributes. Releases are published by **the coordinator after the owner's live tests**, never by a worker.
- **Deployment** is side by side with the old mods (which keep their own folders) and is not done yet as of this page.
  Back up what is there, copy, verify hashes. **Rollback: delete the `Tiberium_Noon` mod folder.**
- **Never overwrite files of a running game.** The owner plays and tests live; check that `cnc3game` (TW) and
  `cnc3ep1` (KW) are not running before you deploy.
- **Keep only the current build and one rollback.** Delete superseded builds by plan, with sizes logged.
- **Never hand-edit a `.big`.** Rebuild from source and update the `SHA256SUMS` files.

## 7. The history in brief

| Date | Milestone |
|---|---|
| 2026-10-22 | Resonant Firestorm Addon rebased onto Firestorm 1.12 (`v1.12`, then `v1.12-r5`: Titan Walker and Purifier). The older 1.11.2 addon was frozen (later retired and deleted; its release stays on GitHub). The Firestorm and Resonance source-asset packs (`source-assets-2026-10-22`) were published. |
| 2026-10-24 | Addon `v1.12-r6` (Bulldog on the GDI Offensive Crawler). Flaming Resonance, the KW port, started. |
| 2026-10-25 | Flaming Resonance `v1.0.0`: complete KW port with campaign adapters, strategic rosters and a single-BIG runtime. |
| 2026-10-26 | Crawler AI update in both games: AI free-choice and supply adapters, deployed crawler factories, costed research. |
| 2026-11-13 | Addon `v1.12-r7` and `r8`: the round 6 Unit Overhaul (`compile-112-053`) and the low-detail alias fix (`055`). |
| 2026-11-16 | Addon `v1.12-r9` (`061`, crawler rework: Support Crawler, infantry queues, spawn fixes, Tiberium immunity). Flaming Resonance `v1.1.0` and `v1.2.0`. |
| 2026-11-17 | Addon `v1.12-r10`, then **`v1.12-r11`** (`064`), the final stable TW release: the AI crawler-dispatch button hidden from human yards and the real Nod War Factory restored. Flaming Resonance `v1.2.1`, then **`v1.2.2`** (`compile-ai-072`), the final stable KW release with the same two fixes. Older releases pruned. Global Conquest subfaction spawn investigated. |
| 2026-11-19 | **Tiberium Noon begins.** Owner's decision to fork into one repository with two editions. Repository and GitHub repo created (`9872091`). Predecessor projects moved into `TW/` and `KW/` (verified file-for-file; the old folders keep only their `.git`). `_assets` clone and manifests. TW first merged build v0.1.0; KW stage A rebrand and first rebuild. |

The **Nod War Factory** story is worth knowing: build `056` removed `NODDropZone` from the Nod yard, believing it was
The Firestorm NPC Drop Zone. It is actually EA's internal id for the ordinary Nod War Factory. An earlier change put it back (slot 4,
after Hand of Nod) and returned the 42 AI orders to it. The real NPC Drop Zone stays an occupiable neutral building and
is untouched. See `TW/_Balance/NOD_WAR_FACTORY.md` and `KW/docs/NOD_WAR_FACTORY.md`.

## 8. What the predecessors changed (the gameplay you inherit)

Both editions start from the same accepted design. The detailed logs are in `TW/_Balance/` and `KW/docs/BALANCE_LOG.md`.

- **Crawlers at the centre.** GDI and Nod get a free crawler choice at start (Scrin: mobile portals), plus a one-use
  faction supply. Uplinks are named Defensive, Offensive and Support. Defensive Crawlers and Dropship Bays build the
  heavy walkers and vehicles moved off the War Factory (Rhino, Thunderhead, Indra, Underminer) plus infantry (Zone
  Enforcers, Zone Lancers, Templars). The Offensive Crawler builds the Bulldog. The Support Crawler is Air-deploy only
  with a 5-vehicle queue. Falcon Commando, Zone Defenders, Cyborg Obliterator and Cyborg Decimator come from the Barracks
  or Hand of Nod and the Defensive Crawlers' infantry queue. Commandos are last in the infantry lists.
- **The Unit Overhaul (round 6).** LASER and BLAST armor rows for every Firestorm armor (BLAST resistance 10 points
  better across the board); sonic and flame weapons moved to BLAST; Specter, Basilisk and Templar retypes; Shard Walker
  scalars; health, price and damage trims. No range changed.
- **Titan Walker and Purifier.** The native Titan Walker is the one in production ($1,600, 6,000 HP, range 375); the
  imported Purifier keeps its Resonance leadership aura.
- **Tiberium immunity** for Zone Defenders, Zone Enforcers and Zone Lancers.
- **AI.** Opening plans that dispatch a deployed crawler with the first power plant, separate crawler factories, normal
  paid research. The AI-only dispatch button is hidden from human yards. Campaign AI cannot use the free powers.
- **Campaign.** Every campaign mission gets the free and supply providers while keeping original terrain, teams and
  scripts.
- **Presentation.** One standard Type and Description tooltip for every unit and structure; Firestorm battle HUD art
  and TW-coloured icons in KW; construction sounds; converted voices and VFX in KW.
- **Fixes.** Exit animations, the Zone Defender and Cyborg Decimator despawn, the Wolf formation ghost, the low-detail
  alias, the Nod War Factory.

## 9. Conventions

- **Commits.** In this shared repository each worker commits **only its own paths** (`git add <paths>`, never
  `git add -A` while another agent is working). If `.git/index.lock` exists, wait and retry. Push `main` to
  `VFacure/Tiberium_Noon` without asking. Never force-push, never rewrite remote history.
- **Root files** (`README.md`, `CREDITS.md`, `.gitignore`, `.gitattributes`) belong to the KW maintainer. Other agents ask Star
  for changes there.
- **Credits** to the original authors of Firestorm and Resonance always stay (`CREDITS.md`, `KW/THIRD_PARTY_ASSETS.md`).
  Third-party assets are never published beyond their authors' permissions.
- **Naming.** Player-visible names say Tiberium Noon. Internal game identifiers (`FR_*`, `FSC_*`, `Command_FR_*`, ...)
  are invisible to players and stay as they are, unless a fully validated mechanical rename is possible. Renaming them
  risks the AI and the compiled stream.
- **Reproducibility.** Inputs pinned by hash, builds from source, `SHA256SUMS` updated, validators never weakened to hide
  a mismatch.
- **Notes as you go.** Each edition's `SESSION_STATE.md` is appended newest-at-bottom so a restart loses nothing.

## 10. Working on the project

- **The owner** decides, plays and tests live, and publishes releases after the live tests.
- **Maintainers.** One maintainer keeps the KW edition and the root files, one the TW edition, and a reviewer takes
  other items, such as this document.
- **Standing orders.** Keep GitHub and the owner's files up to date without asking; push, never force-push; keep only the
  current build and one rollback; delete by plan with sizes logged; never touch a running game's files.

**Continuing in a fresh session, in this order:**

1. The workspace notes, `Projects/CLAUDE.md`.
2. This document.
3. The edition you work on: its `SESSION_STATE.md`, then `BUILDING.md`, `STATUS.json` and `README.md` where they exist.
4. `TW/DECISIONS.md` and `TW/BACKLOG.md` (and KW's once they exist) for open questions and waiting work.

**Related but separate projects** (not part of this repository): `CNC3-KW_BypassGlobalConquest` (a KWEngine plugin DLL
that adds a VICTORY button next to SURRENDER on the Esc screen, the workaround for the Global Conquest subfaction
spawn), the Minimap Rotator and Zoom Limit Remover mods for both games, and the TW and KW Engine Improvements and
Direct3D 12 packages.

## 11. The final cleanup

The predecessor projects stay preserved until the owner says, in chat, that **both** Tiberium Noon editions are stable:
the `Projects/Resonant_Firestorm_Addon_1.12` and `Projects/Flaming_Resonance` folders (today only their `.git`
histories, and an empty `_AddonBuild` shell in the first), their GitHub repositories `VFacure/CNC3-TW_Resonant_Firestorm_Addon`
and `VFacure/CNC3-KW_Flaming_Resonance` with their releases, and the installed old mods.

`FINAL_CLEANUP_PLAN.md` lists what goes, what stays and the preconditions: owner confirmation, both editions rebuilding
from this repository alone (with the old folders hidden), installed hashes matching the builds, the repository pushed and
clean, and one backup question to the owner. Star writes the exact deletion list with sizes first and shows it to the
owner. **No agent runs it on its own.**

## 12. Open items and known limits

- **Nothing of Tiberium Noon has been played yet.** The TW v0.1.0 build exists but is not deployed or tested; the KW build
  is in progress.
- **KW subfactions** are the main open job, including the Global Conquest off-map spawn, which has no proven root cause
  (`KW/docs/GC_SUBFACTION_SPAWN.md`).
- **Inherited test limits.** The predecessors' campaign and Global Conquest coverage was largely structural, not full
  live playthroughs; KW minimap rotation was never visually confirmed in a live test.
- **Docs still to come:** per-edition `README.md`/`BUILDING.md`/`STATUS.json`/`RELEASE_FILES.md` gaps listed in section 4,
  `TW/docs/MERGE_PLAN.md`, and the `_shared/` folder.
- **Inherited text.** `TW/README.md` and `KW/BUILDING.md` still describe the predecessor projects in places (release
  archives, revision history). They are being rewritten by their editions' owners.
- **Long paths.** Some asset trees hold very long paths; tools that read them need long-path-aware access on Windows.
- **Temporary folder.** `_kw_copy_tmp/` is waiting for deletion after KW's first build.
