# STEP 3 report: descriptions merged, TW built and deployed, KW source merged

2026-11-15. Text only: the only archive entry that changed is `data/mod.str`.

## Result

| | TW | KW |
|---|---|---|
| Source merged | `_AddonBuild/compile-112-057/release-root/data/mod.str` (merge of the 056 table) | `Tiberium_Noon/_Build/inputs/tw-final-r6-localization.str` = the same file (byte-identical); source index updated; committed locally (`f11a7b94`) |
| Build | `compile-112-057` (runtime revision 14), `Tiberium_Noon_TW.big` SHA-256 `31fb51aa21f09ceb4654b77e97ee3b3b1a48159f9d08a92f58f6cec9756dec27`, 2,044,681,687 bytes | **Not built, not deployed**: Star hold until the parity audit earlier work. I had started `compile-ai-062` before I saw the hold, stopped it at once (during the core compile), and deleted its partial output `_Build/compile-ai-062-core` (598 MB, nothing else). The installed KW files and `Tiberium_Noon.big` (18:02) were never touched. |
| Deployed | project root and `Documents\Command & Conquer 3 Tiberium Wars\Mods\Tiberium_Noon_TW`, byte-compared equal; Firestorm base and skudef unchanged | no |
| Rollback | copy `_AddonBuild/ai-candidates/compile-112-056.big` (SHA-256 `5e1f89ab4c1209507b2c6292b100034b94224a1a4ffc5eeab73e5b6c73ac0c7b`) over the installed addon BIG; nothing older is kept | `compile-ai-061`/`060` untouched |
| GitHub | pushed to `main` (`4e24f01`); **no release** | local only |

## What was merged

`overrides/*.json` hold 358 entries; they name 645 distinct labels. Merge (`tools/merge_overrides.py`): 520 existing labels changed (525 blocks; 5 labels appear twice in the table and both copies were set), 75 labels did not exist in the table and were appended in one block, 51 were already identical. Every other label is byte-identical (asserted by the tool and again by `verify_merged.py`: 0 labels outside `Type:`/`Desc:` differ). The 8 pre-existing duplicate labels are untouched. Encoding cp1252, CRLF, bullet `0xBB`, indentation `0xA0`, as before.

Gameplay: `compile-112-057` equals 056 except `data/mod.str`: all 2,565 other entries (including `data/mod.*`, `mod_l.*` and the 43 campaign maps) were compared by SHA-256 to 056 and match. `verify_gameplay.py` passes.

## Read-back (`overrides/MERGED_READBACK.md`)

The merged table was read back and every override entry judged against `DESCRIPTION_STANDARD.md` (not the JSON): ALIEN 94 objects compliant (93 as curated, 1 with shared text), GDI 211 (210 + 1), NEUTRAL 62 (53 + 9) plus 1 accepted exception, NOD 146 (141 + 5); 19 objects have no label to fill (below). 0 non-compliant except the accepted exception.

## What the merge could not do exactly (decisions for the owner or a later step)

Text only means object XML stays; an object's Type and Desc come from the label its attribute names, and several objects share labels. Findings:

1. **Shared labels with different curated texts (9 labels).** One label cannot show two texts, so one was chosen (`RESOLUTION` in `merge_overrides.py`; texts in `overrides/resolved-labels.json`, losers listed in the merge report):
   * `Type:Outpost`: Support Structure (buildable Mini-MCV outposts) also shows on the destroyed neutral outpost (a unit-kind husk; the one accepted exception).
   * `Type:Crate`: Crate, also for Nod and Scrin money crates (curated as Support Structure).
   * `Desc:PlayerMoneyCrate` (GDI, Nod, Scrin money crate): GDI/Nod text (Built at Crane); the Scrin crate now says Crane instead of Foundry.
   * `Type:TechBuilding` (16 objects): None/None; so the **Defensive Tower** (curated CANNON, strong vs Vehicles, Structures) and the **Observation Post** (GUN, Infantry) show "None" until they get their own label.
   * `Type:NODUnmannedAircraft` (parked aircraft): Transport Aircraft, also shown for the GDI parked Mini-Orca.
   * `Type:TechBuildingMutantHovel`: Tech Structure (Mutant Hovel curated Production Structure).
   * `Desc:TiberiumCrystal` (3 crystals): the value line was dropped from all three ("Harvest to generate resources").
   * `Type:NODLaserCannon` and `Type:NODRocketBunker`: the buildable bunker's text; the compound "Spawn" objects show it too (curated CANNON/ROCKET).
   Proper fix: point each object's `Description`/`TypeDescription` at its own label (an object-data change, out of scope here).
2. **19 objects have no description label at all** (empty `Description` attribute): the three wall segments and the parked GDI Mini-Orca, Nod Armageddon bomber, parked Beam Cannon and parked Carryall. Their curated text exists in the overrides but nothing displays it. Same fix as above.
3. 75 labels did not exist in the table; the stock game's own strings for them are not in this project. They are appended to `mod.str`, which is how Firestorm already overrides stock labels, but I could not check live that the engine prefers them. If an object still shows its old text in game, tell me which.
4. KW: only the localization source is merged. Native KW subfaction objects have text only in the native CSF; step 2 covered the TW/Firestorm object set. The KW build was not run, so nothing is checked for KW beyond the shared file.

## What the owner should open in game

Disruptor (now BLAST), Defensive Crawler (GDI and Nod), Rifleman Squad, Zone Lancer, one Nod unit (for example Black Hand or Scorpion), one Scrin unit (Devastator Warship or Shard Walker), the GDI Command Post (longest structure), the Nod Tech Assembly Plant, one Scrin structure, a neutral structure (Tiberium crystal, an EMP control center), and the Defensive Tower and Mutant Hovel (affected by the shared-label compromise). Check that no text is cut off: see `DEPLOY_NOTES.md` (longest unit 16 lines, Mutant Salvager; longest structure 31 lines, GDI Command Post). No tooltip limit exists in the data I hold.

## Still unverified

Everything in-game (nothing was launched). Passive and scripted abilities the curators could not verify from data are listed in `overrides/*_notes.md`. The 75 appended labels taking effect over stock text. KW rendering.


## KW build: compile-ai-062 built and deployed (local only)

2026-11-15. Pipeline `Rebuild_Tiberium_Noon.py compile-ai-062` plus one manual step the pipeline lacks: `tools/build_kw_localization.py` must run before `validate_presentation.py`/`package_candidate.py`, otherwise `cnc3.csf` stays the old one (the first 062 packaging, `c068c7ab…`, had an unchanged CSF and was discarded; rebuilt with `--resume validate_presentation.py`).

| | |
|---|---|
| Build | `compile-ai-062`, `Tiberium_Noon.big`, 1,415,463,716 bytes, 6060 entries, SHA-256 `092f5e96e724efb892d549ed925c78cbcdf13a5739de9001e76357179a8761ee` |
| Validators | campaigns (13 plus tutorial) and command queues (229, 0 differences), source parity (5579 assets, 0 unexplained changes), presentation (117 units, 0 missing labels or images), runtime closure and re-read of all entries: pass |
| Versus 061 | all gameplay `cdata` payloads (same names modulo build hash) byte-identical; only `cnc3.csf` changed in content (1,489,328 to 1,533,131 bytes; Firestorm labels 1927 to 2002, 21 more final labels, 54 more overridden); map, manifest and stringhash entries differ only as derived from instance ids and label hashes |
| Deployed | `Documents\Command & Conquer 3 Kane's Wrath\Mods\Tiberium_Noon\KW\Tiberium_Noon.big` and project root, SHA-256 equal to the build; no game process was running |
| Rollback | copy `_Build/ai-candidates/compile-ai-061.big` (SHA-256 `da3773920979ecec2fba2c34a8d07fade960fd532da92b329bac7e6a91886f04`) over the installed BIG; `compile-ai-060` kept until the Star says |
| GitHub | none: KW stays local |

Still unverified: everything in game. Open the units and structures listed above in a Kane's Wrath skirmish. KW-only subfaction objects have text only in the native CSF, which step 2 did not cover.
