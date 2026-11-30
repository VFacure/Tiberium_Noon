# Final cleanup plan (do NOT run until the owner confirms both editions are stable)

Written by the coordinator, 2026-11-19, on the owner's instruction. Nothing in this file is to be executed until the owner says, in chat, the exact phrase **"Tiberium Noon is officially stable on both KW and TW"**. Until then the old projects are a backup only and Tiberium Noon must not reference them anywhere. When the owner confirms, Star writes the exact deletion list with paths and sizes first (workspace rule: delete by plan, log each deletion with its size and the space freed), shows it to the owner, and only then deletes.

## What stays (the only survivors)
- `Projects/Tiberium_Noon/` (TW/, KW/, _assets/), its `.git` and the private GitHub repo `VFacure/Tiberium_Noon` with its releases.
- The installed Tiberium Noon `.big` and `.skudef` files in the two Documents mod folders named `Tiberium_Noon`.
- Everything not related to Resonant Firestorm or Flaming Resonance (other projects, the Bypass VICTORY mod, the Minimap/Zoom/Engine/D3D12 packages, the stock games).

## What goes (after confirmation)
1. Projects folders: `Resonant_Firestorm_Addon_1.12` and `Flaming_Resonance` (their remaining shells and `.git` history), the old `_GitHubPublishing` staging for them, `Resonant_Stable` leftovers (the local Unpacked folders stay outside Tiberium_Noon by the owner's choice and are NOT deleted; `Resonance_FreeCrawler` is being deleted separately by the owner's order), old Magi round archives that only concern them.
2. GitHub repos and releases: `VFacure/CNC3-TW_Resonant_Firestorm_Addon` and `VFacure/CNC3-KW_Flaming_Resonance` (with all releases: v1.12-r11, v1.2.2); the two Unpacked asset-pack repos (`CNC3-TW_Firestorm_Unpacked`, `CNC3-TW_Tiberium_Resonance_Unpacked`) were already deleted from GitHub on 2026-11-19 by the owner's order (local Unpacked folders kept).
3. Installed old mods: Documents mod folders `Resonant_Firestorm_Addon_1.12` (TW) and `Flaming_Resonance` (KW) with their `.big`/`.skudef`/launchers; any old launcher shortcuts. Never touch the stock game folders.
4. Workspace notes: remove the old projects' rows from the workspace `CLAUDE.md` project table, update the memory index (the Tiberium Noon memory stays), and list the deletion in the Magi `Completed Items.md`.

## Preconditions Star checks before deleting
- Owner's explicit confirmation that TW and KW Tiberium Noon are stable.
- Both Tiberium Noon editions build from `Projects/Tiberium_Noon` alone (a rebuild run with the old folders hidden or renamed succeeds) and the installed `.big` hashes match the builds.
- The repo `VFacure/Tiberium_Noon` is pushed, clean, and holds every source, tool and doc needed; a fresh clone plus the `_assets` folders reproduces the builds.
- Backup question to the owner: whether to keep one cold copy of the old `.big` files off the machine; Star asks once.
