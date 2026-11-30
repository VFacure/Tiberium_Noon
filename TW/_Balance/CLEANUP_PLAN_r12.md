# Cleanup plan, TW compile-112-064 (2026-11-17)

Kept: `ai-candidates/compile-112-064.big` (current, f3eef529...bb33) and `compile-112-063.big` (rollback, 85bbc721...06be); `compile-112-064/release-root` and its `mod_crawler*` (compile output of the current build); `compile-112-063/release-root` (read by `verify_warfactory_064.py`); `inputs`, `source`, `stock`, `baseline`, `tools`, `decompiled` and all reports.

To delete (sizes in bytes, measured 2026-11-17):

| Path (under `Tiberium_Noon/TW/_Build`) | Size | Why |
|---|---:|---|
| `ai-candidates/compile-112-062.big` | 2,044,606,601 | the superseded 062 archive; 063 is now the one rollback |
| `compile-112-062` | 468,764,617 | folder of the superseded 062 build (its release-root was only read by verify_aihide_063.py) |
| `compile-112-064-open` | 3,657,452 | opening-plan compile, used once by the 064 merge |
| `compile-112-064-opencontrol` | 3,657,785 | control opening-plan compile, used once by the 064 merge |
| `compile-112-064/verify-extract` | 464,457,023 | extraction of the 064 BIG, reproducible from it |
| `compile-112-063/mod_crawler` | 603,144,518 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |
| `compile-112-063/mod_crawler.bin` | 133,551,796 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |
| `compile-112-063/mod_crawler.imp` | 136,764 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |
| `compile-112-063/mod_crawler.manifest` | 3,717,629 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |
| `compile-112-063/mod_crawler.relo` | 2,305,828 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |
| `compile-112-063/stringhashes.bin` | 979,584 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |
| `compile-112-063/stringhashes.imp` | 4 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |
| `compile-112-063/stringhashes.manifest` | 140 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |
| `compile-112-063/stringhashes.relo` | 102,004 | compile output of the superseded 063 build (its release-root stays: verify_warfactory_064.py reads it) |

Total: 3,729,081,745 bytes.
