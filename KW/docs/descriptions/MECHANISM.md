# Where unit and structure descriptions live

Findings for earlier work step 1, read from the data and the build scripts of both ports (2026-11-15). Nothing here was changed.

## 1. What the game shows

Every unit and structure carries **two** string labels, set as attributes of its `GameObject`:

| Attribute | Label form | Shown as |
|---|---|---|
| `DisplayName` (child element) | `NAME:<X>` or `Name:<X>` | the title line |
| `TypeDescription` | `Type:<X>` | first block of the tooltip (type, damage type, strong vs) |
| `Description` | `Desc:<X>` | second block (abilities, upgrades, anything else) |

Example (Disruptor, `GameObject id="GDIDisruptor"`): `Description="Desc:GDIDisruptorTank"`, `TypeDescription="Type:GDIDisruptorTank"`, name `NAME:GDIDisruptorTank`. The label name (`GDIDisruptorTank`) is **not** the object id (`GDIDisruptor`); always go through the attribute. Several objects may share one label (squad and single, deployed and undeployed), so a text change reaches all of them.

Upgrades have `UpgradeName:` / `UpgradeDesc:` labels; command buttons use `Name:` / `Desc:` labels from `UnitAbilityButtonTemplateStore`. This project's task covers only the object `Type:` and `Desc:` labels.

## 2. The string source, TW port

* The addon BIG ships `data/mod.str`: the Firestorm 1.12 base string table, plus a block appended by `_AddonBuild/tools/build_strings.py` (header `// Firestorm crawler integration`), plus later per-revision string work in the round scripts (names suggest `rewrite_descriptions_037.py`, `revise_support_and_tooltips_048.py`, `localize_regular_053.py`; not individually traced in step 1).
* Reviewed overrides live in `_AddonBuild/source/progression-strings-037.json` and are merged last by `build_strings.py`.
* The built table of the current deployment is `_AddonBuild/compile-112-056/release-root/data/mod.str` (1,924 labels, 329 KB, cp1252, CRLF). Older builds keep their own copy; the audit reads the newest `compile-*`.
* The baseline `_AddonBuild/baseline/data/mod.str` is the unchanged Firestorm 1.12 table.
* **Language:** one table, English only. There is no per-language CSF in the TW addon.
* **Duplicates:** the built `mod.str` contains 8 labels defined twice; the generator and the build script both keep the **last** definition (build_strings.py dedupes the same way). Which one the engine honours was not tested; avoid duplicates when rewriting.

### STR file format (exact)

```
<label>\r\n
"<text on ONE physical line, line breaks written as the two characters backslash n>"\r\n
END\r\n
\r\n
```

`build_strings.py` asserts that every block is exactly four lines. A real newline inside the quotes breaks the table. Encoding is **cp1252**: the bullet glyph is byte `0xBB` (`»`) and the indentation is five bytes `0xA0` (no-break space).

## 3. The string source, KW port

* KW does **not** have its own authored string source. `Tiberium_Noon/_Build/inputs/tw-final-r6-localization.str` is a frozen copy of the accepted TW revision 6 `mod.str`.
* `tools/build_kw_localization.py` parses the native KW `cnc3.csf` (`_Build/inputs/kw-sidecars/cnc3.csf`), overlays every label of that frozen STR file (converting `\n` into real newlines, skipping front-end labels) and writes `_Build/candidate/cnc3.csf` (8,797 labels). Labels missing from the STR fall back to `localization-fallbacks.json`.
* Consequences: (a) a description change must be made in the TW source string table **and** copied into `_Build/inputs/tw-final-r6-localization.str` (or the build script must be pointed at a newer file) before the KW rebuild; (b) KW's native subfaction content (Steel Talons, ZOCOM, Black Hand, Marked of Kane, Reaper-17, Traveler-59, KW-only units) has descriptions only in the native CSF and no XML anywhere in either project; (c) CSF is UTF-16 internally, so the bullet and NBSP are real Unicode characters (U+00BB, U+00A0); the audit confirms KW's Disruptor and Zone Trooper text are byte-for-byte the same convention as TW's.
* **Language:** only English text was seen (labels read from the merged CSF); other languages were not checked.

## 4. Which files change when a description changes

TW: edit the label (in the build-string scripts or the reviewed JSON, never by hand in the BIG) → rebuild with the project's compile scripts (`build_strings.py` is part of the pipeline) → a new `mod.str` inside the addon BIG → update `SHA256SUMS`/reports and deploy per the project's rules.

KW: copy the TW string table (or the changed labels) into `_Build/inputs/tw-final-r6-localization.str` → `python Rebuild_Tiberium_Noon.py <fresh-name>` (runs `build_kw_localization.py`) → new `candidate/cnc3.csf` inside `Tiberium_Noon.big`. KW stays local until the owner says KW is good.

Object XML does not change: `Description` / `TypeDescription` attributes already point at labels. A description text change is **pure string work** and touches no gameplay data.

## 5. How imported `FSC_` objects get theirs

`build_strings.py` generates the labels for every `FSC_` unit: `Desc:FSC_<X>` (production source, uplink requirement, "Firestorm upgrades") and `Name:FSC_<X>`, then reviewed overrides replace them. Some imported objects point at `Desc:`/`Type:` labels in the Resonance or Firestorm tables instead. The audit lists each object's actual labels (`type_key`, `desc_key`).

## 6. Data coverage limit (important for step 2)

The XML of an object exists in these places only: the Firestorm 1.12 recovery (`_AddonBuild/inputs/firestorm-112-source.pkl`, 1,385 objects) and the addon source (`_AddonBuild/source/assets/GameObject_*.xml`, 323 more after overlay). **Stock Tiberium Wars objects that Firestorm did not modify (for example the GDI Rifleman Squad, Predator, most stock buildings) and all native KW objects have no XML in either project**; they exist only as compiled game data. The generator therefore audits them from their strings only and cannot draft them from data. Step 2 needs either a stock data dump (the engine's own `.big` / compiled stream decompiled) or hand curation for these.

## 7. The 2026 overhaul has made some current text stale

The gold Disruptor text still says `GRENADE`; since round 6 the Disruptor's sonic weapon is `BLAST` (see `_Balance/TACTICAL_OVERHAUL.md`). The audit's column `needs_curation` marks 685 rows where the text disagrees with the data. Format is therefore compliant while content is stale; step 2 must regenerate content, not only reformat.
