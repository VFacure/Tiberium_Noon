# Final cleanup plan (2026-11-17) - TW and KW mod projects

Both mods are final: TW compile-112-064 (release v1.12-r11), KW compile-ai-072 (release v1.2.2). Earlier rounds (CLEANUP_PLAN_r9..r12, KW CLEANUP_PLAN_069..072) already removed every superseded build, so the survey found little left. No GitHub release changes.

## DELETE
| Path | Bytes | Why it is safe | Rebuild |
|---|---|---|---|
| Tiberium_Noon/TW/_Build/compile-112-063/ (17 files, working output of the rollback build) | 468,771,527 | CORRECTED after deleting: `verify_warfactory_064.py` reads `compile-112-063/release-root/data/mod.manifest`. The folder was therefore put back by extracting the top-level `data/mod*` files (mod.bin, .manifest, .str etc.) from the kept rollback BIG into `compile-112-063/release-root/data/`, 468,767,365 bytes, i.e. 4,162 bytes short of before (logs only); the verify tool passes again, 42 checks. Nothing was freed here. The 063 compiler working files (mod_crawler.*, logs) are not restored; they only matter to re-running `build_warfactory_064.py`, which a release does not need | `tools` build scripts, from source |
| Tiberium_Noon/TW/_Build/_Build/ (empty folder) | 0 | empty | n/a |
| 17 `__pycache__` folders in both projects | 2,755,183 | Python bytecode caches | regenerated on run |
| _GitHubPublishing/stage-r10/ (6 files) | 1,223 | r10 release staging; superseded by r11 | n/a (release deleted) |
| _GitHubPublishing/magi-round-2026-11-17-archive, ...-17b-archive | 6,782 + 4,436 | Closed Magi round archives | n/a |

## KEEP (looked at, deliberately kept)
- Both current BIGs and one rollback each: TW compile-112-064/063 .big, KW compile-ai-072/071 .big; installed copies untouched.
- TW compile-112-064/ (current working output, 1.2 GB), baseline, base, ai-baseline, followup baselines, inputs, stock, decompiled, runtime-fixes, reports, source, tools: build inputs and references the scripts read.
- KW _Build: source, inputs, recovered-native (+ recovered-native.zip, which extract_native_recovery.py unpacks from), recovered-stock, candidate (assembly output the pipeline reads), compile-ai-072-core/-modes, campaign-evidence (read by campaign_maps.py/export_release.py), opening-baseline-043 and the ai/voice/ui baselines (read by the AI build scripts), diagnostics, tools, reports. Too many tools reference these to prove them unneeded for an emergency rebuild.
- _GitHubPublishing: stage-r11, stage-r28 (current release records), r*.md notes, the Unpacked/guide mirrors (not these two projects; owned by other projects; some share links).
- Never touched: Firestorm Unpacked, Tiberium Resonance Unpacked, a retired build folder, git folders, Documents mod folders, installed game.
