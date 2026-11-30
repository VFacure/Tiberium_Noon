# Decisions needed from the owner

Everything already decided is registered in `_Balance\TACTICAL_OVERHAUL.md` (copy on the Desktop as `Tactical Overhaul.md`).
The earlier version of this file, with the old resistance table, is in `_Balance\DECISIONS-archive-2026-11-12.md`.
Answer by writing after `A:`.

## D1. Epics and BLAST
Your Question 0 answer was "Resonance values": epic BLAST 7 to 10%, LASER 30 to 42%. A 7 to 10% BLAST row makes epics nearly immune to artillery, which
contradicts BLAST as the moderate catch-all (about 40 to 75%). Which?
- (a) Epics take the catch-all BLAST like everything else and keep Resonance LASER.
- (b) Epics keep Resonance BLAST too (artillery is weak against epics).
- (c) In between; the round proposes the number.

Recommended: (a).
A:

## D2. Native artillery that becomes BLAST
Decided: the Specter. Does the native Juggernaut (GRENADE 750) also become BLAST? The round will list any other native artillery for your approval.

Recommended: yes for the Juggernaut.
A:

## D3. Infantry rows for LASER and BLAST
Principle: LASER low against infantry (about 15 to 20%, like a cannon) so anti-tank lasers stop deleting infantry; BLAST moderate against infantry (about 50 to 75%).
The round proposes the exact numbers. Approve the principle?

Recommended: yes.
A:

## D4. Retypes to BLAST
Basilisk lasers and the Specter's cannon become BLAST, as you said. The round measures both against infantry, tanks, aircraft and structures and reports before anything is applied. Approve?

Recommended: yes.
A:

## D5. Armor with no Firestorm match
Walkers, crawlers, defenses, Colossus, Titan, Mastodon and the epics have no matching Firestorm class. May the round create a few new named armor classes (each listed as one line
for you to approve), or must every imported unit use an existing Firestorm class?

Recommended: allow a few new classes.
A:

## D6. Mammoth EP1 price
4,200 is decided, but its armor class changes too. Is 4,200 fixed, or may the round suggest a lower figure if its effective health falls a lot?

Recommended: fixed unless you reopen it after seeing the measurement.
A:

## Should this project become a git repository?
The folder has no `.git`, so the round-6 changes (and the rebuilt 053 archive) have no commit or history. Decision for the owner: initialize a repository here (large `.big` files and `_Build\compile-*` would need ignoring) or keep relying on `_Balance` logs and the reports. Also: the disk was down to 1.9 GB free during deploy; `_Build\ai-candidates` holds about 18 superseded 2 GB archives that could be cleared once you no longer need them.

## Decided by the orchestrator (2026-11-13)

AI crawler-dispatch construct button: leave the command as it is and relocate it in Nod's yard to the slot the removed Drop Zone vacated (GDI's stays last). See `_Balance\14-dropzone-removal.md`. **Superseded by the owner (2026-11-17):** the slot-4 placement showed a second power plant button to human Nod players, so the command is last again in both Nod yard sets (compile-112-062, `v1.12-r10`). See `_Balance\NOD_DUPLICATE_POWERPLANT.md`.

## Crawler rework part 2: the uplink gate on the four moved infantry
Falcon Commando, Zone Defenders, Cyborg Obliterator and Cyborg Decimator now sit in the INFANTRY queue (Barracks, Hand of Nod, Defensive Crawler). Each still requires its faction's Infantry Uplink, which can only be researched at a Defensive Crawler, so a base player without one sees the buttons but cannot build them (as at the old Dropship Bay). Details and options in `_Balance\crawler-rework\INFANTRY_MOVE.md`.
- (a) Keep (done): the gate stays as it was.
- (b) Also offer the uplink research at the Barracks / Hand of Nod.
- (c) Vanilla structure requirements for the base buildings and separate `FSC_` crawler objects (Rhino pattern; heavier).

Recommended: (a) until you have played it.
A:

## The two old project repositories show thousands of pending deletions (the earlier close-out)
The TW predecessor (the 1.12 addon folder under `Projects/`) and the KW predecessor (its KW port folder under `Projects/`; both named in the workspace `CLAUDE.md`) each keep only their `.git` after their files
moved into `Tiberium_Noon`, so `git status` there lists every tracked file as deleted (9,840 and 26,307 entries). Their last commits still hold all the files and their
GitHub `main` still equals that state. Nobody committed the deletions: pushing them would make the preserved originals' `main` empty on GitHub.
- (a) Leave as it is (done): the originals stay complete on GitHub and in git history; the local working trees stay empty.
- (b) Restore the working trees (`git checkout -- .` in each), so the folders are whole again beside `Tiberium_Noon` (about 13 GB on disk for the TW one).
- (c) Commit and push the deletions, if the owner wants those repositories archived or emptied.

Recommended: (a) until the owner decides.
A:

## Scrin Growth Accelerator: does the Overlord's Blessing keep doubling its income?
Silos have no upgrade-income mechanic in our data, so the instruction's "mirror it" case did not apply. The accelerator (`AlienSporePod`, "Terraforming Nexus") already doubles
its income with the Overlord's Blessing (`UpgradeBonusScalar` 2). An earlier change halved only the base income, so it pays $40, and $80 with the Blessing, which is the stated design
(4 accelerators: +160, +320 upgraded). See `docs/BALANCE_CHANGES.md`.
- (a) Keep (done): $40, $80 with the Blessing.
- (b) Flat $40 with no upgrade doubling: set `UpgradeBonusScalar` to 1 on `AlienSporePod` and drop "($80 with Blessing)" from `Desc:FSC_AlienSporePodIncome` (a new build).

Recommended: (a).
A:

## Open from earlier work (carried over before the harness was cleared)
The TW final release step kept the pre-release `source-assets-2026-10-22` on GitHub (`Restore-Release-Assets.py` depends on it) while deleting the older stable releases. Does
"delete all older releases" include it? Not decided; nothing was deleted.
A:

## Tech audit: eight icon/text cases the data does not settle
`docs/TECH_AUDIT.md`, section *Needs owner decision*, lists them with options: Electromagnetic Plating and Red Tiberium Core borrow other techs' icons; the Overlord's
Blessing/Calling icons look swapped; Air Supremacy and Disruption Modules have no real effect found on the units their texts name; Blue Tiberium Core (Power Plant,
Saboteur), Battle Drones (Combat Engineer) and HE Ammo (Kodiak) are listed in a unit text without reaching that unit. Nothing was changed for these.
- (a) Keep as they are.
- (b) Fix the texts to the data (remove the listed lines) and swap the Overlord icons: a text-only build.
- (c) Decide case by case after the live check.

Recommended: (b) for the four text cases; (c) for Air Supremacy and Disruption Modules.
A:

## 2026-11-19: the Disruption Tower's Disruption Modules effect is blocked

Owner decision 5 asked for Disruption Modules to really work on the Harvester, the Terror Drone and the Disruption Tower. The
Harvester and Terror Drone (and the Phantom) now get it. The tower does not: TW ships Firestorm's own `NODDisruptionTower`,
and SageRecover cannot decompile it (it throws on that asset), so there is no safe source to edit; building it from the stock
tower would undo Firestorm's changes to it. For now the tower's text no longer lists the tech. Options: (a) leave it so;
(b) accept the stock tower plus the self-cloak (loses whatever Firestorm changed on the tower, unknown); (c) a later round
works on the decompiler. Recommendation: (a) until someone can decompile the Firestorm tower.

## Five source files had drifted from the shipped objects

`GameObject_GDIAirTower.xml`, `GameObject_NODAvengerTank.xml`, `GameObject_NODObliterator.xml`, `GameObject_NODSpiderDrone.xml` and
`GameObject_NODTerrorDrone.xml` compiled with empty voice/sound lists. An earlier change rebased them on the shipped objects. Other source files
may share this drift; any future edit must keep the control-compile check (the build tools assert it) and never ship a source
recompile that the check flags.


## The earlier item 6: the Combat Support Airfields: RESOLVED in 0.1.10

Ported from vanilla KW: see `docs/BALANCE_0.1.10.md`, section earlier work.
