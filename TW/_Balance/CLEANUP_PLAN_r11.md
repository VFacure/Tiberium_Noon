# Cleanup plan, TW compile-112-063 (2026-11-17)

Kept: `ai-candidates/compile-112-063.big` (current, 85bbc721...06be) and `compile-112-062.big` (rollback, b919191f...c83d); `compile-112-063/release-root` and its `mod_crawler*` (compile output of the current build); `compile-112-062/release-root` (read by `verify_aihide_063.py`); `inputs`, `source`, `stock`, `baseline`, `tools`, `decompiled` and all reports.

To delete (sizes in bytes, measured 2026-11-17):

| Path (under `Tiberium_Noon/TW/_Build`) | Size | Why |
|---|---:|---|
| `ai-candidates/compile-112-061.big` | 2,044,606,439 | the superseded 061 archive; 062 is now the one rollback |
| `compile-112-061` | 468,764,432 | folder of the superseded 061 build (its release-root was only needed by verify_nodpp_062.py) |
| `compile-112-063/oldsrc` | 743,938,488 | control compile, used once by the 063 merge |
| `compile-112-063/verify-extract` | 464,457,247 | extraction of the 063 BIG, reproducible from it |
| `compile-112-063/mapcheck` | 31,749,876 | one campaign map extracted for the earlier check, reproducible |
| `compile-112-062/mod_crawler` | 603,144,518 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |
| `compile-112-062/mod_crawler.bin` | 133,550,572 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |
| `compile-112-062/mod_crawler.imp` | 136,276 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |
| `compile-112-062/mod_crawler.manifest` | 3,715,828 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |
| `compile-112-062/mod_crawler.relo` | 2,305,748 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |
| `compile-112-062/stringhashes.bin` | 979,284 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |
| `compile-112-062/stringhashes.imp` | 4 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |
| `compile-112-062/stringhashes.manifest` | 140 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |
| `compile-112-062/stringhashes.relo` | 101,980 | compile output of the superseded 062 build (its release-root stays: verify_aihide_063.py reads it) |

Total: 4,497,450,832 bytes.
