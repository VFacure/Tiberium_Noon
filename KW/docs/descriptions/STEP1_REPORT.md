# Step 1 report: descriptions overhaul (design, tooling, audit)

Date 2026-11-15. Text only: no game file, string table or gameplay data was changed.

## What exists

| File | What |
|---|---|
| `MECHANISM.md` | where descriptions live in both ports, file format, build chain, coverage limits |
| `DESCRIPTION_STANDARD.md` | the standard, byte-exact conventions, closed Type list, structure field set, worked examples |
| `tools/gen_descriptions.py` | one command (`python gen_descriptions.py`, about 30 s) drafts and audits both ports |
| `audit.csv`, `audit.md` | per-object table (id, port, keys, current text, drafted text, status, sources) and summary counts |
| `drafts.json` | drafted `Type:`/`Desc:` text per object, ready for step 2 |

The Tiberium_Noon copy sits in `Tiberium_Noon\KW\docs\descriptions\` (the generator reads both projects wherever it is run from).

## Counts (statuses are against the standard's format, not content)

| Port | Objects audited | Units | Structures | Compliant | Partial | Non-compliant | String-only (no XML) |
|---|---:|---:|---:|---:|---:|---:|---:|
| TW | 534 | 371 | 163 | 96 | 356 | 82 | 11 |
| KW | 867 | 583 | 284 | 96 | 575 | 196 | 344 |

TW by faction: GDI 212 (36 / 168 / 8), Nod 161 (35 / 103 / 23), Scrin (`ALIEN`) 95 (25 / 67 / 3), neutral 55 (0 / 16 / 39), string-only 11. KW's extra 333 rows are native KW content (subfactions, KW-only units) that Firestorm never touched.

* All 96 "compliant" objects are unit texts already in the Disruptor format. **Zero structures comply**; structures have no standard today.
* 685 rows (TW 375 of 534) carry `CONTENT DIFFERS FROM DATA`: the text names a damage type, strong-vs list or upgrade that the data no longer supports (the 2026 overhaul moved many weapons to BLAST/LASER; the Disruptor itself still says GRENADE).
* The generator reproduces the Disruptor's two upgrade bullets exactly from data (Nano-Repair Systems from the Tank Armory, Adaptive Armor from the Advanced Battle Lab) and its type/strong-vs from the armor tables, which is the main validation of the method.

## Hand curation needed (column `needs_curation`)

* **Passive and scripted abilities (590 rows)**: "Immune to Suppression", "Heals in Tiberium", "Can heal garrisoned Infantry", "Call for Transport (Airfield/Air Tower)", "Detects Stealth", spotting links. The data holds them as behaviours and KindOf, not as command buttons, so drafts carry them over from the current text, flagged unverified.
* **Unarmed or script-weaponed objects (628 rows)**: harvesters, crawlers, powers, towers; no `WeaponTemplate` damage found.
* **Type choice (468 rows)**: current type is missing, is not in the closed list, or the object has none (all structures without a type).
* **Free text (456 rows)**: lines that fit no topic ("Mobile production platform", "Detects Stealth (100m)") that need a decision whether they become abilities or are dropped.
* **No XML (TW 11, KW 344 rows)**: stock Tiberium Wars and native KW objects exist only as compiled data (see MECHANISM.md section 6).

## Open questions for the owner

1. **Stock and native objects have no XML.** Stock TW (e.g. Rifleman Squad, Predator, most stock buildings) and the whole native KW roster (Steel Talons, ZOCOM, Black Hand, Marked of Kane, Reaper-17, Traveler-59) cannot be drafted from data. Does "all units" include them? If yes, a stock-data dump is a prerequisite (an engineering step) or they are curated by hand from the existing strings.
2. **Content versus format.** 685 rows are stale against data. Step 2 will regenerate content from data and carry unverifiable passive abilities forward; confirm that is wanted (the Disruptor would change from GRENADE to BLAST).
3. **Line break.** I read "one line break between each topic" as the Disruptor's single `\n`. Confirm, or say that a blank line is wanted.
4. **Structure field set** (Built at, Power, Requires, Produces, Researches, Unlocks, Abilities, Upgrades) is my proposal.
5. **Weak vs.** is not in the owner's topic list and is dropped by the standard (Zone Lancer, Defensive Crawler carry it now). Confirm.
6. **Strong-vs rule** (mean armor at least 75% of the best class and at least 50%) is mine; the owner may prefer a hand list for some units.
7. **Tooltip size.** Maximum lines and width were not measured in game; the proposed limits need a live check.
8. **KW source of strings.** KW has no authored strings of its own; every description change must be copied into `tw-final-r6-localization.str`. Confirm that is acceptable, and KW stays local until the owner says KW is good.

## Proposal: splitting step 2 by faction (about 40 to 70 minutes each)

* **the KW maintainer:** GDI, 212 TW objects (largest: 168 partial). Includes the four named examples; also owns the final closed-list Type decisions for GDI.
* **the TW maintainer:** Nod, 161 objects.
* **the reviewer:** Scrin (95) and neutral (55, mostly crates and neutral structures; the audit suggests most need only `None` topics), then the string-table merge, the TW build and the KW copy into `tw-final-r6-localization.str` and rebuild, because I own the generator.

Serialization point: one writer to the string source at a time. Proposal: each agent writes its faction into a separate JSON of reviewed overrides, and one agent merges them and rebuilds once, so the three never touch the same file. The KW-native subfactions and stock objects wait for the owner's answer to question 1.
