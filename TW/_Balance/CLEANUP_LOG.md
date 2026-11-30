# TW cleanup log, r9 (2026-11-16)

| Deleted | Bytes (logical) |
|---|---:|
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-058` | 1213056007  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\tiberium-noon` | 448534509  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\SHA256SUMS-v1.12-r5.txt` | 189  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\SHA256SUMS-v1.12-r6.txt` | 189  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\tiberium-noon-v1.12-SHA256SUMS.txt` | 189  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\publish_revision_112_r5.py` | 4929  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\publish_revision_112_r6.py` | 4567  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\publication-revision-112-r5.json` | 959  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\publication-revision-112-r6.json` | 996  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\preserved-releases-after-r5-source.json` | 1394  |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\preserved-releases-after-r6.json` | 2673  |
| **Total logical bytes removed** | 1661606601 |

The mirror's hard-linked files only lost their mirror names; actual disk space freed is lower than the logical total. GitHub release v1.12-r7 and its tag were deleted.

## 2026-11-17 reverted the earlier builds (Star)
The owner rejected compile-112-062 / compile-ai-070 (original crawler exit broke other infantry) and went back to 061 / 069 (v1.12-r9, v1.2.0). Plan then deletion:
- Tiberium_Noon/TW/_Build/ai-candidates/compile-112-062.big (1.9 GB)
- Tiberium_Noon/TW/_Build/compile-112-062 (1.4 GB)
- KW/_Build/ai-candidates/compile-ai-070.big (1.3 GB)
- KW/_Build/compile-ai-070-core (1.1 GB), compile-ai-070-modes (12 MB), compile-ai-070-rebuild.log
Deleted all of the above (about 5.7 GB freed); 061 and 069 verified present and installed.
- 2026-11-17: a duplicate Resonance folder deleted (4.2 GB): byte-identical duplicate of the originals kept in Tiberium Resonance Unpacked (hashes verified); owner approved cleanup

## The earlier cleanup executed (2026-11-17)

| Path | Bytes | Result |
|---|---:|---|
| `compile-112-062/oldsrc` | 1,792,936,685 | deleted |
| `compile-112-062/verify-extract` | 464,453,443 | deleted |
| `compile-112-062/run_old.ps1` | 538 | deleted |
| `compile-112-061/mod_crawler` | 603,144,518 | deleted |
| `compile-112-061/mod_crawler.bin` | 133,550,572 | deleted |
| `compile-112-061/mod_crawler.imp` | 136,276 | deleted |
| `compile-112-061/mod_crawler.manifest` | 3,715,828 | deleted |
| `compile-112-061/mod_crawler.relo` | 2,305,748 | deleted |
| `compile-112-061/stringhashes.bin` | 979,284 | deleted |
| `compile-112-061/stringhashes.imp` | 4 | deleted |
| `compile-112-061/stringhashes.manifest` | 140 | deleted |
| `compile-112-061/stringhashes.relo` | 101,980 | deleted |
| `compile-112-061/verify-extract` | 464,540,478 | deleted |
| `compile-112-058-main.log` | 1,225 | deleted |
| `compile-112-062-main.log` | 1,044 | deleted |
| `tools/temp2` | 0 | deleted |

Total freed: 3,465,867,763 bytes (3.23 GiB). Plan: `_Balance/CLEANUP_PLAN_r10.md`.

# TW cleanup log, r11 (2026-11-17)

Plan: `_Balance/CLEANUP_PLAN_r11.md`.

| Deleted | Bytes (logical) |
|---|---:|
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\ai-candidates\compile-112-061.big` | 2044606439 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-061` | 468764432 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\oldsrc` | 743938488 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\verify-extract` | 464457247 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\mapcheck` | 31749876 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\mod_crawler` | 603144518 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\mod_crawler.bin` | 133550572 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\mod_crawler.imp` | 136276 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\mod_crawler.manifest` | 3715828 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\mod_crawler.relo` | 2305748 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\stringhashes.bin` | 979284 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\stringhashes.imp` | 4 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\stringhashes.manifest` | 140 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062\stringhashes.relo` | 101980 |

Space freed: 4,497,450,832 bytes (4.19 GiB).

# TW cleanup log, r12 (2026-11-17)

Plan: `_Balance/CLEANUP_PLAN_r12.md`.

| Deleted | Bytes (logical) |
|---|---:|
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\ai-candidates\compile-112-062.big` | 2044606601 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-062` | 468764617 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-064-open` | 3657452 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-064-opencontrol` | 3657785 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-064\verify-extract` | 464457023 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\mod_crawler` | 603144518 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\mod_crawler.bin` | 133551796 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\mod_crawler.imp` | 136764 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\mod_crawler.manifest` | 3717629 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\mod_crawler.relo` | 2305828 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\stringhashes.bin` | 979584 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\stringhashes.imp` | 4 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\stringhashes.manifest` | 140 |
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-063\stringhashes.relo` | 102004 |

Space freed: 3,729,081,745 bytes (3.47 GiB).

## The earlier final cleanup (2026-11-17), plan `CLEANUP_PLAN_FINAL.md`
| Item | Bytes | Note |
|---|---|---|
| `_Build/compile-112-063/` working folder | 4,162 net | Deleted, then restored (top-level `data/mod*` files re-extracted from the kept rollback `compile-112-063.big`, 468,767,365 B) because `verify_warfactory_064.py` reads its manifest; my survey grep missed that tool. Only the old logs/args (4,162 B) are gone. `verify_aihide_063.py` already could not run (needs the 062 BIG deleted by an earlier round). |
| `_Build/_Build/` (empty leftover) | 0 | deleted |
| 17 `__pycache__` folders (TW and KW) | 2,755,183 | deleted |
| `_GitHubPublishing/stage-r10/` | 1,223 | deleted |
| `_GitHubPublishing/magi-round-2026-11-17-archive`, `-17b-archive` | 11,218 | deleted |
GitHub releases pruned the same day (v1.12-r10, v1.12-r9, an older 1.11 release deleted; v1.12-r11 is the only stable release): see `_GitHubPublishing/r27-tw-r11-final.md`.
