# Round 6 build and deploy report (the earlier part 2)

Build `compile-112-053`, runtime revision 12. The game was NOT launched.

## What was built

1. Fixed one stale path in `_Build\tools\inventory.py` (the workspace folder `Projects` is now `Projects`); nothing compiled before that.
2. `tools\compile_port.py compile-112-053`: exit 0, 7,306 assets, no errors.
3. The saved one-time `materialize_112.py` rejects the current AI-era source (native objects such as AlienDronePlatform carry Draws changes it does not allow), so the build follows the 052 incremental method instead: `tools\merge_balance_r6_053.py` takes the fresh compile and replaces or adds only the intended assets in the deployed 052 stream (119 assets: 57 armor templates incl. 1 new, 38 weapon templates, 23 imported unit objects, 1 attribute modifier; exact list in `reports\merge-balance-r6-053.json`). The other 26,179 assets are byte-identical to 052. The native Titan weapon byte patches, native GameObjects and the four patched crawler objects were deliberately left as in 052.
4. `tools\package_balance_r6_053.py` wrote `_Build\ai-candidates\compile-112-053.big` (2,566 entries, round-trip entry hashes verified); the project root file is a hard link to it.
5. `reports\`: `merge-balance-r6-053.json`, `package-balance-r6-053.json`, `revision-112-r7b-balance-validation.json`, `deployment-112.json` updated, `project.json` updated, README revision note added. The project keeps no separate SHA256SUMS file; hashes are in the reports and below.

## Validation (static)

`tools\verify_balance_r6_053.py`, all passed (`reports\revision-112-r7b-balance-validation.json`):
- only the 119 intended assets differ from the deployed 052 stream; nothing removed;
- no weapon range changed: the header block holding AttackRange is byte-identical to 052 on every changed weapon (76 comparisons), and all 26 native weapon overrides keep every range attribute of the native definition (the Titan weapons' 325 to 375 is the earlier approved Titan revision and is already in 052);
- every armor name referenced by a unit resolves (native, or addon); every armor-set variant (mirror plating, ArmorUP, Ultimate Defence, shield body) points at an existing template;
- every archive entry other than the `data\mod.*` stream is identical to 052, including all 43 campaign maps;
- compile-time reference check inside the merge: every reference of every replaced asset resolves.
Existing verifiers: `verify_gameplay.py` and `verify_regular_053.py` pass. `verify_uplinks.py` and `verify_balance_054.py` fail on stale baselines that also fail against the deployed 052 (they compare native objects with an old snapshot and a stale `materialized-validation.json`); they say nothing about this round.

## Hashes (project copy equals Documents copy)

| File | SHA-256 |
|---|---|
| `Firestorm_1.12.big` | 6eabbbff5c55234782da48841c301658609c091a98f617fe7409b6ab9faa2a11 (unchanged) |
| `Tiberium_Noon.big` | 3e0d65bb642260063c37aa166ee13ae72bd9d76dbe957b0c76d2a4028c136abe |
| `Tiberium_Noon.skudef` | d18542d7841e07456dd70ff3d65c44d7230f0b248d52e4f152224dd51e696e3a (unchanged) |

## Deploy

Target `C:\Users\Vinicius Facure\Documents\Command & Conquer 3 Tiberium Wars\Mods\Tiberium_Noon`; nothing else in Documents or the game folder was touched. Before copying, the installed files were verified against the 052 hashes in `deployment-112.json`. The disk had 1.9 GB free, too little for a full second copy, so the backup in `_Balance\deploy-backup-2026-11-12\` is made of hard links to the old installed files (same bytes, no extra space); the installed addon BIG was then deleted and replaced by a real copy, so the backup keeps the 052 bytes (addon SHA-256 270a7e12...cc591, verified). Only the addon BIG changed. The same 052 archive also remains at `_Build\ai-candidates\compile-112-052.big`.

## Rollback

Close the game, then copy `_Balance\deploy-backup-2026-11-12\Tiberium_Noon.big` over the installed file (delete the installed one first if you want the backup to stay independent), and set the project root file likewise (or point it at `ai-candidates\compile-112-052.big`). Base and launcher are unchanged. Expected addon SHA-256 after rollback: 270a7e12781bd68804aec69271d8b26e8bb0db5ad4ed2ec9a5e1b4366b0cc591.

## Deviations (all three logs; owner decisions needed are marked **)

From Scrin/armors (`r6-impl-scrin-armors.md`):
1. ** Rows under 30 after the pass: shield-body armor BLAST 15 (Shard Walker and Demeter under Minor Forcefield); Bunker Truck dozer-blade armor BLAST 25 (not in the proposal, literal +10 applied).
2. ** Mirror-plated aircraft armor BLAST 65 instead of the proposal's 100 minus 10 = 90 (it would take more than the bare aircraft).
3. Arbalest ArmorUP CANNON/ROCKET/GUN shifted by the same amounts as the base anti-reflector armor (45/40/20).
4. Montauk Ultimate Defence: 80% of the epic rows, BLAST 30 (the TW maintainer's log quoted 22; 30 is the reconciled 40 minus 10).
5. Crawler armor GRENADE 10 to 25 applies to the GDI crawlers too (shared template).
6. ** Phantasm anti-air mask removal (optional line) not applied. ** Scrin Ground Shaker sweep not retyped (not sonic by name or art; say if it should be BLAST).
7. Dormant source: the Dominator Ravager, Mammoth MKIV, Armadillo, Bunker Truck, Meta Unit and Demeter Tank object files are not included in `mod.xml`, so their armor edits (and the Demeter armor swap) exist in source but not in the build; no in-game effect today.
8. Retired armors were left as harmless unreferenced assets.

From GDI (`r6-impl-gdi.md`): sonic CANNON modes (Predator, Mammoth, Colossus, Titan, MARV, Zone Defender, Ripple, Missile Battery, imported Juggernaut EP1 launcher) stay CANNON; ** the Space Command orbital GRENADE 400 stays; Zone Raider sweep and Grenadier sonic grenade were converted as sonic weapons.

From Nod (`r6-impl-nod.md`): garrison-clearing nuggets stay GRENADE; Black Hand already had its 50% vehicle scalar (not doubled); Basilisk 1,200/1,300 kept; Offensive Crawler flame to BLAST is an interpretation; ** native Flame Tank 75% scalar is added to nuggets that already carry a 50% AIRCRAFT VEHICLE scalar, so if the engine multiplies matching scalars the effective vehicle figure is 37.5%, not 75%.

## What needs the owner's live test

Sonic Tank, Zone Shatterer, Disruptor and Grenadier as BLAST; native Juggernaut BLAST on tanks; Specter and Basilisk as BLAST against vehicles and infantry; all flame weapons as BLAST, native Flame Tank vehicle damage (75% vs 37.5% question) and Black Hand against vehicles; Templar GUN; Mastodon on its new armor and turret behavior; Hammerhead EP1, Mammoth EP1 and Bulldog with and without mirror plating; Zone Enforcer and Lancer (incl. Deployed); Shard Walker anti-air and against tanks and structures, Minor Forcefield armor swap; Montauk Ultimate Defence; Arbalest aura 75%; crawler armor; Arcus; overall that no armor is a free hit and nothing became a hard counter; that the game boots and loads all menus (a boot test is the first check, since this is a static build).
