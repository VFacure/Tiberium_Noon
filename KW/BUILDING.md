# Building the Kane's Wrath edition

`python Rebuild_Tiberium_Noon.py <fresh-build-name>` runs the whole build: it authors the faction templates and
subfaction aliases, compiles core and mode glue, assembles real payloads, stages cdata, patches missions, runs every
validator and writes one BIG to `_Build/ai-candidates/<name>.big` plus `Tiberium Noon_<version>.skudef`. It does not launch the game or
deploy. `--resume <tool.py>` restarts from a step.

Inputs: the prepared `_Build` folders (definitions, frozen references, compiler/runtime in `_Build/tools/runner`,
compatible binary media), the installed KW 1.2 (stock maps and streams, read-only) and the shared asset library.

## The path setting

`../_shared/asset_paths.py` is the only place an external path is resolved. `TIBERIUM_NOON_ASSETS` sets the asset library
root (default `../_assets`); `TIBERIUM_NOON_RESONANCE` points the Resonance slug at another copy, for example the original
unpacked folder. Fill or refresh the library with `python ../_shared/clone_assets.py resonance-unpacked` (`--verify` re-hashes it). See
`docs/FORK_PLAN.md`.

## Comparing builds

`python tools/compare_builds.py <old.big> <new.big> <report.json>` compares every BIG entry and every stream asset
(payload, imports, relocations). Use it for every change: an intended change shows up as exactly the assets it names.
Stage A (`compile-noon-000`) was proven against the predecessor's last build; stage B (`compile-noon-001`) against stage A
(`tools/validate_subfactions.py`).

## Inputs and editing

- `inputs/tw-golden-index.json`, `tw-commandsets.json` and `tw-roster-r6.json` are frozen acceptance references. Intentional future balance changes need a new reviewed specification; do not weaken validators to hide mismatches.
- `_Build/source` contains authored assets, KW conversions and generated mode/UI definitions. `_Build/recovered-native` supplies native definitions absent from the authored project.
- `portable-media`, `stock-portable` and `accepted-portable` are prepared binary inputs with layout evidence. The last preserves 111 accepted hierarchy payloads exactly. Incompatible meshes and native gameplay objects are compiled to KW instead of copied as TW bytecode.
- `source/AudioEncoded` holds EA SNR/SNS inputs. `reports/native-audio-inputs.json` pins bytes and timing/channel metadata. Do not route these through WAV.
- `reference/compiler-union.manifest` and `compiler-modes.manifest` are link-time catalogues. **Never put them in the runtime BIG.** Actual runtime inheritance uses `static_common_2.manifest`, its stock alias entries and their complete dependency order.
- `inputs/kw-stock-commandsets` records native campaign queue baselines. Raw maps still come from the installed game. The complete prepared archive supplies media XML omitted from ordinary Git history.

## Build stages

`compile_core.py <fresh-name> --full` creates the KW core. `make_compile_catalogue.py --modes --core <core-name>` prepares linking for `compile_modes.py <fresh-mode-name>`. `assemble_candidate.py <core-name> --modes <mode-name> --write` merges true payloads, actual stock aliases and compatible media. `finish_core_stream_files.py` must follow assembly to regenerate the LOD alias and preserve loader scratch maxima.

`stage_candidate_media.py <core-name>` verifies/stages 5,919 audio payloads and three external textures. `patch_kw_campaigns.py` uses the current compiled mode definitions for all missions. `validate_kw_campaigns.py` compares raw chunks, original actions, ownership, imports and relocations. `validate_command_queues.py` reads actual binary queue tables. `validate_gameplay_source_parity.py` explains every converted gameplay field difference. `validate_presentation.py` checks normal units and generated power tooltips/icons.

`merge_kw_scripts.py` retains native KW callbacks and Firestorm behavior, including six KW-only bindings redirected to original-function aliases. `build_kw_localization.py` writes the merged native CSF without losing KW labels. Use the native script XML declaration accepted by the game; generic XML validity alone is insufficient.

## Loader lessons

An identity in metadata does not establish that its runtime payload is loaded. The first startup trace found `W3DContainer:GUGAR_MISS_FS` reading a null stock mesh because assembly omitted its actual stock patch inheritance. Restoring the link and alias table fixed that fault. Inherited `DefaultHotKeys` then demonstrated that **aliases must be sorted together with payloads**, since inherited assets can depend on newly overridden hotkey slots.

The game rejected ElementTree's generated `<?xml version='1.0' encoding='utf-8'?>` during skirmish loading. Retaining native `<?xml version="1.0"?>` fixed the crash. This establishes the working form; it does not establish every unsupported XML feature in that reader.

KW GameObject behaviors use offset 476, not TW's 464. Verified KW CommandSet is at 168 and EquivalentTo list count/pointer at 452/456. Module grafts must rebase all copied import indices and relocation pointers. Mission roots and mission-only modules must remain intact.

The copied compiler profile fixes ProductionUpdate optional weak-reference defaults that hashed the literal `0`. Native TW stealth recovery needs a distinct layout profile; native data and compiled authoring data must not be decoded with an indiscriminately changed schema. AIBudget shares are nested records, not an attribute.

Do not infer ABI compatibility from a matching type hash. Portable media proof follows reachable structs, enums, flags and reference shapes. StaticGameLOD presets intentionally remain KW-native. TW's FX `OnlyIfOnLand` field is not represented in the KW FX schema; its 16 true visual-only occurrences remain a compatibility caveat. Do not grow a KW struct without engine-layout proof.

## Verification and release

The live check covers GDI skirmish startup, normal MCV movement/deployment, a free defensive crawler, free-choice retirement and extended zoom. Minimap hooks/composite initialized; nonzero rotation was not visually confirmed. Campaign/Global Conquest validation is structural, not a live playthrough. Stock starts in bounds do not prove dynamic army formation bounds.

Named build logs and failed traces are diagnostic history, not final release status. Consolidate temporary diagnostic stream/sidecar BIGs into the final archive; never deploy those overlays as extra production dependencies. Verify the canonical and Documents hashes after consolidation. The stable TW source/runtime preservation checks passed separately.



The localization step `build_kw_localization.py` runs inside the pipeline, before `validate_presentation.py`, and
applies `branding.json` last. `validate_gameplay_source_parity.py` accepts the reviewed approved-field lists in
`reports/` and nothing else new.
